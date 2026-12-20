# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
v0.2.6 (spec 012) — dialogs that keep their size while their content
changes.

WHAT INVARIANT THIS PROTECTS. A dialog of Qt takes the minimum of its
content as its own and grows as soon as that minimum passes its size: OGR
SupraBlock's R01-39 measured +156 px for a user-defined bolt in a dialog
shrunk to its minimum and +15 px of width for «Cable», OGR InfraBlock's
R01-27 +18 px for the red reason under a form and +172 px of width for a
page that measures itself only once shown. With
:func:`ogr_ui.dialog_size.hold_buttons` the dialog is walked as a user does
(every tab, every option of a list, every check box and option button, a
reason), in English and in Spanish, at its opening size and shrunk to its
minimum, and neither its size nor the place of OK changes. The same dialog
opened with ``open_at_content_size`` is the control: it grows and OK moves.

The dialogs are built here with Qt alone and the texts of this package's
dictionary. Measured with the interface font of Windows off screen
(:func:`ogr_ui.testing.columns.interface_fonts`), elsewhere with the
platform's. The language, the sheet and the palette are put back and the
dialogs deleted (rule 5); none is run with ``exec()``.
"""
from __future__ import annotations

import contextlib

from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QSize, Qt
from PySide6.QtGui import QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog,
                               QDialogButtonBox, QHBoxLayout, QLabel,
                               QRadioButton, QScrollArea, QTabWidget,
                               QVBoxLayout, QWidget)

NOTE = ("Left on, the range follows the data as results change. The upper "
        "bound uses a percentile so a single extreme value cannot squash "
        "everything else into one band.")
OPTIONS = ("Smooth gradient", "Filled (with lines)", "Rainbow (24 bands)")
REASON = "Not available now."


def _app():
    return QApplication.instance() or QApplication([])


def _settle(turns: int = 4) -> None:
    for _ in range(turns):
        QTest.qWait(5)


_MADE: list = []


def _delete_made() -> None:
    while _MADE:
        widget = _MADE.pop()
        with contextlib.suppress(RuntimeError):
            widget.hide()
            widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    _app().processEvents()


@contextlib.contextmanager
def _measuring(language: str = "en", theme=None):
    """Real fonts, ``language`` and ``theme``; everything put back after."""
    from ogr_ui.i18n import current_language, set_language
    from ogr_ui.resources import icons
    from ogr_ui.testing.columns import interface_fonts
    from ogr_ui.themes import apply_theme
    app = _app()
    sheet, palette = app.styleSheet(), QPalette(app.palette())
    was = current_language()
    with interface_fonts():
        try:
            set_language(language)
            if theme is not None:
                apply_theme(app, theme)
            yield
        finally:
            _delete_made()
            set_language(was)
            app.setStyleSheet(sheet)
            app.setPalette(palette)
            icons.reset_cache()


class _Late(QWidget):
    """A page that asks for ``grow`` px more of width the first time it is
    shown, as the chart of OGR-CoreBlock's editor of joint properties."""

    def __init__(self, grow: int = 400) -> None:
        super().__init__()
        self.grow = grow
        self.grew = False
        self.paints = 0
        QVBoxLayout(self).addWidget(QLabel("Scalar field"))

    def showEvent(self, event):  # noqa: N802
        if not self.grew:
            self.grew = True
            self.setMinimumWidth(self.minimumSizeHint().width() + self.grow)
        super().showEvent(event)

    def paintEvent(self, event):  # noqa: N802
        self.paints += 1
        super().paintEvent(event)


