# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
The number boxes of the suite (OGR GUI 0.1.4, spec 005; 0.2.8, spec 016),
and the cells of a table whose numbers are kept as text.

A ``QDoubleSpinBox`` follows the locale of the **machine**, not the
language of the program: on a machine configured for Spain it shows
``2,500`` and reads ``2.5`` as 25, a range or a tolerance ten times too
large with no warning (OGR FEM2D, T37 of its spec 006). And with the C or
an English locale it takes a comma as a thousands separator: ``1,000`` is
a thousand.

:class:`NumberBox` is a ``QDoubleSpinBox`` that does neither, on any
machine and in any language (the owner's decision of 2026-11-28):

* it shows the value with a decimal point and no thousands separator,
  written by :func:`ogr_ui.numbers.format_number`;
* it lets in a sign, figures, **one** point and an exponent. A comma, a
  second point or a letter does not go in, typed or pasted.

Since 0.2.8 what it shows is what it holds, and it says why it refuses
(the owner's decision of 2026-12-22; OGR Slip2D 0.1.592 to 0.1.597). Up to
0.2.7 «150» in a box up to 100 was shown and held 15, and «1,2» became 12
without a word:

* a comma shows a tip under the box and emits ``comma_refused``;
* a figure that takes the number out of the range, or past the decimals,
  does not go in and a tip says the range or the decimals; one that can
  still get into the range does (the 5 of 50, with a minimum of 10);
* Enter on what is not a number of the box (``-``, ``1e``, that 5) puts it
  right and does not reach the dialog. It goes back to the last value, as
  on leaving a Qt box, and a number out of the range is said.

Everything else is Qt's: the range, the decimals, the step, the prefix and
the suffix, the special text of the minimum.

With ``scientific`` the value is shown as ``1.500e+03`` and ``decimals()``
are the places of that mantissa, for what is typed and for what the program
sets; only an end of the range is held with more. A number out of the range
goes in while an exponent can bring it back (the 4.54 of ``4.54e-5``, with
a maximum of 1), and left like that it becomes the nearest end.
:class:`PreciseNumberBox` does the same and shows every figure.

:func:`keep_value` and :func:`kept_value` load a number into any spin box
and get it back to the last bit while nobody edits it. For the cells of a
table, :func:`number_cell` and :func:`cell_number` (0.2.12, spec 022).

A box sets a locale of its own (the C one, rejecting group separators)
and never the application's default one.

Author: Samuel Sáez López
"""
from __future__ import annotations

import math
import re
import weakref

import shiboken6
from PySide6.QtCore import QLocale, QPoint, Qt, QTimer, Signal
from PySide6.QtGui import QValidator
from PySide6.QtWidgets import (QApplication, QDoubleSpinBox, QLineEdit,
                               QStyledItemDelegate, QTableWidgetItem, QToolTip)

from ogr_ui.i18n import tr
from ogr_ui.numbers import NUMBER, exact_text, format_number, read_number

#: What the box takes while it is being written: a sign, figures, one
#: point and an exponent, each perhaps not finished yet.
_WRITING = re.compile(r"[-+]?\d*(?:\.\d*)?(?:[eE][-+]?\d*)?")

#: A finished exponent that is not negative: more figures only take the
#: number further from zero.
_GROWING = re.compile(r"[eE]\+?\d+$")

#: Qt's most decimals (DBL_MAX_10_EXP + DBL_DIG): with them its rounding
#: gives every number back as it is.
_ALL_DECIMALS = 323


def _c_locale() -> QLocale:
    loc = QLocale.c()
    loc.setNumberOptions(QLocale.NumberOption.OmitGroupSeparator
                         | QLocale.NumberOption.RejectGroupSeparator)
    return loc


# ----------------------------------------------------------------------
# What is said, next to the box
# ----------------------------------------------------------------------
def _say(widget, text: str) -> None:
    if widget.isVisible():
        QToolTip.showText(widget.mapToGlobal(QPoint(0, widget.height())),
                          text, widget)


def _say_after(widget, text: str) -> None:
    """:func:`_say` once the focus has moved and the mouse is up: Qt closes
    a tip with the next change of focus or click, so one shown while the
    box is being left was never seen."""
    ref = weakref.ref(widget)

    def later() -> None:
        it = ref()
        if it is None or not shiboken6.isValid(it):
            return
        if QApplication.mouseButtons() != Qt.MouseButton.NoButton:
            QTimer.singleShot(50, later)
        else:
            _say(it, text)
    QTimer.singleShot(0, later)


def say_decimal_point(widget) -> None:
    """The tip of a refused comma, just under ``widget``."""
    _say(widget, tr("The decimal mark is the point: write 1.2, not 1,2."))


def range_text(box) -> str:
    """The range of ``box``, in words."""
    return tr("The value goes from {0} to {1}.").format(
        exact_text(box.minimum()), exact_text(box.maximum()))


# ----------------------------------------------------------------------
# The boxes
# ----------------------------------------------------------------------
class NumberBox(QDoubleSpinBox):
    """A ``QDoubleSpinBox`` that shows and takes a decimal point, and only
    a point, whatever the machine's locale and the program's language; that
    holds what it shows; and that says why it refuses what it refuses."""

    #: a comma was refused, typed or pasted
    comma_refused = Signal()

    def __init__(self, parent=None, scientific: bool = False):
        super().__init__(parent)
        self._scientific = bool(scientific)
        self._places = super().decimals()
        if self._scientific:
            # Qt rounds to places after the point: 4.54e-5 was 0
            super().setDecimals(_ALL_DECIMALS)
        self.setLocale(_c_locale())
        self.setGroupSeparatorShown(False)

    # ------------------------------------------------------------------
    # The decimals of the mantissa, in scientific notation
    # ------------------------------------------------------------------
    def decimals(self) -> int:
        return self._places if self._scientific else super().decimals()

    def setDecimals(self, places: int) -> None:  # noqa: N802 (Qt API)
        if not self._scientific:
            super().setDecimals(places)
            return
        self._places = max(0, int(places))
        self.setValue(self.value())

    def setValue(self, value: float) -> None:  # noqa: N802 (Qt API)
        if self._scientific:
            value = float(format_number(value, self._places, scientific=True))
        super().setValue(value)

    def stepBy(self, steps: int) -> None:  # noqa: N802 (Qt API)
        super().stepBy(steps)
        if self._scientific:
            self.setValue(self.value())
            self.selectAll()

    # ------------------------------------------------------------------
    # Text and value
    # ------------------------------------------------------------------
    def _body(self, text: str) -> str:
        t = text
        if self.prefix() and t.startswith(self.prefix()):
            t = t[len(self.prefix()):]
        if self.suffix() and t.endswith(self.suffix()):
            t = t[:-len(self.suffix())]
        return t.strip()

    def _is_special(self, text: str) -> bool:
        special = self.specialValueText()
        return bool(special) and text == special

    def textFromValue(self, value: float) -> str:  # noqa: N802 (Qt API)
        return format_number(value, self.decimals(),
                             scientific=self._scientific)

    def valueFromText(self, text: str) -> float:  # noqa: N802 (Qt API)
        if self._is_special(text):
            return self.minimum()
        try:
            return read_number(self._body(text))
        except ValueError:
            return self.value()

    # ------------------------------------------------------------------
    # What goes in
    # ------------------------------------------------------------------
    def _takes_exponents(self) -> bool:
        """Whether a number out of the range goes in while an exponent can
        still bring it back."""
        return self._scientific

    def _past_the_end(self, value: float, body: str) -> bool:
        """Whether ``value`` is out of the range and more figures cannot
        bring it back: they only take it further from zero. The sign is the
        one written: «-0» is on its way to -0.3."""
        if self._takes_exponents() and not _GROWING.search(body):
            return False
        return (value < self.minimum() if body.startswith("-")
                else value > self.maximum())

    def _fits(self, value: float) -> bool:
        """Whether the box shows ``value`` as it is."""
        if value in (self.minimum(), self.maximum()):
            return True
        return float(format_number(value, self.decimals(),
                                   scientific=self._scientific)) == value

    def _places_text(self) -> str:
        if self._scientific:
            return tr("Figures: {0} at most.").format(self.decimals() + 1)
        return tr("Decimal places: {0} at most.").format(self.decimals())

    def validate(self, text: str, pos: int):
        if self._is_special(text):
            return QValidator.State.Acceptable, text, pos
        body = self._body(text)
        if not _WRITING.fullmatch(body):
            if "," in body:
                self.comma_refused.emit()
                say_decimal_point(self)
            return QValidator.State.Invalid, text, pos
        if not NUMBER.fullmatch(body):
            # "", "-", "1e", "1e-": on the way to a number
            return QValidator.State.Intermediate, text, pos
        try:
            value = read_number(body)
        except ValueError:
            value = float(body)             # 1e999: past any end
        if self._past_the_end(value, body):
            _say(self, range_text(self))
            return QValidator.State.Invalid, text, pos
        if not self._fits(value):
            _say(self, self._places_text())
            return QValidator.State.Invalid, text, pos
        if self.minimum() <= value <= self.maximum():
            return QValidator.State.Acceptable, text, pos
        return QValidator.State.Intermediate, text, pos

    # ------------------------------------------------------------------
    # Putting right what is not a number of the box
    # ------------------------------------------------------------------
    def fixup(self, text: str) -> str:
        """Called by Qt on Enter and on leaving the box, with a text that
        is not acceptable. What this gives back unchanged, Qt replaces with
        the last value."""
        try:
            value = read_number(self._body(text))
        except ValueError:
            return text
        inside = min(max(value, self.minimum()), self.maximum())
        if inside == value:
            return text
        _say_after(self, range_text(self))
        if not self._takes_exponents():
            return text
        return self.prefix() + exact_text(inside) + self.suffix()

    def keyPressEvent(self, event) -> None:  # noqa: N802 (Qt API)
        # Enter on what is not a number of the box puts it right and stops
        # here: the dialog was accepted with a number nobody had seen
        if (event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
                and not self.lineEdit().hasAcceptableInput()):
            self.interpretText()
            self.selectAll()
            self.editingFinished.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class PreciseNumberBox(NumberBox):
    """A number box that shows and holds the number it is given to the last
    bit (OGR Slip2D's, v0.1.192; here since 0.2.8, spec 016).

    For a parameter whose size is not known beforehand: any fixed count of
    decimals loses the small ones (the Hoek-Brown ``s`` of a GSI-10 rock
    mass, 4.54e-5, came back 0 from a box of four). It shows the shortest
    text that reads back as the same number and takes an exponent.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDecimals(_ALL_DECIMALS)

    def textFromValue(self, value: float) -> str:  # noqa: N802 (Qt API)
        return exact_text(value)

    def _takes_exponents(self) -> bool:
        return True

    def _fits(self, value: float) -> bool:
        return True


# ----------------------------------------------------------------------
# A number nobody touched
# ----------------------------------------------------------------------
def keep_value(box, stored, shown=None) -> None:
    """Load ``stored`` into a spin box, of numbers or of integers, so that
    :func:`kept_value` gives it back exactly.

    A box rounds to its decimals and clips to its range, and a dialog writes
    every box on OK: opening it and accepting it changed numbers nobody had
    touched. The range is widened to take the value in: what is stored is
    what is shown. ``shown`` is for a box that shows something else than
    what is stored (a magnitude).
    """
    value = stored if shown is None else shown
    box._kept_value = None                  # for who reads it in between
    if value < box.minimum():
        box.setMinimum(value)
    if value > box.maximum():
        box.setMaximum(value)
    box.setValue(value)
    box._kept_value = (box.value(), stored)
    # a number written in the box is the user's, also when it is the one
    # shown: 9.807 typed over a stored 9.80665
    if not getattr(box, "_kept_watched", False):
        box._kept_watched = True
        ref = weakref.ref(box)

        def written(_text) -> None:
            it = ref()
            if it is not None:
                it._kept_value = None
        box.lineEdit().textEdited.connect(written)


def kept_value(box):
    """The value of the box, or what :func:`keep_value` loaded while the box
    still shows it and nobody has written in it."""
    kept, now = getattr(box, "_kept_value", None), box.value()
    return kept[1] if kept is not None and kept[0] == now else now


# ----------------------------------------------------------------------
# The cells of a table
# ----------------------------------------------------------------------
#: What :func:`number_cell` keeps in a cell: the number stored, the one
#: shown and the text it was shown with. Far from ``UserRole``, where the
#: programs keep their own data of a cell.
_STORED = Qt.ItemDataRole.UserRole + 0x4F4752
_NUMBER = _STORED + 1
_TEXT = _STORED + 2


def number_cell(stored, text: str, shown=None) -> QTableWidgetItem:
    """A cell that shows ``text`` and holds the number ``stored``, whole:
    :func:`keep_value` for a table (0.2.12, spec 022; OGR Slip2D's D559).

    A table shows a number with a few figures and was read back from that
    text: accepting one with nothing touched moved an elevation of 4171234.5
    to 4171230. ``shown`` is for a table in another unit than the one stored:
    the number ``text`` writes, which the cell opens with. ``ValueError`` if
    a number is not finite: a cell with none is a ``QTableWidgetItem("")``.
    """
    stored = float(stored)
    number = stored if shown is None else float(shown)
    if not (math.isfinite(stored) and math.isfinite(number)):
        raise ValueError(f"not a finite number: {stored!r}, {shown!r}")
    item = QTableWidgetItem(text)
    item.setData(_TEXT, text)
    item.setData(_NUMBER, number)
    item.setData(_STORED, stored)
    return item


def _holds(data) -> bool:
    """Whether the cell, given its ``data``, still holds the number
    :func:`number_cell` put in it: nobody has written, and the program has
    not changed its text."""
    return (data(_STORED) is not None
            and data(Qt.ItemDataRole.EditRole) == data(_TEXT))


def cell_number(item, convert=None) -> float:
    """The number of a cell: what :func:`number_cell` stored in it while
    nobody writes there, and else the one its text says, through ``convert``
    if given (from the unit shown to the one stored). ``ValueError`` with no
    cell, an empty one or a text that is not a number with a decimal
    point."""
    if item is None:
        raise ValueError("there is no cell")
    if _holds(item.data):
        return item.data(_STORED)
    number = read_number(item.text())
    return number if convert is None else convert(number)


class _CellValidator(QValidator):
    """The rule of :class:`NumberBox` for the text editor of a cell. An
    empty cell is a finished one: Qt does not take an editor whose text is
    not acceptable, and empty is «no datum»."""

    def __init__(self, edit: QLineEdit):
        super().__init__(edit)
        self._edit = edit

    def validate(self, text: str, pos: int):
        body = text.strip()
        if not _WRITING.fullmatch(body):
            if "," in body:
                say_decimal_point(self._edit)
            return QValidator.State.Invalid, text, pos
        if not body or NUMBER.fullmatch(body):
            return QValidator.State.Acceptable, text, pos
        return QValidator.State.Intermediate, text, pos


class NumberCellDelegate(QStyledItemDelegate):
    """The editor of a column whose numbers are kept as text.

    Such a table reads each cell with ``float`` and skips the row that does
    not read: a vertex typed «2,5» vanished without a word. With this
    delegate the comma does not go in, and is said.

    A cell of :func:`number_cell` opens with its whole number, so changing
    one figure does not lose the ones the table does not show. What the user
    writes is the user's, also when it is the text that was shown; opened
    and left, the cell does not change (0.2.12, spec 022).
    """

    def createEditor(self, parent, option, index):  # noqa: N802 (Qt API)
        edit = QLineEdit(parent)
        edit.setValidator(_CellValidator(edit))
        return edit

    def setEditorData(self, editor, index) -> None:  # noqa: N802 (Qt API)
        editor._opened_with = None
        if not _holds(index.data):
            super().setEditorData(editor, index)
            return
        editor._opened_with = exact_text(index.data(_NUMBER))
        editor.setText(editor._opened_with)

    def setModelData(self, editor, model, index) -> None:  # noqa: N802
        if index.data(_STORED) is None:
            super().setModelData(editor, model, index)
            return
        text = editor.text()
        if not editor.isModified() and text == editor._opened_with:
            return
        # the text first: each change reloads the open editor
        model.setData(index, text, Qt.ItemDataRole.EditRole)
        model.setData(index, None, _STORED)


def number_columns(table, *columns: int) -> None:
    """Give ``columns`` of ``table`` the number editor (the table owns it)."""
    delegate = NumberCellDelegate(table)
    for column in columns:
        table.setItemDelegateForColumn(column, delegate)
