# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
OGR GUI 0.2.13 — a one-click range that means nothing for a field is
disabled and says why (spec 024, RF-1 to RF-4).

OGR Slip2D's *0 to 6* is the range of a factor of safety. In a run that
reports a critical seismic coefficient the same field paints another
quantity, and the range is shown disabled with its reason (the owner's
decision there); a groundwater field has it back.

The invariants: a range that says nothing is for every field; the reason is
shown whole and translated by the program; the range cannot be used with the
mouse or the keyboard while it is disabled, and gets its own help back when
it is not.

Author: Samuel Sáez López
"""
from __future__ import annotations

import contextlib
from html import unescape

from ogr_ui.contours import ContourField, ContourSettings, RangePreset

_WHY = "This run reports Ky <&> not a factor."
_FIELDS = (ContourField("factor", "Factor"), ContourField("head", "Head"))
_SIX = RangePreset("0 to 6", 0.0, 6.0, 24, "The range of a factor.",
                   not_for={"factor": _WHY})


@contextlib.contextmanager
def _dialog(*presets, field="factor"):
    import shiboken6
    from PySide6.QtWidgets import QApplication
    from ogr_ui.dialogs.contour_options_dialog import ContourOptionsDialog
    app = QApplication.instance() or QApplication([])
    s = ContourSettings(field=field, vmin=1.0, vmax=2.0, intervals=5)
    dlg = ContourOptionsDialog(s, _FIELDS, presets=presets)
    try:
        yield dlg
    finally:
        shiboken6.delete(dlg)
        app.processEvents()


def _state(dlg, i=0):
    """Whether the range can be used, and the help it gives."""
    btn = dlg.preset_buttons[i]
    tip = btn.toolTip()
    if tip.startswith("<qt>"):
        tip = unescape(tip[4:-5])
    return btn.isEnabled(), tip


def _range(dlg):
    dlg._accept()
    return dlg.settings.vmin, dlg.settings.vmax, dlg.settings.intervals


class TestWhatARangeDeclares:
    def test_by_default_it_is_for_every_field(self):
        p = RangePreset("p", 0, 1, 2)
        assert p.not_for == {}
        assert hash(p) == hash(RangePreset("p", 0, 1, 2))

    def test_what_it_declares_is_its_own_copy(self):
        given = {"factor": _WHY}
        p = RangePreset("p", 0, 1, 2, not_for=given)
        given.clear()
        assert p.not_for == {"factor": _WHY}

    def test_an_empty_reason_is_refused_naming_the_range(self):
        for reason in ("", "  ", None, 3):
            try:
                RangePreset("0 to 6", 0, 6, 24, not_for={"factor": reason})
            except ValueError as exc:
                assert "0 to 6" in str(exc) and "factor" in str(exc), exc
            else:
                raise AssertionError(f"{reason!r} was accepted")


class TestTheDialog:
    def test_disabled_with_its_whole_reason(self):
        with _dialog(_SIX) as dlg:
            assert _state(dlg) == (False, _WHY)

    def test_it_follows_the_field_there_and_back(self):
        with _dialog(_SIX) as dlg:
            dlg.cbo_field.setCurrentIndex(1)
            assert _state(dlg) == (True, "The range of a factor.")
            dlg.cbo_field.setCurrentIndex(0)
            assert _state(dlg) == (False, _WHY)

    def test_the_others_stay(self):
        with _dialog(_SIX, RangePreset("0 to 1", 0, 1, 10)) as dlg:
            assert _state(dlg, 1) == (True, "")

    def test_neither_the_mouse_nor_the_keyboard_use_it(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest

        def use(dlg):
            btn = dlg.preset_buttons[0]
            QTest.mouseClick(btn, Qt.MouseButton.LeftButton)
            QTest.keyClick(btn, Qt.Key.Key_Space)
            return _range(dlg)
        with _dialog(_SIX) as dlg:
            assert use(dlg) == (1.0, 2.0, 5)
        with _dialog(_SIX, field="head") as dlg:
            assert use(dlg) == (0.0, 6.0, 24)

    def test_a_reason_for_a_field_it_does_not_have_does_nothing(self):
        with _dialog(RangePreset("p", 0, 1, 2, not_for={"x": _WHY})) as dlg:
            assert _state(dlg) == (True, "")

    def test_the_reason_is_translated_by_the_program(self):
        from ogr_ui.i18n import current_language, set_language
        before = current_language()
        try:
            set_language("es")
            with _dialog(RangePreset("p", 0, 1, 2,
                                     not_for={"factor": "Filled"})) as dlg:
                assert _state(dlg) == (False, "Relleno")
        finally:
            set_language(before)