class _Editor(QWidget):
    """What an editor of a program shows: tabs, a wrapped note, a list that
    shows rows, a check box that shows a row, two option buttons, one of
    which shows a wider row, a page measured only once shown, and nested
    tabs."""

    def __init__(self, tabs: bool = True) -> None:
        from ogr_ui.i18n import tr
        super().__init__()
        outer = QVBoxLayout(self)
        first = QWidget()
        lay = QVBoxLayout(first)
        note = QLabel(tr(NOTE))
        note.setWordWrap(True)
        lay.addWidget(note)
        self.kind = QComboBox()
        self.kind.addItems([tr(o) for o in OPTIONS])
        lay.addWidget(self.kind)
        self.rows = QLabel(tr("Number of intervals:"))
        self.rows.setMinimumHeight(156)
        self.rows.hide()
        lay.addWidget(self.rows)
        self.kind.currentIndexChanged.connect(
            lambda i: self.rows.setVisible(i == 2))
        self.check = QCheckBox(tr("Reverse colours"))
        lay.addWidget(self.check)
        self.more = QLabel(tr("Decimal places:"))
        self.more.setMinimumHeight(140)
        self.more.hide()
        lay.addWidget(self.more)
        self.check.toggled.connect(self.more.setVisible)
        line = QHBoxLayout()
        self.narrow = QRadioButton(tr("Horizontal:"))
        self.wide = QRadioButton(tr("Vertical:"))
        self.narrow.setChecked(True)
        line.addWidget(self.narrow)
        line.addWidget(self.wide)
        lay.addLayout(line)
        self.wider = QLabel(tr("Interval size:"))
        self.wider.setMinimumWidth(700)
        self.wider.hide()
        lay.addWidget(self.wider)
        self.wide.toggled.connect(self.wider.setVisible)
        self.tall = QLabel(tr("Grid spacing"))
        self.tall.setMinimumHeight(600)
        self.tall.hide()
        lay.addWidget(self.tall)
        if not tabs:
            outer.addWidget(first)
            return
        self.tabs = QTabWidget()
        self.tabs.addTab(first, tr("Appearance"))
        self.late = _Late()
        self.tabs.addTab(self.late, tr("Interface"))
        self.inner = QTabWidget()
        self.inner.addTab(QLabel(tr("Constraints")), tr("Constraints"))
        self.nested = _Late(250)
        self.inner.addTab(self.nested, tr("Stability"))
        self.tabs.addTab(self.inner, tr("Number format"))
        outer.addWidget(self.tabs)


def _dialog(held: bool = True, tabs: bool = True, reserve: bool = True,
            at_least: QSize = QSize(0, 0)):
    """A dialog with the editor, a reason and OK/Cancel; held, or opened as
    before (the control)."""
    from ogr_ui.dialog_size import hold_buttons, open_at_content_size
    from ogr_ui.i18n import tr
    dialog = QDialog()
    _MADE.append(dialog)
    layout = QVBoxLayout(dialog)
    editor = _Editor(tabs)
    layout.addWidget(editor, 1)
    reason = QLabel(tr(REASON))
    reason.setStyleSheet("color: #c00000")
    reason.setWordWrap(True)
    reason.hide()
    layout.addWidget(reason)
    buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    layout.addWidget(buttons)
    dialog.editor, dialog.reason, dialog.buttons = editor, reason, buttons
    if held:
        dialog.scroll = hold_buttons(dialog, editor, at_least,
                                     reserve=reason if reserve else ())
    else:
        open_at_content_size(dialog, at_least)
    return dialog


def _show(dialog) -> None:
    dialog.show()
    _settle()


def _place(dialog) -> tuple:
    """The size of the dialog and where its OK is, inside it."""
    _settle(2)
    ok = dialog.buttons.button(QDialogButtonBox.Ok)
    return dialog.size().toTuple(), ok.mapTo(dialog, QPoint(0, 0)).toTuple()


def _walk(dialog) -> list:
    """What moved the dialog or its OK through every tab, option, check box
    and option button, and the reason: [(what, before, after)]."""
    start = _place(dialog)
    moved = []

    def mark(what: str) -> None:
        now = _place(dialog)
        if now != start:
            moved.append((what, start, now))

    pages = [None]
    for tabs in dialog.findChildren(QTabWidget):
        pages += [lambda t=tabs, i=i: t.setCurrentIndex(i)
                  for i in range(tabs.count())]
    for page in pages:
        if page is not None:
            page()
            mark("page")
        for combo in [c for c in dialog.findChildren(QComboBox)
                      if c.isVisible()]:
            was = combo.currentIndex()
            for index in list(range(combo.count())) + [was]:
                combo.setCurrentIndex(index)
                mark(f"list {combo.itemText(index)!r}")
        for box in [b for b in dialog.findChildren(QCheckBox)
                    if b.isVisible()]:
            for _ in range(2):
                box.click()
                mark(f"check box {box.text()!r}")
        for radio in [r for r in dialog.findChildren(QRadioButton)
                      if r.isVisible()]:
            radio.click()
            mark(f"option {radio.text()!r}")
    dialog.findChildren(QRadioButton)[0].click()
    for _ in range(2):
        dialog.reason.setVisible(not dialog.reason.isVisible())
        mark("reason")
    return moved


def _shrink(dialog) -> None:
    dialog.resize(dialog.minimumSize())
    _settle()


