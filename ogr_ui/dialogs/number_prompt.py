# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
Asking for one number (OGR GUI 0.2.8, spec 016).

``QInputDialog.getDouble`` builds a spin box of its own, which follows the
locale of the machine: on a Spanish one «1.2» was read as 12, in a program
whose every other box takes the point (OGR Slip2D 0.1.594, thirteen
prompts). :func:`ask_number` takes the same arguments in the same order and
asks with a :class:`ogr_ui.widgets.NumberBox`, whose rules it follows; the
application's default locale is not touched.

The title and the label are the program's, already through ``tr()``; the
buttons are Qt's, in the language of its catalogue.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QLabel,
                               QVBoxLayout)

from ogr_ui.widgets.number_box import (NumberBox, keep_value, kept_value,
                                       range_text)


class NumberPrompt(QDialog):
    """The dialog of :func:`ask_number`: a label, a box, OK and Cancel. OK
    is off, with the range as its reason, while the box holds no number of
    its own."""

    def __init__(self, parent, title: str, label: str, value: float = 0.0,
                 minimum: float = -2147483647.0,
                 maximum: float = 2147483647.0, decimals: int = 1, *,
                 step: float = 1.0):
        super().__init__(parent)
        self.setWindowTitle(title)
        lay = QVBoxLayout(self)
        text = QLabel(label)
        lay.addWidget(text)
        self.box = NumberBox()
        self.box.setDecimals(decimals)
        self.box.setRange(minimum, maximum)
        self.box.setSingleStep(step)
        # a start out of the range starts at its end, as in Qt's dialog
        keep_value(self.box, min(max(value, minimum), maximum))
        text.setBuddy(self.box)
        lay.addWidget(self.box)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)
        self._ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
        # Qt puts a text right without textChanged: editingFinished tells it
        self.box.lineEdit().textChanged.connect(self._gate)
        self.box.editingFinished.connect(self._gate)
        self.box.selectAll()

    def _gate(self, *_args) -> None:
        good = self.box.lineEdit().hasAcceptableInput()
        self._ok.setEnabled(good)
        self._ok.setToolTip("" if good else range_text(self.box))

    def number(self) -> float:
        """The number of the box; the one given, exactly, if untouched."""
        return kept_value(self.box)


def ask_number(parent, title: str, label: str, value: float = 0.0,
               minimum: float = -2147483647.0,
               maximum: float = 2147483647.0, decimals: int = 1, *,
               step: float = 1.0) -> tuple[float, bool]:
    """Ask for a number: ``(number, True)``, or ``(value, False)`` if it is
    cancelled. In place of ``QInputDialog.getDouble``."""
    dialog = NumberPrompt(parent, title, label, value, minimum, maximum,
                          decimals, step=step)
    try:
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return dialog.number(), True
        return value, False
    finally:
        dialog.deleteLater()
