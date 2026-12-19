# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
What a table or a list does not show whole, for the tests of each program
(0.2.3, spec 009, RF-18 and RF-19).

:func:`cuts` measures with Qt's own pieces, not with the code that sizes
the columns (:mod:`ogr_ui.columns`), so a mistake of that code is found:

* a header, each of its lines when it is painted on two
  (``CT_HeaderSection``, with the room of the sort indicator), and its
  height;
* a cell: what its delegate asks for (it reads the font, the icon and the
  alignment of the cell);
* a list in a cell (``QComboBox``): the entry it shows, with its icon;
* a number box in a cell: the text of its line against the room its line
  has for text;
* a label in a cell: its text;
* an entry of a list (``QListView``, ``QListWidget``): its text against
  the width of the list.

A column wider than the view is no cut: the view scrolls.

:func:`interface_fonts`: off screen on Windows Qt has no font at all
(``QFontDatabase.families()`` is empty) and measures every character as a
box of one em, so no width means what an engineer would see. It adds the
interface font of Windows for the test and takes it away after (rule 5).
On Linux and macOS off screen there are fonts, and nothing is added. The
fonts of icons are no letters: qtawesome registers its own once in a
process (any window with icons does it) and never takes them away, and
with them Qt's families are not empty but its text is still measured with
no letter (0.2.5, the change of spec 009 of 2026-12-19).

    from ogr_ui.testing.columns import cuts, interface_fonts

    with interface_fonts():
        ...                       # build and show the window
        assert cuts(window.table) == []
"""
from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (QAbstractSpinBox, QApplication, QComboBox,
                               QLabel, QListView, QStyle,
                               QStyleOptionComboBox, QStyleOptionFrame,
                               QStyleOptionHeaderV2, QStyleOptionViewItem,
                               QTableView)

#: The interface fonts of Windows: Segoe UI, its bold and semibold, and its
#: symbols.
WINDOWS_FONTS = ("segoeui.ttf", "segoeuib.ttf", "segoeuisl.ttf",
                 "seguisb.ttf", "seguisym.ttf")
#: The point size of the interface of Windows.
WINDOWS_POINT_SIZE = 9
#: The family of :data:`WINDOWS_FONTS`.
WINDOWS_FAMILY = "Segoe UI"


@contextmanager
def interface_fonts():
    """Measure with the interface font of Windows when Qt does not have it
    and Windows' fonts are there (off screen on Windows), at 9 pt, whatever
    other families Qt has: those of icons that qtawesome leaves are no
    letters. The application's font and its font database as they were
    after. Yields whether the test measures with letters: Segoe UI where
    Windows' fonts are, any family elsewhere (Linux and macOS off screen
    have the system's)."""
    from PySide6.QtGui import QFont, QFontDatabase

    app = QApplication.instance() or QApplication([])
    added = []
    font = QFont(app.font())
    folder = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    windows = (folder / WINDOWS_FONTS[0]).exists()
    if windows and WINDOWS_FAMILY not in QFontDatabase.families():
        added = [QFontDatabase.addApplicationFont(str(folder / name))
                 for name in WINDOWS_FONTS if (folder / name).exists()]
        if any(index >= 0 for index in added):
            app.setFont(QFont(WINDOWS_FAMILY, WINDOWS_POINT_SIZE))
    try:
        if windows:
            yield WINDOWS_FAMILY in QFontDatabase.families()
        else:
            yield bool(QFontDatabase.families())
    finally:
        if added:
            app.setFont(font)
        for index in added:
            if index >= 0:
                QFontDatabase.removeApplicationFont(index)


def header_lines(header, logical: int) -> list[str]:
    """The lines the header paints for column ``logical``: those of
    ``shown_text`` (a header of :mod:`ogr_ui.columns`), or its label."""
    if hasattr(header, "shown_text"):
        shown = header.shown_text(logical)
    else:
        shown = header.model().headerData(logical, header.orientation(),
                                          Qt.ItemDataRole.DisplayRole)
    return str(shown or "").split("\n")