def _bars(scroll) -> tuple:
    """How far each bar of ``scroll`` can move: (0, 0) when all is seen."""
    _settle(2)
    return (scroll.horizontalScrollBar().maximum(),
            scroll.verticalScrollBar().maximum())


# ======================================================================
class TestTheScrollArea:
    """RF-1 to RF-5: what the zone asks for, before and after it freezes."""

    def _held(self, body):
        from ogr_ui.dialog_size import SteadyScrollArea
        _app()
        scroll = SteadyScrollArea()
        _MADE.append(scroll)
        scroll.hold(body)
        return scroll

    def test_before_it_asks_for_the_whole_content(self):
        with _measuring():
            body = QWidget()
            lay = QVBoxLayout(body)
            note = QLabel(NOTE)
            note.setWordWrap(True)
            lay.addWidget(note)
            fixed = QLabel("Scalar field")
            fixed.setMinimumWidth(320)
            lay.addWidget(fixed)
            scroll = self._held(body)
            bar = scroll.verticalScrollBar().sizeHint().width()
            least = scroll.minimumSizeHint()
            assert least.width() == body.minimumSizeHint().width() + bar
            # the note on as many lines as it takes at that width (RF-1)
            assert least.height() >= lay.totalHeightForWidth(
                body.minimumSizeHint().width())
            # the control: a plain scroll area asks for almost nothing
            plain = QScrollArea()
            _MADE.append(plain)
            assert plain.minimumSizeHint().width() < least.width()

    def test_its_hint_is_the_whole_content_with_no_cap(self):
        """RF-2: a plain scroll area caps its hint at 36 x 24 lines."""
        with _measuring():
            body = QLabel("Scalar field")
            body.setMinimumSize(300, 2000)
            scroll = self._held(body)
            assert scroll.sizeHint().height() >= 2000
            plain = QScrollArea()
            _MADE.append(plain)
            plain.setWidgetResizable(True)
            other = QLabel("Scalar field")
            other.setMinimumSize(300, 2000)
            plain.setWidget(other)
            assert plain.sizeHint().height() < 2000  # the control

    def test_a_content_that_cannot_shrink_takes_its_hint(self):
        """RF-3, as Qt lays it out (qSmartMinSize)."""
        from PySide6.QtWidgets import QSizePolicy
        with _measuring():
            body = QLabel("Scalar field " * 12)
            body.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            assert body.sizeHint().width() > body.minimumSizeHint().width() \
                or body.sizeHint() == body.minimumSizeHint()
            scroll = self._held(body)
            bar = scroll.verticalScrollBar().sizeHint().width()
            assert scroll.minimumSizeHint().width() >= \
                body.sizeHint().width() + bar

    def test_frozen_it_keeps_the_width_and_asks_for_four_lines(self):
        """RF-4."""
        with _measuring():
            body = QLabel("Scalar field")
            body.setMinimumSize(320, 900)
            scroll = self._held(body)
            before = scroll.minimumSizeHint()
            assert not scroll.frozen()
            scroll.freeze()
            assert scroll.frozen()
            after = scroll.minimumSizeHint()
            assert after.width() == before.width()
            assert after.height() == \
                4 * scroll.fontMetrics().lineSpacing()
            # a content shorter than four lines keeps its own height
            small = self._held(QLabel("Scalar field"))
            need = small.minimumSizeHint().height()
            small.freeze()
            assert small.minimumSizeHint().height() == need
            # and the hint is still the whole content's
            assert scroll.sizeHint().height() >= 900

    def test_it_paints_with_the_dialog_background_in_both_themes(self):
        """RF-5: no fill of its own over the dialog's."""
        for theme in ("light", "dark"):
            with _measuring(theme=theme):
                dialog = _dialog(tabs=False)
                _show(dialog)
                assert not dialog.scroll.viewport().autoFillBackground()
                assert not dialog.editor.autoFillBackground()
                image = dialog.grab().toImage()
                outside = image.pixelColor(2, 2)
                inside = dialog.editor.mapTo(dialog, QPoint(2, 2))
                # the corner of the editor, inside the zone, is the dialog's
                assert image.pixelColor(inside.x(), inside.y()) == outside, \
                    (theme, outside.name(),
                     image.pixelColor(inside.x(), inside.y()).name())


