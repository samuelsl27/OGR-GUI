# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.8 — a number box says why it refuses, and what it shows is what
it holds (spec 016).

Asked by OGR Slip2D, whose ``tests/test_number_box_v1592.py`` this adapts.
Measured in 0.2.7, key by key: «150» in a box up to 100 was shown and held
15; «1,2» became 12 without a word; «1.239» with two decimals was shown as
1.24 and held 1.239.

The invariants, typed with the keyboard on a Spanish, an English and a
German machine:

* **a comma is said** (RF-1): it does not go in, typed or pasted, the box
  keeps what it had, emits ``comma_refused`` once and shows a tip that names
  the point, in both languages;
* **what is shown is what is held** (RF-2 to RF-4): a figure that takes the
  number out of the range, or past the decimals, does not go in and is
  said; what can still get into the range does;
* **Enter** (RF-8, RF-9) puts right what is not a number of the box and
  leaves the dialog open; the range is said, also on leaving with Tab;
* **scientific** (RF-5 to RF-7): ``decimals()`` are those of the mantissa,
  and a number out of the range goes in while an exponent can bring it back;
* **the exact box, the cells and the lone number** (RF-10, RF-11, RF-13);
* **the census** reads the texts of ``ask_number`` (RF-16).

Every test puts back the language, Qt's default locale and the clipboard,
and hides the tip (rule 5). No dialog is run with ``exec()``.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import contextlib

_MACHINES = ("es_ES", "en_US", "de_DE")

_COMMA = {"en": "The decimal mark is the point: write 1.2, not 1,2.",
          "es": "El separador decimal es el punto: escribe 1.2, no 1,2."}


def _app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@contextlib.contextmanager
def _language(code):
    from ogr_ui.i18n import current_language, set_language
    before = current_language()
    set_language(code)
    try:
        yield
    finally:
        set_language(before)


@contextlib.contextmanager
def _machine(name):
    """Qt's default locale set to ``name`` and put back (rule 5)."""
    from PySide6.QtCore import QLocale
    _app()
    before = QLocale()
    QLocale.setDefault(QLocale(name))
    try:
        yield
    finally:
        QLocale.setDefault(before)


@contextlib.contextmanager
def _clipboard(text):
    from PySide6.QtWidgets import QApplication
    cb = QApplication.clipboard()
    before = cb.text()
    cb.setText(text)
    try:
        yield
    finally:
        cb.setText(before)


@contextlib.contextmanager
def _shown(widget):
    """``widget`` on the (offscreen) screen, then closed and freed."""
    import shiboken6
    app = _app()
    _tip()
    widget.show()
    try:
        yield widget
    finally:
        _tip()
        if shiboken6.isValid(widget):
            widget.close()
            shiboken6.delete(widget)
        app.processEvents()


@contextlib.contextmanager
def _box(lo=0.0, hi=100.0, value=5.0, decimals=2, **kw):
    from ogr_ui.widgets import NumberBox
    _app()
    box = NumberBox(**kw)
    box.setDecimals(decimals)
    box.setRange(lo, hi)
    box.setValue(value)
    with _shown(box):
        yield box


@contextlib.contextmanager
def _precise(lo=0.0, hi=1.0, value=0.5):
    from ogr_ui.widgets import PreciseNumberBox
    _app()
    box = PreciseNumberBox()
    box.setRange(lo, hi)
    box.setValue(value)
    with _shown(box):
        yield box


def _typed(box, text):
    """What the box shows and holds after the keys, before leaving it."""
    from PySide6.QtTest import QTest
    box.selectAll()
    QTest.keyClicks(box, text)
    return box.cleanText(), box.value()


def _enter(widget):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    QTest.keyClick(widget, Qt.Key.Key_Return)
    _app().processEvents()          # a cell takes its text from the queue