def header_need(header, logical: int, line: str) -> int:
    """The width the header needs to show ``line`` in column ``logical``,
    as ``QHeaderView::sectionSizeFromContents`` measures a section: in the
    font of the model (``FontRole``) or of the header, bold, because a
    highlighted section is painted bold."""
    from PySide6.QtGui import QFont, QFontMetrics
    option = QStyleOptionHeaderV2()
    header.initStyleOption(option)
    header.initStyleOptionForIndex(option, logical)
    value = header.model().headerData(logical, header.orientation(),
                                      Qt.ItemDataRole.FontRole)
    font = QFont(value) if isinstance(value, QFont) else QFont(header.font())
    font.setBold(True)
    option.fontMetrics = QFontMetrics(font)
    option.text = line
    style = header.style()
    size = style.sizeFromContents(QStyle.ContentsType.CT_HeaderSection,
                                  option, QSize(), header)
    if header.isSortIndicatorShown():
        size.setWidth(size.width() + size.height() + style.pixelMetric(
            QStyle.PixelMetric.PM_HeaderMargin, option, header))
    return size.width()


def combo_need(combo: QComboBox) -> int:
    """The width ``combo`` needs to show the entry it shows, whole."""
    option = QStyleOptionComboBox()
    combo.initStyleOption(option)
    metrics = combo.fontMetrics()
    text = metrics.horizontalAdvance(combo.currentText())
    if not combo.itemIcon(combo.currentIndex()).isNull():
        text += combo.iconSize().width() + 4
    return combo.style().sizeFromContents(
        QStyle.ContentsType.CT_ComboBox, option,
        QSize(text, metrics.height()), combo).width()


def line_room(line) -> int:
    """The width a line edit has for its text now: what its style leaves
    for its contents, less its text margins and the 2 px each side Qt keeps
    (``QLineEditPrivate::horizontalMargin``)."""
    option = QStyleOptionFrame()
    line.initStyleOption(option)
    contents = line.style().subElementRect(
        QStyle.SubElement.SE_LineEditContents, option, line)
    margins = line.textMargins()
    return contents.width() - margins.left() - margins.right() - 4


def _list_cuts(view) -> list[tuple]:
    out = []
    model = view.model()
    room = view.viewport().width()
    option = QStyleOptionViewItem()
    option.initFrom(view)
    for row in range(model.rowCount()):
        index = model.index(row, view.modelColumn())
        need = view.itemDelegateForIndex(index).sizeHint(option, index).width()
        if room < need:
            out.append(("entry", row, view.modelColumn(),
                        model.data(index), room, need))
    return out


def cuts(view, rows=None) -> list[tuple]:
    """What ``view`` does not show whole, as ``(what, row, column, text,
    width, needed)``; ``what`` is ``"header"``, ``"header height"``,
    ``"cell"``, ``"widget"`` or ``"entry"`` (a list). ``rows``: the rows of
    a table to look at (all by default)."""
    if isinstance(view, QListView):
        return _list_cuts(view)
    if not isinstance(view, QTableView):
        raise TypeError(f"cuts() measures a table or a list, not {type(view).__name__}")
    out = []
    model = view.model()
    if model is None:
        return out
    header = view.horizontalHeader()
    grid = 1 if view.showGrid() else 0
    rows = range(model.rowCount()) if rows is None else rows
    for column in range(model.columnCount()):
        if header.isSectionHidden(column):
            continue
        width = header.sectionSize(column)
        if not header.isHidden():
            lines = header_lines(header, column)
            for line in lines:
                need = header_need(header, column, line)
                if width < need:
                    out.append(("header", -1, column, line, width, need))
            tall = header.fontMetrics().lineSpacing() * len(lines)
            if len(lines) > 1 and header.height() < tall:
                out.append(("header height", -1, column, "\n".join(lines),
                            header.height(), tall))
        option = QStyleOptionViewItem()
        option.initFrom(view)
        for row in rows:
            index = model.index(row, column)
            widget = view.indexWidget(index)
            if widget is None:
                need = view.itemDelegateForIndex(index).sizeHint(
                    option, index).width()
                if width - grid < need:
                    out.append(("cell", row, column, model.data(index),
                                width - grid, need))
                continue
            if isinstance(widget, QComboBox):
                need, have, text = combo_need(widget), widget.width(), widget.currentText()
            elif isinstance(widget, QAbstractSpinBox):
                line = widget.lineEdit()
                text = line.text()
                need = line.fontMetrics().horizontalAdvance(text) + 1
                have = line_room(line)
            elif isinstance(widget, QLabel):
                need, have, text = widget.sizeHint().width(), widget.width(), widget.text()
            else:
                continue
            if have < need:
                out.append(("widget", row, column, text, have, need))
    return out