# ======================================================================
class TestHoldButtons:
    """RF-7, RF-8, RF-21: the zone in the place of the body."""

    def test_it_takes_the_place_and_the_stretch_of_the_body(self):
        from ogr_ui.dialog_size import SteadyScrollArea, hold_buttons
        with _measuring():
            dialog = QDialog()
            _MADE.append(dialog)
            layout = QVBoxLayout(dialog)
            head = QLabel("Scalar field")
            layout.addWidget(head)
            inner = QHBoxLayout()  # the body one level down
            side = QLabel("Constraints")
            body = QLabel("Stability")
            inner.addWidget(side)
            inner.addWidget(body, 3)
            layout.addLayout(inner, 1)
            reason = QLabel(REASON)
            layout.addWidget(reason)
            scroll = hold_buttons(dialog, body)
            assert isinstance(scroll, SteadyScrollArea)
            assert scroll.widget() is body
            assert inner.itemAt(1).widget() is scroll
            assert inner.stretch(1) == 3 and layout.stretch(1) == 1
            assert scroll.parentWidget() is dialog
            assert head.parentWidget() is dialog
            assert reason.parentWidget() is dialog
            # fixed only when first shown
            assert dialog.minimumSize() == QSize(0, 0)

    def test_a_widget_not_in_the_layout_is_an_error_and_nothing_changes(self):
        from ogr_ui.dialog_size import hold_buttons
        with _measuring():
            dialog = QDialog()
            _MADE.append(dialog)
            QVBoxLayout(dialog).addWidget(QLabel("Stability"))
            stranger = QLabel("Constraints")
            _MADE.append(stranger)
            before = list(dialog.children())
            with contextlib.suppress(ValueError):
                hold_buttons(dialog, stranger)
                raise AssertionError("no error for a body not in the layout")
            _settle(1)
            assert list(dialog.children()) == before
            bare = QDialog()
            _MADE.append(bare)
            with contextlib.suppress(ValueError):
                hold_buttons(bare, QLabel("Stability", bare))
                raise AssertionError("no error for a dialog with no layout")

    def test_one_zone_per_dialog(self):
        """RF-21."""
        from ogr_ui.dialog_size import hold_buttons
        with _measuring():
            dialog = QDialog()
            _MADE.append(dialog)
            layout = QVBoxLayout(dialog)
            one, two = QLabel("Stability"), QLabel("Constraints")
            layout.addWidget(one)
            layout.addWidget(two)
            hold_buttons(dialog, one)
            before = list(dialog.children())
            with contextlib.suppress(ValueError):
                hold_buttons(dialog, two)
                raise AssertionError("a second zone was accepted")
            assert list(dialog.children()) == before
            assert layout.itemAt(1).widget() is two