def _tip():
    """The text of the tip shown since the last call, or nothing."""
    import shiboken6
    from PySide6.QtWidgets import QToolTip
    text = QToolTip.text()
    # hideText() leaves it for a moment, with its text
    for w in _app().topLevelWidgets():
        if w.metaObject().className() == "QTipLabel":
            shiboken6.delete(w)
    return text


# ======================================================================
# The comma (RF-1)
# ======================================================================
class TestTheComma:
    def test_typed_it_does_not_go_in_and_is_said(self):
        for machine in _MACHINES:
            for code in ("en", "es"):
                with _machine(machine), _language(code), _box() as box:
                    said = []
                    box.comma_refused.connect(lambda: said.append(1))
                    assert _typed(box, "1,2")[0] == "12", (machine, code)
                    assert said == [1], (machine, code, said)
                    assert _tip() == _COMMA[code], (machine, code)

    def test_pasted_it_changes_nothing_and_is_said(self):
        for text in ("2,5", "1.234,56", "1,000.5"):
            with _machine("es_ES"), _box(value=7.0) as box, _clipboard(text):
                said = []
                box.comma_refused.connect(lambda: said.append(1))
                box.selectAll()
                box.lineEdit().paste()
                assert (box.text(), box.value()) == ("7.00", 7.0), text
                assert said == [1], (text, said)
                assert _tip() == _COMMA["en"], text

    def test_a_point_or_a_letter_is_not_a_comma(self):
        with _box() as box:
            said = []
            box.comma_refused.connect(lambda: said.append(1))
            assert _typed(box, "1.2a") == ("1.2", 1.2)
            assert not said and _tip() == ""

    def test_the_comma_of_a_suffix_is_not_one(self):
        with _box() as box:
            said = []
            box.comma_refused.connect(lambda: said.append(1))
            box.setSuffix(" m, wet")
            assert _typed(box, "2.5") == ("2.5", 2.5)
            assert not said


# ======================================================================
# The range and the decimals (RF-2 to RF-4)
# ======================================================================
class TestWhatIsShownIsWhatIsUsed:
    def test_a_figure_past_the_range_does_not_go_in(self):
        for machine in _MACHINES:
            with _machine(machine), _box() as box:
                assert _typed(box, "150") == ("15", 15.0), machine
                assert _tip() == "The value goes from 0 to 100."
                _enter(box)
                assert (box.text(), box.value()) == ("15.00", 15.0)

    def test_on_the_negative_side(self):
        with _box(lo=-90.0, hi=90.0) as box:
            assert _typed(box, "-120") == ("-12", -12.0)
            assert _tip() == "The value goes from -90 to 90."
        with _box(lo=0.0, hi=9.5) as box:
            assert _typed(box, "-3") == ("-", 5.0)
            assert _tip() == "The value goes from 0 to 9.5."

    def test_the_range_is_said_in_spanish(self):
        with _language("es"), _box() as box:
            _typed(box, "150")
            assert _tip() == "El valor va de 0 a 100."

    def test_what_can_still_get_into_the_range_goes_in(self):
        with _box(lo=10.0, value=20.0) as box:
            assert _typed(box, "5") == ("5", 20.0)
            assert _tip() == ""
            assert _typed(box, "55") == ("55", 55.0)
            # and what cannot any more does not
            assert _typed(box, "550") == ("55", 55.0)
        # the 0 of -0.3 is not a positive number
        with _box(lo=-0.5, hi=-0.1, value=-0.2) as box:
            assert _typed(box, "-0.3") == ("-0.3", -0.3)
            assert _tip() == ""
            assert _typed(box, "-0.6") == ("-0.", -0.3)
            assert _tip() == "The value goes from -0.5 to -0.1."
        with _box(lo=-0.5, hi=-0.01, value=-0.2) as box:
            assert _typed(box, "-0.02") == ("-0.02", -0.02)

    def test_nor_a_decimal_it_does_not_show(self):
        with _box() as box:
            assert _typed(box, "1.239") == ("1.23", 1.23)
            assert _tip() == "Decimal places: 2 at most."
            _enter(box)
            assert (box.text(), box.value()) == ("1.23", 1.23)
            # zeros do not change the number: they go in, the 4 does not
            assert _typed(box, "0.0004") == ("0.000", 0.0)
        with _language("es"), _box() as box:
            _typed(box, "1.239")
            assert _tip() == "Decimales: 2 como máximo."

    def test_also_with_a_large_number(self):
        # a tolerance relative to the number let these in
        with _box(hi=1e12, decimals=3) as box:
            assert _typed(box, "123456789.0001") == ("123456789.000",
                                                     123456789.0)
        with _box(hi=1e15, decimals=0) as box:
            assert _typed(box, "1234567890123.5") == ("1234567890123.",
                                                      1234567890123.0)

    def test_every_number_of_its_decimals_goes_in(self):
        with _box(hi=1e9, decimals=4) as box:
            for text in ("0.1", "0.3333", "1234567.8901", "99999.9999",
                         "1.0000"):
                assert _typed(box, text) == (text, float(text))
            assert _typed(box, "1.239") == ("1.239", 1.239)
            assert _typed(box, "1.23999") == ("1.2399", 1.2399)

    def test_a_number_no_float_holds_does_not_go_in(self):
        with _box(decimals=0) as box:
            assert _typed(box, "1e999") == ("1e", 1.0)

    def test_with_a_prefix_a_suffix_and_a_special_text(self):
        with _box() as box:
            box.setPrefix("~ ")
            box.setSuffix(" kPa")
            box.setSpecialValueText("none")
            assert _typed(box, "150") == ("15", 15.0)
            box.setValue(0.0)
            assert box.text() == "none"
            assert _typed(box, "1.239") == ("1.23", 1.23)
            _enter(box)
            assert box.text() == "~ 1.23 kPa"


