# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
How big a dialog opens, and the pieces that keep its text whole.

v0.1.315 (D293). Two dialogs opened at a size written for English and
cut their Spanish buttons and notes: the transient one at 520 px when its
row of buttons needed 1156, the hydraulic one with its parameters squeezed
into a 190 px column that scrolled sideways.

v0.1.326 (D319–D321). A census of what else a dialog shows found two more
ways to cut it:

* a word-wrapped label asks for more height the narrower it is, and Qt does
  not raise a WINDOW's minimum height for it: the layout's minimum is taken
  with the text on as few lines as possible. Scale Boundary opened with its
  boxes 13 px tall of 25, Add Grid with them at 21, and seven more squashed
  theirs when shrunk. ``hold_wrapped_height`` keeps the minimum height at
  what the layout needs at the window's minimum width;
* a check box keeps its text on one line, so a long one set the minimum
  width of its whole dialog (740 px for the anchors option of Design
  Standard in Spanish). ``WrappingCheckBox`` wraps it like a label.

0.2.6 (spec 012). A dialog of Qt takes the minimum of its content as its
own and grows as soon as that minimum passes its size: a row that appears,
a note or the red reason of a bad datum lengthened or widened it, and OK
moved under the pointer (OGR SupraBlock's R01-39: +156 px for a
user-defined bolt in a shrunk dialog; OGR InfraBlock's R01-27: +172 px of
width for a page measured only once shown). ``hold_buttons`` puts the
content into a ``SteadyScrollArea`` and fixes the dialog's minimum when it
is first shown: it opens whole and cannot be made smaller than that;
afterwards what appears takes room inside, and what no longer fits
scrolls, with the reason and the buttons outside, always in view.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QRect, QSize, Qt
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QFrame,
                               QScrollArea, QSizePolicy, QStyle,
                               QStyleOptionButton, QStylePainter, QTabWidget,
                               QWidget)


def open_at_content_size(dialog: QWidget, at_least: QSize) -> None:
    """Resize ``dialog`` to what its content asks for, never below
    ``at_least`` and never beyond the screen it opens on.

    The layout still keeps it from shrinking under its minimum, and
    :func:`hold_wrapped_height` keeps that minimum tall enough for its
    wrapped text, so this only decides where it starts.
    """
    hold_wrapped_height(dialog)
    size = dialog.sizeHint().expandedTo(at_least)
    layout = dialog.layout()
    if layout is not None and layout.hasHeightForWidth():
        size.setHeight(max(size.height(),
                           layout.totalHeightForWidth(size.width())))
    screen = dialog.screen()
    if screen is not None:
        size = size.boundedTo(screen.availableGeometry().size())
    dialog.resize(size)