# ======================================================================
class TestSteadyDialogs:
    """RF-12 to RF-20: the dialog opens whole and does not move."""

    def test_it_opens_whole_and_cannot_be_made_smaller(self):
        """RF-12, RF-13: no bar at opening; at its minimum, still none."""
        for tabs in (True, False):
            with _measuring():
                dialog = _dialog(tabs=tabs, at_least=QSize(120, 90))
                _show(dialog)
                assert _bars(dialog.scroll) == (0, 0), (tabs, "opening")
                assert dialog.width() >= 120 and dialog.height() >= 90
                least = dialog.minimumSize()
                assert least.width() > 0 and least.height() > 0
                assert dialog.size().expandedTo(least) == dialog.size()
                dialog.resize(10, 10)
                _settle()
                assert dialog.size() == least
                assert _bars(dialog.scroll) == (0, 0), (tabs, "shrunk")

    def test_what_grows_on_being_shown_is_measured(self):
        """RF-9: a row that asks for 120 px more when it is shown (the tabs
        of «Bolt properties» did, after the event that shows the dialog):
        the dialog opens with it whole."""
        from ogr_ui.dialog_size import hold_buttons

        class Grows(QLabel):
            def showEvent(self, event):  # noqa: N802
                self.setMinimumHeight(self.minimumSizeHint().height() + 120)
                super().showEvent(event)

        with _measuring():
            dialog = QDialog()
            _MADE.append(dialog)
            layout = QVBoxLayout(dialog)
            body = QWidget()
            rows = QVBoxLayout(body)
            rows.addWidget(QLabel("Grid spacing"))
            grows = Grows("Decimal places:")
            rows.addWidget(grows)
            layout.addWidget(body)
            scroll = hold_buttons(dialog, body)
            _show(dialog)
            assert grows.height() >= grows.minimumHeight()
            assert _bars(scroll) == (0, 0)
            assert dialog.minimumHeight() >= grows.minimumHeight()

    def test_at_least_what_the_program_gives(self):
        """RF-13."""
        with _measuring():
            small = _dialog(tabs=False, reserve=False)
            _show(small)
            wanted = small.size() + QSize(60, 40)
            big = _dialog(tabs=False, reserve=False, at_least=wanted)
            _show(big)
            assert big.size() == wanted

    def test_nothing_moves_in_english_and_in_spanish(self):
        """RF-15, the criterion of the requests: at the opening size and
        shrunk to the minimum."""
        for language in ("en", "es"):
            for shrink in (False, True):
                with _measuring(language):
                    dialog = _dialog()
                    _show(dialog)
                    if shrink:
                        _shrink(dialog)
                    assert _walk(dialog) == [], (language, shrink)

    def test_control_opened_as_before_it_grows_and_ok_moves(self):
        with _measuring():
            dialog = _dialog(held=False, tabs=False)
            _show(dialog)
            _shrink(dialog)
            moved = _walk(dialog)
            assert moved, "the control did not move: the walk proves nothing"

    def test_a_reason_of_one_line_brings_no_bar(self):
        """RF-14: the line kept for the reason is in the opening height and
        not in the minimum. A short form with no wrapped text, which opens
        exactly as high as its rows."""
        from ogr_ui.dialog_size import hold_buttons
        from ogr_ui.i18n import tr

        def form(reserve: bool):
            dialog = QDialog()
            _MADE.append(dialog)
            layout = QVBoxLayout(dialog)
            body = QWidget()
            rows = QVBoxLayout(body)
            for key in ("Grid spacing", "Decimal places:", "Interval size:"):
                rows.addWidget(QLabel(tr(key)))
            layout.addWidget(body, 1)
            dialog.reason = QLabel(tr(REASON))
            dialog.reason.hide()
            layout.addWidget(dialog.reason)
            layout.addWidget(QDialogButtonBox(QDialogButtonBox.Ok))
            dialog.scroll = hold_buttons(
                dialog, body, reserve=(dialog.reason,) if reserve else ())
            _show(dialog)
            return dialog

        with _measuring():
            dialog, without = form(True), form(False)
            line = dialog.reason.fontMetrics().lineSpacing()
            spacing = max(dialog.layout().spacing(), 0)
            assert dialog.height() == without.height() + line + spacing
            assert dialog.minimumSize() == without.minimumSize()
            dialog.reason.show()
            assert _bars(dialog.scroll) == (0, 0)
            # the control: without the line, the reason takes the zone's
            without.reason.show()
            assert _bars(without.scroll)[1] > 0

    def test_a_row_of_600_px_in_the_shrunk_dialog_scrolls(self):
        """RF-6, RF-15: a bar, OK where it was, and the row reached."""
        with _measuring():
            dialog = _dialog(tabs=False)
            _show(dialog)
            _shrink(dialog)
            before = _place(dialog)
            dialog.editor.tall.show()
            assert _place(dialog) == before
            bar = dialog.scroll.verticalScrollBar()
            assert _bars(dialog.scroll)[1] > 0
            bar.setValue(bar.maximum())
            _settle()
            row = dialog.editor.tall
            bottom = row.mapTo(dialog.scroll.viewport(),
                               QPoint(0, row.height())).y()
            assert 0 <= bottom <= dialog.scroll.viewport().height()
            # a wider row: a bar sideways, OK where it was
            dialog.editor.wide.click()
            assert _place(dialog) == before
            assert _bars(dialog.scroll)[0] > 0

    def test_the_size_the_user_gives_is_kept(self):
        """RF-16."""
        with _measuring():
            dialog = _dialog()
            _show(dialog)
            dialog.resize(dialog.size() + QSize(90, 70))
            _settle()
            given = dialog.size()
            assert _walk(dialog) == []
            assert dialog.size() == given

    def test_a_content_taller_than_the_screen_opens_inside_it(self):
        """RF-17."""
        with _measuring():
            dialog = _dialog(tabs=False)
            room = dialog.screen().availableGeometry().height()
            dialog.editor.tall.setMinimumHeight(room + 400)
            dialog.editor.tall.show()
            _show(dialog)
            assert dialog.height() <= room
            assert dialog.minimumHeight() <= room
            assert _bars(dialog.scroll)[1] > 0

    def test_shown_again_it_is_not_measured_again(self):
        """RF-18."""
        with _measuring():
            dialog = _dialog(tabs=False)
            _show(dialog)
            size, least = dialog.size(), dialog.minimumSize()
            dialog.hide()
            _settle()
            dialog.editor.tall.show()
            _show(dialog)
            assert dialog.size() == size and dialog.minimumSize() == least

    def test_the_hold_of_wrapped_text_does_not_lower_the_minimum(self):
        """RF-19: a program that leaves ``open_at_content_size`` in its
        ``showEvent`` (OGR-CoreBlock's ``EditorDialog`` today)."""
        from ogr_ui.dialog_size import (_WrappedHeight, hold_buttons,
                                        open_at_content_size)

        class Both(QDialog):
            def showEvent(self, event):  # noqa: N802
                open_at_content_size(self, QSize(0, 0))
                super().showEvent(event)

        with _measuring():
            dialog = Both()
            _MADE.append(dialog)
            layout = QVBoxLayout(dialog)
            editor = _Editor(tabs=False)
            layout.addWidget(editor, 1)
            buttons = QDialogButtonBox(QDialogButtonBox.Ok)
            layout.addWidget(buttons)
            dialog.buttons, dialog.reason = buttons, QLabel()
            dialog.scroll = hold_buttons(dialog, editor)
            _show(dialog)
            least = dialog.minimumSize()
            hold = dialog.findChild(_WrappedHeight, _WrappedHeight.NAME)
            assert hold is not None
            hold.hold()
            dialog.layout().activate()
            _settle()
            assert dialog.minimumSize() == least
            _shrink(dialog)
            assert _bars(dialog.scroll) == (0, 0)

    def test_what_0_2_5_had_is_there_as_it_was(self):
        """RF-20 (their behaviour: ``test_dialog_guards_v010``)."""
        from ogr_ui import dialog_size
        for name in ("open_at_content_size", "hold_wrapped_height",
                     "WrappingCheckBox", "VerticalScrollArea",
                     "place_on_screen_of", "list_width"):
            assert hasattr(dialog_size, name), name