# ======================================================================
# Enter, and leaving the box (RF-8, RF-9)
# ======================================================================
@contextlib.contextmanager
def _dialog(box):
    """``box`` in a dialog whose default button accepts it."""
    from PySide6.QtWidgets import QDialog, QDialogButtonBox, QVBoxLayout
    dlg = QDialog()
    lay = QVBoxLayout(dlg)
    lay.addWidget(box)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
    buttons.accepted.connect(dlg.accept)
    lay.addWidget(buttons)
    done = []
    dlg.accepted.connect(lambda: done.append(box.value()))
    with _shown(dlg):
        yield done


class TestEnter:
    def _new(self, scientific=False, lo=10.0, hi=100.0, value=20.0):
        from ogr_ui.widgets import NumberBox
        _app()
        box = NumberBox(scientific=scientific)
        box.setRange(lo, hi)
        box.setValue(value)
        return box

    def test_out_of_the_range_it_puts_it_right_and_stays(self):
        box = self._new()
        with _dialog(box) as done:
            finished = []
            box.editingFinished.connect(lambda: finished.append(box.value()))
            assert _typed(box, "5") == ("5", 20.0)
            _enter(box)
            assert not done
            assert box.text() == "20.00"
            assert box.lineEdit().selectedText() == "20.00"
            assert _tip() == "The value goes from 10 to 100."
            # as Qt's box: who stores the number on this signal is told
            assert finished == [20.0]
            _enter(box)
            assert done == [20.0]

    def test_not_finished_the_same_and_no_range_is_said(self):
        for text, left in (("-", 20.0), ("30e", 30.0), (".", 20.0)):
            box = self._new(lo=-100.0)
            with _dialog(box) as done:
                _typed(box, text)
                _enter(box)
                assert not done, text
                assert box.value() == left, text
                assert _tip() == "", text
                _enter(box)
                assert done == [left], text

    def test_scientific_takes_the_nearest_end(self):
        box = self._new(scientific=True, lo=0.0)
        with _dialog(box) as done:
            _typed(box, "150")
            _enter(box)
            assert not done
            assert (box.text(), box.value()) == ("1.00e+02", 100.0)
            assert _tip() == "The value goes from 0 to 100."
            _enter(box)
            assert done == [100.0]

    def test_leaving_the_box_says_the_range_too(self):
        # with a real change of focus: Qt closes a tip when another widget
        # takes it, and the range was gone before it could be read
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QLineEdit
        for how in ("tab", "click"):
            box, other = self._new(), QLineEdit()
            with _dialog(box):
                dlg = box.window()
                dlg.layout().addWidget(other)
                dlg.activateWindow()
                box.setFocus()
                _app().processEvents()
                _typed(box, "5")
                if how == "tab":
                    QTest.keyClick(box, Qt.Key.Key_Tab)
                else:
                    QTest.mouseClick(other, Qt.MouseButton.LeftButton)
                assert not box.hasFocus(), how
                assert box.text() == "20.00", how
                QTest.qWait(60)
                assert _tip() == "The value goes from 10 to 100.", how


