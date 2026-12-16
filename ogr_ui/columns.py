# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
Columns of a table that read whole (0.2.3, spec 009).

Qt's three ways of giving width to the columns of a table cut what the
table shows with room to spare. OGR SupraBlock measured it on Windows
(its R01-14), and it was reproduced here with Qt alone:

* ``ResizeToContents`` measures a box put in a cell by what the box asks
  for, not by the text it shows, and does not measure again when that text
  changes: a number box whose range, suffix and value changed after it was
  put in its column kept 48 px of line for «-123456.75 kPa», which needs 79;
* a ``Stretch`` column takes what is left over even when that is less than
  its content: 89 px for 134;
* a header on one line sets the width of a column of short numbers: 19
  columns of «-422.44» under «Force to Prevent Toppling (kN/m)» took
  3 895 px for 874 of numbers;
* the last section stretched took 522 px of 573 for two short columns.

:func:`fit_columns` gives each column the width of its content and of its
header (RF-2): every row up to :data:`SAMPLE`, beyond that as many spread
over the table, the last one and the rows the model names in
``widest_rows()``; a box in a cell by the text it shows (RF-4). What is
left over is shared among the «elastic» columns (RF-6); when room is
short the table scrolls and cuts nothing (RF-7). A header wider than its
content is painted on two lines, and when it still does not fit (a column
narrowed by hand) its tooltip gives it whole (RF-12 to RF-14). A width the
user drags is kept until the columns change (RF-11).

:func:`open_at_table_size` opens a window at the size of its table
(RF-16); :func:`fit_list` makes a list as wide as its longest entry
(RF-17). What a test of a program checks it with is
:mod:`ogr_ui.testing.columns`.

The piece has no text of its own: the headers and the cells are the
program's, translated by it.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import weakref

from PySide6.QtCore import QEvent, QObject, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import (QAbstractItemView, QAbstractScrollArea,
                               QAbstractSpinBox, QComboBox, QHeaderView,
                               QListView, QStyle, QStyleOptionComboBox,
                               QStyleOptionFrame, QStyleOptionHeaderV2,
                               QStyleOptionSpinBox, QStyleOptionViewItem,
                               QTableView, QToolTip)

#: The rows measured: all of them up to this many; beyond, this many spread
#: over the table, the last one and those the model names (RF-3).
SAMPLE = 500
#: A window that opens at the size of its table opens this many average
#: characters wider than its content: a box that later shows a longer text
#: still fits, and the window does not have to grow while it is used.
ADJUST_SPARE = 8
#: The width of a test rectangle, for what a style keeps around a text.
_PROBE = 400