def place_on_screen_of(window: QWidget, anchor: QWidget,
                       wanted: QSize) -> None:
    """Open ``window`` on the screen ``anchor`` is on: at ``wanted`` size,
    never larger than that screen's available area, centred on ``anchor``
    and moved so that its whole frame -- the title bar above all -- is
    inside it (v0.1.421, D363).

    Interpret only did ``resize(1200, 800)``. With two screens at 100 % and
    125 % and the main window on the second, it opened on the first with
    its title bar above the top edge, at [480, -83, 1500, 1031]: 1200 x 800
    at 1.25, unreachable with the mouse. The window manager adds the frame
    only once a window is shown, so the frame is taken as the anchor's.
    """
    screen = anchor.screen() if anchor is not None else window.screen()
    if screen is None:
        window.resize(wanted)
        return
    avail = screen.availableGeometry()
    frame, inner = anchor.frameGeometry(), anchor.geometry()
    left = max(0, inner.left() - frame.left())
    top = max(0, inner.top() - frame.top())
    right = max(0, frame.right() - inner.right())
    bottom = max(0, frame.bottom() - inner.bottom())
    size = wanted.boundedTo(QSize(avail.width() - left - right,
                                  avail.height() - top - bottom))
    window.setScreen(screen)
    window.resize(size)
    width = size.width() + left + right
    height = size.height() + top + bottom
    centre = frame.center() if anchor.isVisible() else avail.center()
    x = min(max(centre.x() - width // 2, avail.left()),
            avail.left() + avail.width() - width)
    y = min(max(centre.y() - height // 2, avail.top()),
            avail.top() + avail.height() - height)
    # for a window, ``move`` places its frame
    window.move(x, y)


class _WrappedHeight(QObject):
    """The filter behind :func:`hold_wrapped_height`.

    It runs when the window is shown and every time its layout is asked to
    lay out again. By then the layout has set the window's minimum, so the
    content can change (a page swapped, a row shown) and the hold follows
    it. A minimum set once would have the flaw of D321: an explicit minimum
    replaces the one the layout keeps up to date.

    It reaches its window as its Qt parent and keeps no Python reference
    to it, and the window finds it by name: a Python cycle between the two
    would leave them to the garbage collector, which clears one side's
    attributes while the Qt objects still live (and, from a thread of a
    process pool, destroys Qt objects: D310).
    """

    NAME = "ogr_wrapped_height"

    def __init__(self, window: QWidget) -> None:
        super().__init__(window)
        self.setObjectName(self.NAME)
        window.installEventFilter(self)

    def eventFilter(self, obj, event) -> bool:  # noqa: N802
        if event.type() in (QEvent.LayoutRequest, QEvent.Show) \
                and obj is self.parent():
            self.hold()
        return False

    def hold(self) -> None:
        window = self.parent()
        if window is None:
            return
        if window.findChild(QObject, _FirstShow.NAME,
                            Qt.FindDirectChildrenOnly) is not None:
            # 0.2.6 (spec 012, RF-19): the minimum of a dialog held by
            # ``hold_buttons`` is fixed when it is first shown; lowered to
            # what the layout asks with the scroll area frozen, the dialog
            # could be shrunk below its content
            return
        layout = window.layout()
        if layout is None:
            return
        layout.activate()
        need = layout.totalMinimumSize().height()
        if layout.hasHeightForWidth():
            # the narrowest the window can be is where wrapped text takes
            # the most lines, so this height serves every wider one too
            need = max(need, layout.totalHeightForWidth(window.minimumWidth()))
        if need != window.minimumHeight():
            window.setMinimumHeight(need)


def hold_wrapped_height(window: QWidget) -> None:
    """Keep ``window``'s minimum height at what its layout needs at the
    window's minimum width, where its wrapped text is tallest.

    Without it a window short of height squeezes its fixed-height boxes
    instead (their size policy does not stop a layout that has no room).
    Installing it twice does nothing more.
    """
    hold = window.findChild(_WrappedHeight, _WrappedHeight.NAME,
                            Qt.FindDirectChildrenOnly)
    if hold is None:
        hold = _WrappedHeight(window)
    hold.hold()


def list_width(view: QAbstractItemView) -> int:
    """The width ``view`` needs to show its widest item whole: the items,
    the frame on both sides and, unless it is switched off, the vertical
    scroll bar a longer list will show."""
    width = max(view.sizeHintForColumn(0), 0) + 2 * view.frameWidth()
    if view.verticalScrollBarPolicy() != Qt.ScrollBarAlwaysOff:
        width += view.verticalScrollBar().sizeHint().width()
    return width


class WrappingCheckBox(QCheckBox):
    """A check box whose text wraps to the width it is given.

    It asks for the height its text needs at the width the layout gives it,
    as a word-wrapped ``QLabel`` does. Everything else is a check box's own:
    ``text()``, the state, the tooltip, and a click anywhere on the text.
    """

    #: The narrowest its text column gets, in average characters. A
    #: word-wrapped QLabel has no floor and can be squeezed to a word per
    #: line; thirty characters keeps a short clause together.
    MIN_CHARS = 30
    #: The widest it asks for, in average characters: QLabel's own limit
    #: for word-wrapped text, so a wrapped check box and a wrapped note
    #: next to it ask for the same column.
    PREFERRED_CHARS = 80

    _FLAGS = (Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap
              | Qt.TextShowMnemonic)

    def __init__(self, text: str = "", parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        policy = self.sizePolicy()
        # a check box's own policies would undo the wrapping: Minimum across
        # makes its size hint the least it can be given, one line or not,
        # and Fixed down caps it at that one line's height (a layout never
        # gives a Fixed item more than its hint). A word-wrapped QLabel is
        # Preferred both ways.
        policy.setHorizontalPolicy(QSizePolicy.Preferred)
        policy.setVerticalPolicy(QSizePolicy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)

    # ---- geometry ------------------------------------------------------
    def _option(self) -> QStyleOptionButton:
        opt = QStyleOptionButton()
        self.initStyleOption(opt)
        return opt

    def _text_left(self) -> int:
        """Where the style starts the text: past the box and its gap."""
        opt = self._option()
        opt.rect = QRect(0, 0, max(self.width(), 1), self._line_height())
        return self.style().subElementRect(
            QStyle.SE_CheckBoxContents, opt, self).left()

    def _line_height(self) -> int:
        return super().sizeHint().height()

    def _text_height(self, width: int) -> int:
        box = QRect(0, 0, max(width, 1), 1 << 20)
        return self.fontMetrics().boundingRect(
            box, self._FLAGS, self.text()).height()

    def _top(self) -> int:
        """The first line sits where a one-line check box puts its text."""
        return max((self._line_height() - self.fontMetrics().height()) // 2,
                   0)

    def hasHeightForWidth(self) -> bool:  # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        text = self._text_height(width - self._text_left())
        return max(self._line_height(), text + 2 * self._top())

    def sizeHint(self) -> QSize:  # noqa: N802
        one = super().sizeHint()
        cap = (self._text_left()
               + self.fontMetrics().averageCharWidth() * self.PREFERRED_CHARS)
        width = min(one.width(), cap)
        return QSize(width, self.heightForWidth(width))

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        one = super().minimumSizeHint()
        narrow = (self._text_left()
                  + self.fontMetrics().averageCharWidth() * self.MIN_CHARS)
        return QSize(min(one.width(), narrow), one.height())

    # ---- drawing and clicking -------------------------------------------
    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QStylePainter(self)
        opt = self._option()
        text, opt.text = opt.text, ""
        # the box beside the first line, not centred on the whole text
        opt.rect = QRect(0, 0, self.width(), self._line_height())
        painter.drawControl(QStyle.CE_CheckBox, opt)
        left = self._text_left()
        rect = QRect(left, self._top(), self.width() - left,
                     self.height() - self._top())
        self.style().drawItemText(painter, rect, self._FLAGS, self.palette(),
                                  self.isEnabled(), text,
                                  QPalette.WindowText)

    def hitButton(self, pos) -> bool:  # noqa: N802
        return self.rect().contains(pos)


class VerticalScrollArea(QScrollArea):
    """A scroll area as wide as its content: it scrolls up and down only.

    ``QScrollArea`` asks for almost no width, so a layout short of room
    gives it a sliver and its content scrolls sideways. This one asks for
    the width of the widget it holds plus the vertical bar, so its column
    is never narrower than the labels and buttons inside.
    """

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        hint = super().minimumSizeHint()
        inner = self.widget()
        if inner is None:
            return hint
        frame = 2 * self.frameWidth()
        bar = self.verticalScrollBar().sizeHint().width()
        return QSize(inner.minimumSizeHint().width() + bar + frame,
                     hint.height())


# ---------------------------------------------------------------------------
# 0.2.6 (spec 012): dialogs that keep their size while their content changes

class SteadyScrollArea(QScrollArea):
    """The content of a dialog, which scrolls instead of growing the dialog
    (spec 012, RF-1 to RF-6).

    Until :meth:`freeze` it asks for its whole content: as wide as the
    content's minimum plus the vertical bar, as high as the content with its
    text wrapped at that width, and the content's own ``sizeHint`` (a plain
    ``QScrollArea`` caps that at 36 x 24 lines, and the dialog would open
    smaller, with a bar). After it, it keeps that width as its least, so a
    wider row scrolls sideways instead of moving the buttons, and asks for
    only :attr:`FLOOR_LINES` lines of height. :func:`hold_buttons` freezes
    it when its dialog is first shown.

    It paints nothing of its own: the content keeps the dialog's background
    in either theme.
    """

    #: the least height after :meth:`freeze`, in lines of text
    FLOOR_LINES = 4

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ogr_steady_scroll")
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self._frozen: QSize | None = None

    def hold(self, body: QWidget) -> None:
        """Take ``body`` in, with the dialog's background (``setWidget``
        makes it paint its own)."""
        self.setWidget(body)
        body.setAutoFillBackground(False)
        self.viewport().setAutoFillBackground(False)

    def _bar(self) -> int:
        return self.verticalScrollBar().sizeHint().width()

    def need(self) -> QSize:
        """What the content needs to be seen whole: its least width plus the
        vertical bar, and its height at that width."""
        body = self.widget()
        frame = 2 * self.frameWidth()
        if body is None:
            return QSize(frame, frame)
        # as the scroll area lays its widget out (Qt's qSmartMinSize): a
        # content that cannot shrink takes its hint
        least = body.minimumSizeHint()
        hint, policy = body.sizeHint(), body.sizePolicy()
        shrink = QSizePolicy.PolicyFlag.ShrinkFlag.value
        if not policy.horizontalPolicy().value & shrink:
            least.setWidth(max(least.width(), hint.width()))
        if not policy.verticalPolicy().value & shrink:
            least.setHeight(max(least.height(), hint.height()))
        least = least.expandedTo(body.minimumSize())
        height = least.height()
        layout = body.layout()
        if layout is not None and layout.hasHeightForWidth():
            # a wrapped label asks for more lines the narrower it is
            height = max(height, layout.totalHeightForWidth(least.width()))
        elif body.hasHeightForWidth():
            height = max(height, body.heightForWidth(least.width()))
        return QSize(least.width() + self._bar() + frame, height + frame)

    def freeze(self) -> None:
        """Keep the least width the content has now, and ask for only a few
        lines of height from now on."""
        floor = (self.FLOOR_LINES * self.fontMetrics().lineSpacing()
                 + 2 * self.frameWidth())
        need = self.need()
        self._frozen = QSize(need.width(), min(need.height(), floor))
        self.updateGeometry()

    def frozen(self) -> bool:
        return self._frozen is not None

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return QSize(self._frozen) if self._frozen is not None \
            else self.need()

    def sizeHint(self) -> QSize:  # noqa: N802
        body = self.widget()
        need = self.need()
        if body is None:
            return need
        hint = body.sizeHint()
        frame = 2 * self.frameWidth()
        return QSize(max(hint.width() + self._bar() + frame, need.width()),
                     max(hint.height() + frame, need.height()))


def _flush() -> None:
    """The layouts pending, done now: a page just shown, or a dialog just
    shown, lays itself out in a posted event."""
    for _ in range(2):
        QCoreApplication.sendPostedEvents(None, QEvent.Type.LayoutRequest)


def _outer_tabs(root: QWidget) -> list:
    """The tab widgets inside ``root`` that are not inside another tab
    widget of ``root``; ``root`` itself when it is one."""
    if isinstance(root, QTabWidget):
        return [root]
    found = []
    for tabs in root.findChildren(QTabWidget):
        parent = tabs.parentWidget()
        while parent is not None and parent is not root \
                and not isinstance(parent, QTabWidget):
            parent = parent.parentWidget()
        if parent is root or parent is None:
            found.append(tabs)
    return found


def _show_every_page(root: QWidget) -> None:
    """Show once each page of the tabs inside ``root``, nested ones too, and
    put back the current ones, without going back to the event loop (so
    nothing is painted and no timer of the program runs): a page that
    measures itself only once shown asks for its true minimum before the
    dialog is measured. The tab widgets' signals are blocked: their program
    does not hear these visits (spec 012, RF-10, RF-11)."""
    for tabs in _outer_tabs(root):
        current = tabs.currentIndex()
        blocked = tabs.blockSignals(True)
        try:
            for index in range(tabs.count()):
                tabs.setCurrentIndex(index)
                _flush()
                _show_every_page(tabs.widget(index))
            tabs.setCurrentIndex(current)
            _flush()
        finally:
            tabs.blockSignals(blocked)


def _opening(dialog: QWidget, at_least: QSize,
             extra_height: int) -> tuple:
    """(the least size of ``dialog`` with its content whole, the size it
    opens with), neither higher than its screen."""
    layout = dialog.layout()
    # what the content asks for now: a scroll area does not hear its
    # content change its minimum, and the layout keeps the sizes it had
    layout.invalidate()
    layout.activate()
    least = layout.totalMinimumSize()
    if layout.hasHeightForWidth():
        least.setHeight(max(least.height(),
                            layout.totalHeightForWidth(least.width())))
    size = dialog.sizeHint().expandedTo(at_least).expandedTo(least)
    if layout.hasHeightForWidth():
        size.setHeight(max(size.height(),
                           layout.totalHeightForWidth(size.width())))
    size.setHeight(size.height() + extra_height)
    screen = dialog.screen()
    if screen is not None:
        # a content taller than the screen scrolls inside it; the width is
        # the content's, as with ``open_at_content_size`` and the layout
        room = screen.availableGeometry().size()
        least.setHeight(min(least.height(), room.height()))
        size = QSize(max(min(size.width(), room.width()), least.width()),
                     min(size.height(), room.height()))
    return least, size


class _FirstShow(QObject):
    """Sizes its dialog when it is first shown, once its content is
    polished (before, a hidden row or a page asks for less). It reaches its
    dialog as its Qt parent and keeps no Python reference to it; the dialog
    finds it by name (the family of D310, as :class:`_WrappedHeight`)."""

    NAME = "ogr_steady_dialog"

    def __init__(self, dialog: QWidget, scroll: SteadyScrollArea,
                 at_least: QSize, reserve: tuple) -> None:
        super().__init__(dialog)
        self.setObjectName(self.NAME)
        self.scroll = scroll
        self.at_least = QSize(at_least)
        self.reserve = tuple(reserve)
        self.done = False
        dialog.installEventFilter(self)

    def eventFilter(self, obj, event) -> bool:  # noqa: N802
        if not self.done and event.type() == QEvent.Type.Show \
                and obj is self.parent():
            self.done = True
            self.size(obj)
        return False

    def size(self, dialog: QWidget) -> None:
        # the content lays itself out again once shown (the tabs of «Bolt
        # properties» asked for 120 px more after this event than during
        # it): those layouts first (RF-9)
        _flush()
        layout = dialog.layout()
        spacing = max(layout.spacing(), 0)
        extra = sum(label.fontMetrics().lineSpacing() + spacing
                    for label in self.reserve
                    if label.isHidden() or not label.text())
        body = self.scroll.widget()
        if body is not None and _outer_tabs(body):
            # a page measures itself at the width it is shown at: shown at
            # the size the dialog would open with, again until nothing grows
            # (RF-10)
            for _ in range(3):
                before = body.minimumSizeHint()
                dialog.resize(_opening(dialog, self.at_least, extra)[1])
                layout.activate()
                _flush()
                _show_every_page(body)
                if body.minimumSizeHint() == before:
                    break
        least, size = _opening(dialog, self.at_least, extra)
        self.scroll.freeze()
        # set by hand, so that the layout no longer changes it when the
        # content does; Qt marks a minimum as set by hand only when its
        # value changes, and the layout has just set this same one (RF-12)
        dialog.setMinimumSize(0, 0)
        dialog.setMinimumSize(least)
        dialog.resize(size)


def hold_buttons(dialog: QWidget, body: QWidget,
                 at_least: QSize = QSize(0, 0),
                 reserve=()) -> SteadyScrollArea:
    """Put ``body``, already in the layout of ``dialog`` (at any depth),
    into a :class:`SteadyScrollArea` in its place, with its stretch, and
    size ``dialog`` when it is first shown (spec 012).

    Then the pending layouts are done; every page of the tabs inside
    ``body`` is shown once at the size the dialog will open with, with
    their signals blocked and without going back to the event loop (a page
    built on ``currentChanged`` is measured as it is then); the dialog's
    minimum is fixed at what its layout asks with the whole content, no
    higher than the screen; and it opens at the size its content asks,
    never below ``at_least``. Shown again later, it is not measured again.

    ``reserve``: a label, or several, that may appear later (the reason of
    a bad datum, a note). The room of one line of each one hidden or empty
    at opening is added to the opening height, not to the minimum, so a
    first line takes that room and brings no scroll bar.

    What stays outside ``body`` in the layout (the reason, the buttons)
    stays in view. Raises ``ValueError``, leaving the dialog untouched, if
    ``body`` is not in its layout or the dialog is already held.
    """
    if isinstance(reserve, QWidget):
        reserve = (reserve,)
    layout = dialog.layout()
    if layout is None:
        raise ValueError("the dialog has no layout to hold its body in")
    if dialog.findChild(QObject, _FirstShow.NAME,
                        Qt.FindDirectChildrenOnly) is not None:
        raise ValueError("the dialog already holds a body: one per dialog")
    scroll = SteadyScrollArea()
    replaced = layout.replaceWidget(body, scroll)
    if replaced is None:
        scroll.deleteLater()
        raise ValueError("the body is not in the layout of the dialog")
    del replaced  # the body's layout item: Qt gives it to the caller
    scroll.hold(body)
    _FirstShow(dialog, scroll, at_least, reserve)
    return scroll