# ======================================================================
# Scientific notation (RF-5 to RF-7)
# ======================================================================
class TestScientific:
    def _sci(self, lo=0.0, hi=1e6, value=5.0, decimals=3):
        return _box(lo, hi, value, decimals, scientific=True)

    def test_no_more_figures_than_it_shows(self):
        with self._sci() as box:
            assert _typed(box, "1.23456e3") == ("1.234e3", 1234.0)
            assert _tip() == "Figures: 4 at most."
            _enter(box)
            assert (box.text(), box.value()) == ("1.234e+03", 1234.0)
            assert _typed(box, "12345") == ("1234", 1234.0)
            assert _typed(box, "0.00012345") == ("0.0001234", 0.0001234)
            assert _typed(box, "120000") == ("120000", 120000.0)
        with _language("es"), self._sci() as box:
            _typed(box, "12345")
            assert _tip() == "Cifras: 4 como máximo."

    def test_an_exponent_can_bring_it_into_the_range(self):
        with self._sci(hi=1.0, value=0.5) as box:
            assert _typed(box, "4.54e-5") == ("4.54e-5", 4.54e-5)
            _enter(box)
            assert (box.text(), box.value()) == ("4.540e-05", 4.54e-5)
            # held to the last bit also when the program puts it back
            box.setValue(box.value())
            assert box.value() == 4.54e-5

    def test_not_once_the_exponent_takes_it_further(self):
        with self._sci(hi=100.0) as box:
            assert _typed(box, "1e3") == ("1e", 1.0)
            assert _tip() == "The value goes from 0 to 100."
            assert _typed(box, "1e+3") == ("1e+", 1.0)
            assert _typed(box, "1e2") == ("1e2", 100.0)

    def test_what_the_program_sets_is_what_is_shown(self):
        with self._sci() as box:
            for value, text in ((1234.5678, "1.235e+03"),
                                (0.00012345, "1.234e-04"),
                                (12345.678, "1.235e+04"), (0.0, "0.000e+00")):
                box.setValue(value)
                assert box.text() == text, value
                assert box.value() == float(text), value
            assert box.decimals() == 3
            box.setValue(1234.0)
            box.setDecimals(1)
            assert (box.text(), box.value(), box.decimals()) == (
                "1.2e+03", 1200.0, 1)

    def test_an_end_of_the_range_is_kept_exactly(self):
        with self._sci(lo=0.00012345, hi=1234.5678) as box:
            assert (box.minimum(), box.maximum()) == (0.00012345, 1234.5678)
            _typed(box, "9999")
            _enter(box)
            assert box.value() == 1234.5678
            assert box.text() == "1.235e+03"

    def test_the_arrows(self):
        with self._sci(value=1234.0) as box:
            box.setSingleStep(0.5)
            box.stepUp()                     # 1234.5: not a number it shows
            assert box.value() == float(box.text())
            box.setSingleStep(10.0)
            box.setValue(1230.0)
            box.stepUp()
            assert (box.text(), box.value()) == ("1.240e+03", 1240.0)