class FittedHeader(QHeaderView):
    """A horizontal header whose labels may be painted on two lines
    (RF-12 to RF-14).

    The model keeps giving the whole label (an export, a report and the
    tests read it): the break is only painted and measured here (RF-13).
    Each line is elided by itself to the width of its section, and a label
    that does not fit is given whole in the tooltip, unless the model has a
    tooltip of its own.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(Qt.Orientation.Horizontal, parent)
        # logical index: (the label, the label on two lines)
        self._broken: dict[int, tuple[str, str]] = {}

    # ---- the label
    def label(self, logical: int) -> str:
        """The label the model gives column ``logical``."""
        model = self.model()
        value = model.headerData(logical, self.orientation(),
                                 Qt.ItemDataRole.DisplayRole) if model is not None else None
        return "" if value is None else str(value)

    def shown_text(self, logical: int) -> str:
        """The label as it is painted: with a line break when it is on two
        lines."""
        label = self.label(logical)
        broken = self._broken.get(logical)
        return broken[1] if broken is not None and broken[0] == label else label

    def set_broken(self, broken: dict[int, str]) -> None:
        """The labels to paint on two lines (``{logical: "first\\nsecond"}``);
        the others, on one."""
        found = {logical: (self.label(logical), text) for logical, text in broken.items()}
        if found == self._broken:
            return
        self._broken = found
        if self.count():
            # the cached size hints (and so the height of the header) are
            # taken again; the table moves its rows down
            self.headerDataChanged(self.orientation(), 0, self.count() - 1)
            self.geometriesChanged.emit()

    def need(self, logical: int, text: str) -> QSize:
        """The size section ``logical`` needs to show ``text`` (two lines if
        it has a break), with the room of the sort indicator as Qt gives
        it."""
        return section_need(self, logical, text)

    # ---- Qt
    def initStyleOptionForIndex(self, option, logical: int) -> None:  # noqa: N802
        super().initStyleOptionForIndex(option, logical)
        shown = self.shown_text(logical)
        if "\n" in shown:
            # Qt elides a label as one line: each line is elided here
            room = max(0, self.sectionSize(logical) - self.need(logical, "").width())
            metrics = option.fontMetrics
            option.text = "\n".join(
                metrics.elidedText(line, Qt.TextElideMode.ElideRight, room)
                for line in shown.split("\n"))
            option.textElideMode = Qt.TextElideMode.ElideNone

    def sectionSizeFromContents(self, logical: int) -> QSize:  # noqa: N802
        shown = self.shown_text(logical)
        if "\n" not in shown:
            return super().sectionSizeFromContents(logical)
        return self.need(logical, shown)

    def viewportEvent(self, event) -> bool:  # noqa: N802
        if event.type() == QEvent.Type.ToolTip:
            logical = self.logicalIndexAt(event.pos())
            model = self.model()
            own = model.headerData(logical, self.orientation(),
                                   Qt.ItemDataRole.ToolTipRole) \
                if model is not None and logical >= 0 else None
            if logical >= 0 and not own:
                label = self.label(logical)
                if label and self.sectionSize(logical) < \
                        section_need(self, logical, label).width():
                    QToolTip.showText(event.globalPos(), label, self)  # RF-14
                    return True
        return super().viewportEvent(event)


def header_font(header: QHeaderView, logical: int) -> QFont:
    """The font a section is measured with, as Qt measures it: the model's
    ``FontRole`` or the header's, in bold (a highlighted section is painted
    bold, and ``QHeaderView::sectionSizeFromContents`` keeps room for it:
    11 px more for «Force to Prevent Toppling (kN/m)» in Segoe UI 9)."""
    model = header.model()
    value = model.headerData(logical, header.orientation(), Qt.ItemDataRole.FontRole) \
        if model is not None else None
    font = QFont(value) if isinstance(value, QFont) else QFont(header.font())
    font.setBold(True)
    return font


def section_need(header: QHeaderView, logical: int, text: str) -> QSize:
    """The size a section of ``header`` needs to show ``text`` (two lines
    if it has a break), as ``QHeaderView::sectionSizeFromContents``
    measures it: the style's ``CT_HeaderSection`` with the font of
    :func:`header_font` and, with the sort indicator shown, the height of
    one line and the header margin beside the label."""
    option = QStyleOptionHeaderV2()
    header.initStyleOption(option)
    # the base class's: a FittedHeader's own would elide the text measured
    QHeaderView.initStyleOptionForIndex(header, option, logical)
    option.fontMetrics = QFontMetrics(header_font(header, logical))
    option.text = text
    style = header.style()
    size = style.sizeFromContents(QStyle.ContentsType.CT_HeaderSection,
                                  option, QSize(), header)
    if header.isSortIndicatorShown():
        option.text = text.split("\n")[0]
        one = style.sizeFromContents(QStyle.ContentsType.CT_HeaderSection,
                                     option, QSize(), header)
        size.setWidth(size.width() + one.height() + style.pixelMetric(
            QStyle.PixelMetric.PM_HeaderMargin, option, header))
    return size


def _line_need(line, text: str) -> int:
    """The width the line edit ``line`` needs to show ``text`` whole, with
    room for the cursor: the text, the 2 px each side Qt keeps, its text
    margins and what its style keeps around its contents."""
    option = QStyleOptionFrame()
    line.initStyleOption(option)
    option.rect = QRect(0, 0, _PROBE, max(line.height(), 1))
    contents = line.style().subElementRect(
        QStyle.SubElement.SE_LineEditContents, option, line)
    margins = line.textMargins()
    return (line.fontMetrics().horizontalAdvance(text) + 1 + 4
            + margins.left() + margins.right() + (_PROBE - contents.width()))


def _spin_need(box: QAbstractSpinBox) -> int:
    """The width ``box`` needs to show its text whole: the text and the
    margins of its line, its frame and its arrows."""
    option = QStyleOptionSpinBox()
    box.initStyleOption(option)
    option.rect = QRect(0, 0, _PROBE, max(box.sizeHint().height(), 1))
    edit = box.style().subControlRect(QStyle.ComplexControl.CC_SpinBox, option,
                                      QStyle.SubControl.SC_SpinBoxEditField, box)
    line = box.lineEdit()
    return _line_need(line, line.text()) + (_PROBE - edit.width())


def _combo_need(combo: QComboBox) -> int:
    """The width ``combo`` needs to show its longest entry whole, with its
    icon, as its style measures it."""
    option = QStyleOptionComboBox()
    combo.initStyleOption(option)
    metrics = combo.fontMetrics()
    longest = 0
    for index in range(combo.count()):
        width = metrics.horizontalAdvance(combo.itemText(index))
        if not combo.itemIcon(index).isNull():
            width += combo.iconSize().width() + 4
        longest = max(longest, width)
    size = combo.style().sizeFromContents(
        QStyle.ContentsType.CT_ComboBox, option,
        QSize(longest, metrics.height()), combo)
    return max(size.width(), combo.sizeHint().width())


def widget_need(widget) -> int:
    """The width a box in a cell needs to show what it shows (RF-4): a list,
    its longest entry; a number box, the text of its line; a label and
    anything else, what it asks for."""
    if isinstance(widget, QComboBox):
        return _combo_need(widget)
    if isinstance(widget, QAbstractSpinBox):
        return _spin_need(widget)
    return widget.sizeHint().width()


def list_width(texts) -> int:
    """The width a list (a ``QComboBox``) of ``texts`` needs to show the
    longest whole: for ``floors``, before the column has a row."""
    combo = QComboBox()
    try:
        combo.addItems([str(text) for text in texts])
        return _combo_need(combo)
    finally:
        combo.deleteLater()


def _broken_label(header: QHeaderView, logical: int, label: str) -> tuple[str, int]:
    """The label on two lines, broken at the space that leaves the narrowest
    section, and that width; or the label and its width on one line, if no
    break is narrower."""
    best, width = label, section_need(header, logical, label).width()
    words = label.split(" ")
    for cut in range(1, len(words)):
        first, second = " ".join(words[:cut]).strip(), " ".join(words[cut:]).strip()
        if not first or not second:
            continue
        text = f"{first}\n{second}"
        need = section_need(header, logical, text).width()
        if need < width:
            best, width = text, need
    return best, width


class ColumnFitter(QObject):
    """The widths of the columns of a table (see the module). One per
    table, its child, found with :func:`fitter_of`.

    It reaches its table as its Qt parent and keeps no Python reference to
    it, and only a weak one to the model: a Python cycle would leave them
    to the garbage collector while the Qt objects live (``dialog_size``).
    """

    NAME = "ogr_column_fitter"
    #: the property of a line of a number box whose text is followed
    WATCHED = "ogr_column_fitter_text"
    #: the property of a box of a cell already followed
    FOLLOWED = "ogr_column_fitter_followed"

    def __init__(self, view: QTableView, elastic=None, adjust: bool = False,
                 floors=None, wrap_headers: bool = True) -> None:
        super().__init__(view)
        self.setObjectName(self.NAME)
        self.elastic = None if elastic is None else tuple(elastic)
        self.adjust = adjust
        self.floors = dict(floors or {})
        #: what each column needs (0 for a hidden one), as last measured
        self.needs: list[int] = []
        #: the columns the user resized by dragging: their width
        self.user: dict[int, int] = {}
        self._labels: tuple = ()
        self._dirty = True
        self._applying = False
        self._pressed = False
        self._model = None
        if wrap_headers:
            self._install_header()
        header = view.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.sectionResized.connect(self._resized)
        header.sectionCountChanged.connect(self.changed)
        header.viewport().installEventFilter(self)
        view.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        if adjust:
            view.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(0)
        self._timer.timeout.connect(self.fit)
        self._watch_model()
        view.installEventFilter(self)
        view.viewport().installEventFilter(self)

    @property
    def view(self):
        return self.parent()

    def _install_header(self) -> None:
        view = self.view
        old = view.horizontalHeader()
        if type(old) is not QHeaderView:
            return  # a FittedHeader already, or one of the program (RF-15)
        header = FittedHeader(view)
        header.setObjectName(old.objectName())
        header.setDefaultAlignment(old.defaultAlignment())
        header.setMinimumSectionSize(old.minimumSectionSize())
        header.setSectionsClickable(old.sectionsClickable())
        header.setHighlightSections(old.highlightSections())
        header.setSectionsMovable(old.sectionsMovable())
        header.setSortIndicatorShown(old.isSortIndicatorShown())
        header.setSortIndicator(old.sortIndicatorSection(), old.sortIndicatorOrder())
        hidden_sections = [s for s in range(old.count()) if old.isSectionHidden(s)]
        hidden = old.isHidden()
        view.setHorizontalHeader(header)  # keeps the sorting; deletes the old one
        for section in hidden_sections:
            header.setSectionHidden(section, True)
        header.setVisible(not hidden)

    def _watch_model(self) -> None:
        model = self.view.model()
        previous = self._model() if self._model is not None else None
        if model is previous:
            return
        signals = ("modelReset", "rowsInserted", "rowsRemoved", "columnsInserted",
                   "columnsRemoved", "dataChanged", "layoutChanged", "headerDataChanged")
        if previous is not None:
            for name in signals:
                try:
                    getattr(previous, name).disconnect(self.changed)
                except (RuntimeError, TypeError):
                    pass
        self._model = weakref.ref(model) if model is not None else None
        if model is not None:
            for name in signals:
                getattr(model, name).connect(self.changed)

    # ---- when
    def changed(self, *_args) -> None:
        """The content changed: measure again, once, when control returns
        to the event loop (RF-8)."""
        self._dirty = True
        self._timer.start()

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        view = self.view
        if not isinstance(view, QTableView):  # being destroyed
            return False
        kind = event.type()
        if watched is view:
            if kind in (QEvent.Type.FontChange, QEvent.Type.StyleChange,
                        QEvent.Type.LanguageChange, QEvent.Type.Polish):
                self.changed()
            elif kind == QEvent.Type.Show:
                # at once and without sharing a room not yet given: a window
                # takes the size of its table right after (RF-16)
                self.fit(share=False)
                self._timer.start()
            elif kind == QEvent.Type.Resize:
                self._timer.start()
        elif watched is view.viewport():
            if kind == QEvent.Type.Resize:
                self._timer.start()  # a scroll bar came or went
            elif kind in (QEvent.Type.ChildAdded, QEvent.Type.ChildRemoved,
                          QEvent.Type.LayoutRequest):
                # a box put in a cell or taken away (no signal of the model
                # says it), a label of a cell that changed its text (RF-9)
                self.changed()
        elif watched is view.horizontalHeader().viewport():
            if kind == QEvent.Type.MouseButtonPress:
                self._pressed = True
            elif kind == QEvent.Type.MouseButtonRelease:
                self._pressed = False
        elif kind == QEvent.Type.Paint and watched.property(self.WATCHED) is not None:
            # the line of a number box: the box writes it with its signals
            # blocked, so a text other than the one measured is seen when it
            # is painted (RF-9)
            text = watched.text()
            if text != watched.property(self.WATCHED):
                watched.setProperty(self.WATCHED, text)
                self.changed()
        return False

    def _resized(self, logical: int, _old: int, new: int) -> None:
        # only a drag of the user: Qt resizes sections by itself too
        if not self._applying and self._pressed:
            self.user[logical] = new

    # ---- what
    def rows(self, model) -> list[int]:
        """The rows measured (RF-3)."""
        count = model.rowCount()
        if count <= SAMPLE:
            return list(range(count))
        step = count / SAMPLE
        rows = {int(i * step) for i in range(SAMPLE)} | {count - 1}
        widest = getattr(model, "widest_rows", None)
        if callable(widest):
            rows |= {r for r in widest() if 0 <= r < count}
        return sorted(rows)

    def _follow(self, widget) -> None:
        # marked on the widget itself: the id of a Python wrapper can come
        # back for another widget
        if widget.property(self.FOLLOWED):
            return
        widget.setProperty(self.FOLLOWED, True)
        if isinstance(widget, QComboBox):
            entries = widget.model()
            for signal in (entries.modelReset, entries.rowsInserted,
                           entries.rowsRemoved, entries.dataChanged):
                signal.connect(self.changed)
            widget.currentTextChanged.connect(self.changed)
        elif isinstance(widget, QAbstractSpinBox):
            line = widget.lineEdit()
            line.setProperty(self.WATCHED, line.text())
            line.installEventFilter(self)
            line.textChanged.connect(self.changed)

    def measure(self) -> list[int]:
        """What each column needs (0 for a hidden one); the labels to
        break, given to a :class:`FittedHeader`."""
        view = self.view
        header = view.horizontalHeader()
        self._watch_model()
        model = view.model()
        columns = model.columnCount() if model is not None else 0
        labels = tuple(
            str(model.headerData(c, Qt.Orientation.Horizontal, Qt.ItemDataRole.DisplayRole) or "")
            for c in range(columns))
        if labels != self._labels:  # other columns: the widths by hand go (RF-11)
            self._labels = labels
            self.user.clear()
        grid = 1 if view.showGrid() else 0
        option = QStyleOptionViewItem()
        view.initViewItemOption(option)
        rows = self.rows(model) if model is not None else []
        # a box in a cell gets the rect of the text of the cell, not the cell
        # (QStyledItemDelegate::updateEditorGeometry): what the style keeps
        # around that text is added to what the box needs
        probe = QStyleOptionViewItem(option)
        probe.rect = QRect(0, 0, _PROBE, 30)
        probe.features |= QStyleOptionViewItem.ViewItemFeature.HasDisplay
        around = _PROBE - view.style().subElementRect(
            QStyle.SubElement.SE_ItemViewItemText, probe, view).width()
        breaks = isinstance(header, FittedHeader)
        needs, broken = [], {}
        for column in range(columns):
            if header.isSectionHidden(column):
                needs.append(0)
                continue
            floor = self.floors.get(column)
            content = floor() + around if floor is not None else 0
            for row in rows:
                index = model.index(row, column)
                widget = view.indexWidget(index)
                if widget is not None:
                    self._follow(widget)
                    content = max(content, widget_need(widget) + around)
                else:
                    content = max(content, view.itemDelegateForIndex(index)
                                  .sizeHint(option, index).width())
            content += grid
            label = labels[column]
            head = section_need(header, column, label).width() if not header.isHidden() else 0
            if breaks and head > content and " " in label.strip():
                text, width = _broken_label(header, column, label)
                if "\n" in text:
                    broken[column], head = text, width
            needs.append(max(content, head, header.minimumSectionSize()))
        if breaks:
            header.set_broken(broken)
        return needs

    def widths(self, share: bool = True) -> list[int]:
        """The widths to give: what each column needs (or what the user gave
        it), and the room left over shared among the elastic columns."""
        widths = [self.user.get(c, need) for c, need in enumerate(self.needs)]
        shared = [c for c, need in enumerate(self.needs)
                  if need and c not in self.user
                  and (self.elastic is None or c in self.elastic)]
        if share:
            room = self.view.viewport().width() - sum(widths)
        elif self.adjust:
            room = ADJUST_SPARE * self.view.fontMetrics().averageCharWidth()
        else:
            room = 0
        if room > 0 and shared:
            each, rest = divmod(room, len(shared))
            for position, column in enumerate(shared):
                widths[column] += each + (1 if position < rest else 0)
        return widths

    def fit(self, share: bool = True) -> None:
        """Measure again if the content changed, and give the widths (with
        the room left over, if ``share``)."""
        self._timer.stop()
        view = self.view
        if self._applying or not isinstance(view, QTableView):
            return
        model = view.model()
        if self._dirty or len(self.needs) != (model.columnCount() if model is not None else 0) \
                or model is not (self._model() if self._model is not None else None):
            self.needs = self.measure()
            self._dirty = False
        header = view.horizontalHeader()
        self._applying = True
        moved = False
        try:
            for column, width in enumerate(self.widths(share)):
                if not header.isSectionHidden(column) and header.sectionSize(column) != width:
                    header.resizeSection(column, width)
                    moved = True
        finally:
            self._applying = False
        if moved:
            # the boxes of the cells follow their columns now
            view.updateEditorGeometries()

    def content_width(self) -> int:
        """The width of the columns as measured, without the room shared."""
        if self._dirty:
            self.fit(share=False)
        return sum(self.user.get(c, need) for c, need in enumerate(self.needs))


def fitter_of(view) -> ColumnFitter | None:
    """The fitter of ``view``, if it has one."""
    return view.findChild(ColumnFitter, ColumnFitter.NAME,
                          Qt.FindChildOption.FindDirectChildrenOnly)


def fit_columns(view: QTableView, elastic=None, adjust: bool = False,
                floors=None, wrap_headers: bool = True) -> ColumnFitter:
    """Give the columns of ``view`` the width of their content and of their
    header from now on (spec 009, RF-1).

    ``elastic``: the columns that share the room left over; ``None`` (the
    default), all of them; ``()``, none. ``adjust``: the table asks for the
    size of its content, for a window that opens at it
    (:func:`open_at_table_size`). ``floors``: ``{column: callable}``, the
    width of the box of a column before it has a row (:func:`list_width`).
    ``wrap_headers``: a header wider than its content may go on two lines
    (the table's header is replaced by a :class:`FittedHeader` if it is a
    plain ``QHeaderView``; one of the program's own class is kept, on one
    line).

    The model may name the rows to measure beyond :data:`SAMPLE` in a
    method ``widest_rows()``. A second call on the same table returns the
    fitter it has, unchanged.
    """
    if not isinstance(view, QTableView):
        raise TypeError(f"fit_columns() fits a table, not {type(view).__name__}")
    fitter = fitter_of(view)
    if fitter is not None:
        return fitter
    return ColumnFitter(view, elastic, adjust, floors, wrap_headers)


def open_at_table_size(window, at_least: QSize = QSize(480, 320)) -> None:
    """Open ``window`` at the size its content asks for (its table with
    ``fit_columns(..., adjust=True)``), never below ``at_least``, within the
    screen and centred on the window it comes from (RF-16)."""
    from ogr_ui.dialog_size import open_at_content_size, place_on_screen_of

    anchor = window.parentWidget()
    if anchor is None:
        open_at_content_size(window, at_least)
        return
    place_on_screen_of(window, anchor.window(), window.sizeHint().expandedTo(at_least))


class _ListFitter(QObject):
    """The filter behind :func:`fit_list`: the list's child, measuring again
    when its entries, its font or its style change."""

    NAME = "ogr_list_fitter"

    def __init__(self, view) -> None:
        super().__init__(view)
        self.setObjectName(self.NAME)
        model = view.model()
        for signal in (model.modelReset, model.rowsInserted, model.rowsRemoved,
                       model.dataChanged):
            signal.connect(self.fit)
        view.installEventFilter(self)
        self.fit()

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange,
                            QEvent.Type.Polish):
            self.fit()
        return False

    def fit(self, *_args) -> None:
        view = self.parent()
        if not isinstance(view, QListView):  # being destroyed
            return
        model = view.model()
        column = view.modelColumn()
        for row in range(model.rowCount()):
            index = model.index(row, column)
            text = model.data(index, Qt.ItemDataRole.DisplayRole)
            if text and model.data(index, Qt.ItemDataRole.ToolTipRole) != text:
                blocked = model.blockSignals(True)  # a tooltip is no change of the entries
                model.setData(index, text, Qt.ItemDataRole.ToolTipRole)
                model.blockSignals(blocked)
        bar = view.verticalScrollBar().sizeHint().width()
        width = view.sizeHintForColumn(column) + 2 * view.frameWidth() + bar + 4
        if width > view.minimumWidth():
            view.setMinimumWidth(width)


def fit_list(view) -> None:
    """Make a list (``QListView``, ``QListWidget``) as wide as its longest
    entry, and give each entry whole in its tooltip (RF-17). Calling it
    twice does nothing more."""
    if not isinstance(view, QListView):
        raise TypeError(f"fit_list() fits a list, not {type(view).__name__}")
    if view.findChild(_ListFitter, _ListFitter.NAME,
                      Qt.FindChildOption.FindDirectChildrenOnly) is None:
        _ListFitter(view)