# ======================================================================
class TestTabPages:
    """RF-10, RF-11: the pages measured before the dialog is."""

    def test_a_page_measured_only_once_shown_fits_at_opening(self):
        """The page asks for 400 px more once shown, the nested one 250: the
        dialog opens wide enough for both and does not widen."""
        with _measuring():
            dialog = _dialog()
            _show(dialog)
            editor = dialog.editor
            assert editor.late.grew and editor.nested.grew
            start = _place(dialog)
            editor.tabs.setCurrentIndex(1)
            assert _place(dialog) == start
            assert editor.late.width() >= editor.late.minimumWidth()
            assert _bars(dialog.scroll)[0] == 0
            editor.tabs.setCurrentIndex(2)
            editor.inner.setCurrentIndex(1)
            assert _place(dialog) == start
            assert _bars(dialog.scroll)[0] == 0

    def test_control_without_the_visit_the_page_widens_the_dialog(self):
        with _measuring():
            dialog = _dialog(held=False)
            _show(dialog)
            start = _place(dialog)
            dialog.editor.tabs.setCurrentIndex(1)
            assert _place(dialog)[0][0] > start[0][0]

    def test_the_body_may_be_the_tabs_themselves(self):
        from ogr_ui.dialog_size import hold_buttons
        with _measuring():
            dialog = QDialog()
            _MADE.append(dialog)
            layout = QVBoxLayout(dialog)
            tabs = QTabWidget()
            tabs.addTab(QLabel("Constraints"), "Constraints")
            late = _Late()
            tabs.addTab(late, "Stability")
            layout.addWidget(tabs)
            buttons = QDialogButtonBox(QDialogButtonBox.Ok)
            layout.addWidget(buttons)
            dialog.buttons = buttons
            scroll = hold_buttons(dialog, tabs)
            _show(dialog)
            assert late.grew
            start = _place(dialog)
            tabs.setCurrentIndex(1)
            assert _place(dialog) == start and _bars(scroll)[0] == 0

    def test_the_program_hears_no_visit_and_keeps_its_tab(self):
        with _measuring():
            dialog = _dialog()
            editor = dialog.editor
            editor.tabs.setCurrentIndex(2)
            heard = []
            editor.tabs.currentChanged.connect(heard.append)
            editor.inner.currentChanged.connect(heard.append)
            _show(dialog)
            assert heard == []
            assert editor.tabs.currentIndex() == 2
            assert editor.inner.currentIndex() == 0
            # shown without the event loop: the pages never shown since
            # were never painted
            assert editor.late.paints == 0 and editor.nested.paints == 0