# ======================================================================
# The exact box (RF-13)
# ======================================================================
class TestThePreciseBox:
    def test_it_shows_and_holds_the_number_it_is_given(self):
        for machine in _MACHINES:
            with _machine(machine), _precise() as box:
                for value, text in ((4.54e-5, "4.54e-05"), (1 / 3, repr(1 / 3)),
                                    (1.0, "1"), (0.25, "0.25")):
                    box.setValue(value)
                    assert (box.value(), box.text()) == (value, text), machine

    def test_an_exponent_is_typed(self):
        with _machine("es_ES"), _precise() as box:
            assert _typed(box, "4.54e-5") == ("4.54e-5", 4.54e-5)
            _enter(box)
            assert (box.text(), box.value()) == ("4.54e-05", 4.54e-5)
            assert _tip() == ""

    def test_the_comma_is_said(self):
        with _machine("de_DE"), _precise() as box:
            _typed(box, "0,5")
            assert _tip() == _COMMA["en"]

    def test_it_takes_the_nearest_end(self):
        with _precise(hi=90.0) as box:
            box.setSuffix("°")
            assert _typed(box, "150")[0] == "150"
            _enter(box)
            assert (box.text(), box.value()) == ("90°", 90.0)
            assert _tip() == "The value goes from 0 to 90."

    def test_the_text_of_a_number_reads_back_the_same(self):
        from ogr_ui.numbers import exact_text, read_number
        for value in (4.54e-5, 1 / 3, 1e22, -0.1, 123456789.0001, 7.0):
            assert read_number(exact_text(value)) == value
        assert exact_text(100.0) == "100"


# ======================================================================
# The cells of a table (RF-11)
# ======================================================================
@contextlib.contextmanager
def _table():
    """A table of two columns, the first one of numbers."""
    from PySide6.QtWidgets import QTableWidget, QTableWidgetItem
    from ogr_ui.widgets import number_columns
    _app()
    table = QTableWidget(1, 2)
    table.setItem(0, 0, QTableWidgetItem("80"))
    table.setItem(0, 1, QTableWidgetItem("name"))
    number_columns(table, 0)
    with _shown(table):
        yield table


def _editor(table, column):
    from PySide6.QtWidgets import QLineEdit
    table.setCurrentCell(0, column)
    table.editItem(table.item(0, column))
    edits = table.viewport().findChildren(QLineEdit)
    assert edits, "no editor"
    edits[-1].selectAll()
    return edits[-1]


class TestTheCells:
    def test_a_cell_refuses_the_comma_and_says_it(self):
        from PySide6.QtTest import QTest
        for machine in _MACHINES:
            with _machine(machine), _table() as table:
                edit = _editor(table, 0)
                QTest.keyClicks(edit, "2,5")
                assert edit.text() == "25", machine
                assert _tip() == _COMMA["en"], machine

    def test_a_number_goes_into_the_cell(self):
        from PySide6.QtTest import QTest
        with _table() as table:
            edit = _editor(table, 0)
            QTest.keyClicks(edit, "-2.5e1x")
            assert edit.text() == "-2.5e1"
            _enter(edit)
            assert table.item(0, 0).text() == "-2.5e1"

    def test_a_cell_can_be_emptied(self):
        with _table() as table:
            edit = _editor(table, 0)
            edit.clear()
            assert edit.hasAcceptableInput()
            _enter(edit)
            assert table.item(0, 0).text() == ""

    def test_a_number_not_finished_does_not_replace_the_one_there(self):
        from PySide6.QtTest import QTest
        with _table() as table:
            edit = _editor(table, 0)
            QTest.keyClicks(edit, "1e")
            assert not edit.hasAcceptableInput()
            _enter(edit)
            assert table.item(0, 0).text() == "80"

    def test_the_other_columns_take_any_text(self):
        from PySide6.QtTest import QTest
        with _table() as table:
            edit = _editor(table, 1)
            QTest.keyClicks(edit, "a, b")
            _enter(edit)
            assert table.item(0, 1).text() == "a, b"


