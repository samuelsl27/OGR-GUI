# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
The user's own colour table, edited inside the Contour Options dialog
(OGR GUI 0.2.11, spec 019).

A name, how the colours are used (blended, or one flat colour per band) and
the colours from the lowest value to the highest. A colour is picked with
Qt's colour dialog or written as ``#rrggbb`` in its row; one written any
other way does not go in, and the note under the list says so.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPixmap
from PySide6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

from ogr_ui.contours import (
    MAX_BANDS,
    TABLE_BANDS,
    TABLE_INTERPOLATED,
    is_colour,
)
from ogr_ui.i18n import tr

_MODES = [
    (TABLE_INTERPOLATED, "Interpolated"),
    (TABLE_BANDS, "One colour per interval"),
]
#: With one colour there is nothing to tell apart.
_FEWEST = 2
_COLOUR = Qt.ItemDataRole.UserRole


class ColourTableEditor(QGroupBox):
    """The name, the use and the colours of a custom table."""

    #: the name, the use or a colour changed, by the user
    changed = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(tr("Custom table"), parent)
        self._usage_note = ""
        v = QVBoxLayout(self)
        form = QFormLayout()
        self.ed_name = QLineEdit()
        self.ed_name.setMaxLength(60)
        form.addRow(tr("Name:"), self.ed_name)
        self.cbo_use = QComboBox()
        for key, label in _MODES:
            self.cbo_use.addItem(tr(label), key)
        form.addRow(tr("Colours:"), self.cbo_use)
        v.addLayout(form)
        v.addWidget(QLabel(tr("From the lowest value to the highest:")))
        self.list = QListWidget()
        self.list.setIconSize(QSize(48, 16))
        self.list.setMinimumHeight(120)
        v.addWidget(self.list, 1)
        self.btn_add = QPushButton(tr("Add"))
        self.btn_remove = QPushButton(tr("Remove"))
        self.btn_up = QPushButton(tr("Move up"))
        self.btn_down = QPushButton(tr("Move down"))
        self.btn_pick = QPushButton(tr("Choose colour..."))
        grid = QGridLayout()
        for k, (button, slot) in enumerate((
                (self.btn_add, self._add), (self.btn_remove, self._remove),
                (self.btn_up, self._up), (self.btn_down, self._down))):
            button.clicked.connect(slot)
            grid.addWidget(button, k // 2, k % 2)
        self.btn_pick.clicked.connect(self._pick)
        grid.addWidget(self.btn_pick, 2, 0, 1, 2)
        for button in (self.btn_add, self.btn_remove, self.btn_up,
                       self.btn_down, self.btn_pick):
            # Enter is the dialog's OK, not the last button pressed
            button.setAutoDefault(False)
        v.addLayout(grid)
        self.lbl_note = QLabel("")
        self.lbl_note.setWordWrap(True)
        # room for its lines from the start: the list does not jump
        self.lbl_note.setMinimumHeight(
            2 * self.lbl_note.fontMetrics().lineSpacing())
        self.lbl_note.setAlignment(Qt.AlignmentFlag.AlignTop
                                   | Qt.AlignmentFlag.AlignLeft)
        v.addWidget(self.lbl_note)

        self.ed_name.textChanged.connect(lambda _t: self.changed.emit())
        self.cbo_use.currentIndexChanged.connect(
            lambda _i: self.changed.emit())
        self.list.itemChanged.connect(self._written)
        self.list.currentRowChanged.connect(lambda _r: self._sync())
        self._sync()

    # ------------------------------------------------------------------
    def name(self) -> str:
        return self.ed_name.text().strip()

    def use(self) -> str:
        return self.cbo_use.currentData()

    def colours(self) -> tuple:
        return tuple(self.list.item(i).data(_COLOUR)
                     for i in range(self.list.count()))

    def set_table(self, name: str, use: str, colours) -> None:
        """Show a table; ``changed`` is not emitted."""
        blocked = self.blockSignals(True)
        try:
            self.ed_name.setText(name)
            self.cbo_use.setCurrentIndex(max(0, self.cbo_use.findData(use)))
            self._fill(colours, 0)
        finally:
            self.blockSignals(blocked)

    def set_blended_only(self, on: bool) -> None:
        """In a smooth gradient there are no intervals to give a colour."""
        self.cbo_use.setEnabled(not on)
        self.cbo_use.setToolTip(
            tr("A smooth gradient has no intervals: it always blends the "
               "colours.") if on else "")

    def set_usage_note(self, text: str) -> None:
        """What the dialog says of the table: colours missing or left over."""
        self._usage_note = text
        self.lbl_note.setText(text)

    # ------------------------------------------------------------------
    def _fill(self, colours, row: int) -> None:
        blocked = self.list.blockSignals(True)
        try:
            self.list.clear()
            for colour in colours:
                item = QListWidgetItem()
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEditable)
                self._paint(item, colour)
                self.list.addItem(item)
            if self.list.count():
                self.list.setCurrentRow(min(max(row, 0),
                                            self.list.count() - 1))
        finally:
            self.list.blockSignals(blocked)
        self._sync()

    def _paint(self, item, colour: str) -> None:
        swatch = QPixmap(self.list.iconSize())
        swatch.fill(QColor(colour))
        item.setIcon(QIcon(swatch))
        item.setText(colour)
        item.setData(_COLOUR, colour)

    def _sync(self) -> None:
        row, n = self.list.currentRow(), self.list.count()
        self.btn_add.setEnabled(n < MAX_BANDS)
        self.btn_add.setToolTip(
            "" if n < MAX_BANDS else
            tr("A table has {0} colours at most.").format(MAX_BANDS))
        self.btn_remove.setEnabled(row >= 0 and n > _FEWEST)
        self.btn_remove.setToolTip(
            "" if n > _FEWEST else
            tr("A table has {0} colours at least.").format(_FEWEST))
        self.btn_up.setEnabled(row > 0)
        self.btn_down.setEnabled(0 <= row < n - 1)
        self.btn_pick.setEnabled(row >= 0)

    def _change(self, colours, row: int) -> None:
        self._fill(colours, row)
        self.lbl_note.setText(self._usage_note)
        self.changed.emit()

    # ------------------------------------------------------------------
    def _add(self) -> None:
        """A copy of the selected colour, after it, ready to be changed."""
        colours, row = list(self.colours()), self.list.currentRow()
        colours.insert(row + 1, colours[row] if row >= 0 else "#808080")
        self._change(colours, row + 1)

    def _remove(self) -> None:
        colours, row = list(self.colours()), self.list.currentRow()
        if row >= 0 and len(colours) > _FEWEST:
            del colours[row]
            self._change(colours, row)

    def _swap(self, other: int) -> None:
        colours, row = list(self.colours()), self.list.currentRow()
        if row >= 0 and 0 <= other < len(colours):
            colours[row], colours[other] = colours[other], colours[row]
            self._change(colours, other)

    def _up(self) -> None:
        self._swap(self.list.currentRow() - 1)

    def _down(self) -> None:
        self._swap(self.list.currentRow() + 1)

    def _pick(self) -> None:
        item = self.list.currentItem()
        if item is None:
            return
        dialog = QColorDialog(QColor(item.data(_COLOUR)), self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.colorSelected.connect(self._picked)
        dialog.open()

    def _picked(self, colour: QColor) -> None:
        colours, row = list(self.colours()), self.list.currentRow()
        if row >= 0 and colour.isValid():
            colours[row] = colour.name()
            self._change(colours, row)

    def _written(self, item) -> None:
        """The text of a row, written by the user."""
        text = item.text().strip()
        text = text if text.startswith("#") else "#" + text
        good = is_colour(text)
        blocked = self.list.blockSignals(True)
        try:
            self._paint(item, text.lower() if good else item.data(_COLOUR))
        finally:
            self.list.blockSignals(blocked)
        if good:
            self.lbl_note.setText(self._usage_note)
            self.changed.emit()
        else:
            self.lbl_note.setText(tr("Write a colour as #rrggbb, for example "
                                     "#1f77b4."))