# ======================================================================
# A lone number (RF-10) and the census (RF-16)
# ======================================================================
@contextlib.contextmanager
def _prompt(value=1.0, lo=0.0, hi=9.0, decimals=3, **kw):
    from ogr_ui.dialogs.number_prompt import NumberPrompt
    _app()
    dlg = NumberPrompt(None, "Radius", "Radius (m):", value, lo, hi,
                       decimals, **kw)
    with _shown(dlg):
        yield dlg


def _ok(dlg):
    from PySide6.QtWidgets import QDialogButtonBox
    return dlg.findChild(QDialogButtonBox).button(
        QDialogButtonBox.StandardButton.Ok)


class TestAskingForANumber:
    def test_it_is_a_number_box_on_any_machine(self):
        from PySide6.QtCore import QLocale
        from PySide6.QtWidgets import QLabel
        for machine in _MACHINES:
            with _machine(machine), _prompt(step=0.5) as dlg:
                assert dlg.windowTitle() == "Radius"
                assert [w.text() for w in dlg.findChildren(QLabel)] == [
                    "Radius (m):"]
                assert (dlg.box.decimals(), dlg.box.minimum(),
                        dlg.box.maximum(), dlg.box.singleStep()) == (
                            3, 0.0, 9.0, 0.5)
                assert _typed(dlg.box, "1,2")[0] == "1", machine
                assert _typed(dlg.box, "1.2") == ("1.2", 1.2), machine
                _enter(dlg.box)
                assert dlg.result() == dlg.DialogCode.Accepted
                assert dlg.number() == 1.2, machine
                assert QLocale().name() == machine

    def test_untouched_it_gives_back_the_same_number(self):
        with _prompt(1 / 3) as dlg:
            assert dlg.box.text() == "0.333"
            assert dlg.number() == 1 / 3

    def test_a_start_out_of_the_range_starts_at_its_end(self):
        with _prompt(12.0) as dlg:
            assert (dlg.number(), dlg.box.maximum()) == (9.0, 9.0)

    def test_ok_is_off_while_the_number_is_not_one(self):
        with _prompt(value=3.0, lo=2.0) as dlg:
            assert _ok(dlg).isEnabled()
            _typed(dlg.box, "1")
            assert not _ok(dlg).isEnabled()
            assert _ok(dlg).toolTip() == "The value goes from 2 to 9."
            _enter(dlg.box)
            assert dlg.isVisible() and dlg.box.text() == "3.000"
            assert _ok(dlg).isEnabled() and _ok(dlg).toolTip() == ""

    def test_what_it_returns(self):
        """``ask_number`` with the loop of ``exec`` taken out."""
        from ogr_ui.dialogs import number_prompt as M
        _app()
        before = M.NumberPrompt.__dict__.get("exec")

        def answer(accepted):
            def run(dlg):
                dlg.box.setValue(2.5)
                return dlg.DialogCode.Accepted if accepted \
                    else dlg.DialogCode.Rejected
            return run
        try:
            M.NumberPrompt.exec = answer(True)
            assert M.ask_number(None, "t", "l", 1.0, 0.0, 9.0, 3) \
                == (2.5, True)
            M.NumberPrompt.exec = answer(False)
            assert M.ask_number(None, "t", "l", 1.0, 0.0, 9.0, 3) \
                == (1.0, False)
        finally:
            if before is None:
                del M.NumberPrompt.exec
            else:
                M.NumberPrompt.exec = before
            _app().processEvents()

    def test_the_census_reads_its_texts(self):
        from ogr_ui.testing.texts import loose
        for call in ("ask_number", "number_prompt.ask_number"):
            assert loose(f'{call}(self, "Radius", "Value:", 1.0)\n') == [
                (1, "Radius"), (1, "Value:")], call
            assert loose(f'{call}(self, tr("Radius"), tr("Value:"))\n') == []
