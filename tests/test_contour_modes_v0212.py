# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
OGR GUI 0.2.12 — the Contour Options dialog offers the modes the program
draws, and says why the others are not (spec 020, RF-3 to RF-7).

Measured with 0.2.11 in the 3-D view of OGR-CoreBlock: *Off*, *Lines* and
*Filled (with lines)* gave the colours of *Filled*, and OGR SupraBlock and
OGR InfraBlock offered the five. OGR Slip2D had the same in its map of slip
centres (D572). A control that does nothing breaks rule 7.

The invariants: a field that says nothing has the five modes; a mode it says
it does not draw is disabled with its whole reason, cannot be chosen with the
mouse or the keyboard, and never comes back from the dialog; a wrong
declaration is refused where it is made, naming the field.

Author: Samuel Sáez López
"""
from __future__ import annotations

import contextlib
from html import unescape

from ogr_ui.contours import ContourField, ContourMode, ContourSettings

_OFF, _LINES = ContourMode.OFF, ContourMode.LINES
_BOTH = ContourMode.FILLED_LINES
_WHY = {_OFF: "The faces are always painted.",
        _LINES: "Each face has one value <&> no lines cross it.",
        _BOTH: "Each face has one value, so no lines cross it."}


def _flat(key="flat", **kw):
    return ContourField(key, "Flat", modes_not_drawn=_WHY, **kw)


@contextlib.contextmanager
def _dialog(*fields, mode=ContourMode.FILLED, field=None):
    import shiboken6
    from PySide6.QtWidgets import QApplication
    from ogr_ui.dialogs.contour_options_dialog import ContourOptionsDialog
    app = QApplication.instance() or QApplication([])
    s = ContourSettings(mode=mode, field=field or fields[0].key)
    dlg = ContourOptionsDialog(s, fields, values=[1.0, 2.0])
    try:
        yield dlg
    finally:
        shiboken6.delete(dlg)
        app.processEvents()


def _offered(dlg):
    box = dlg.cbo_mode
    return {box.itemData(i): box.model().item(i).isEnabled()
            for i in range(box.count())}


def _reason(dlg, mode):
    from PySide6.QtCore import Qt
    return dlg.cbo_mode.itemData(dlg.cbo_mode.findData(mode),
                                 Qt.ItemDataRole.ToolTipRole)


def _accepted(dlg):
    dlg._accept()
    return dlg.settings.mode


class TestWhatAFieldDeclares:
    def test_by_default_it_draws_them_all(self):
        f = ContourField("k", "K")
        assert f.modes_not_drawn == {}
        assert hash(f) == hash(ContourField("k", "K"))

    def test_what_it_declares_is_its_own_copy(self):
        given = dict(_WHY)
        f = ContourField("k", "K", modes_not_drawn=given)
        given.clear()
        assert f.modes_not_drawn == _WHY

    def test_a_wrong_declaration_is_refused_naming_the_field(self):
        lines = ContourSettings(mode=_LINES)
        for kw in ({"modes_not_drawn": {"lines": "why"}},
                   {"modes_not_drawn": {_LINES: ""}},
                   {"modes_not_drawn": {_LINES: "  "}},
                   {"modes_not_drawn": {_LINES: None}},
                   {"modes_not_drawn": {ContourMode.FILLED: "why"}},
                   {"modes_not_drawn": {_LINES: "why"}, "start": lines}):
            try:
                ContourField("sigma_1", "Stress", **kw)
            except ValueError as exc:
                assert "sigma_1" in str(exc), exc
            else:
                raise AssertionError(f"{kw!r} was accepted")


class TestTheDialog:
    def test_a_field_that_says_nothing_has_the_five(self):
        with _dialog(ContourField("k", "K")) as dlg:
            assert _offered(dlg) == {m: True for m in ContourMode}
            assert not any(_reason(dlg, m) for m in ContourMode)
        for mode in ContourMode:
            with _dialog(ContourField("k", "K"), mode=mode) as dlg:
                assert _accepted(dlg) == mode

    def test_what_is_not_drawn_is_disabled_with_its_whole_reason(self):
        with _dialog(_flat()) as dlg:
            assert _offered(dlg) == {m: m not in _WHY for m in ContourMode}
            for mode, why in _WHY.items():
                shown = _reason(dlg, mode)
                assert shown.startswith("<qt>") and shown.endswith("</qt>")
                assert unescape(shown[4:-5]) == why
            assert not _reason(dlg, ContourMode.SMOOTH)

    def test_the_keyboard_does_not_reach_it(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _dialog(_flat()) as dlg:
            box, seen = dlg.cbo_mode, set()
            for key in [Qt.Key.Key_Up] * 6 + [Qt.Key.Key_Down] * 6 \
                    + [Qt.Key.Key_Home, Qt.Key.Key_End]:
                QTest.keyClick(box, key)
                seen.add(box.currentData())
            assert seen == {ContourMode.FILLED, ContourMode.SMOOTH}

    def test_a_stored_mode_that_is_not_drawn_goes_to_the_start(self):
        smooth = ContourSettings(mode=ContourMode.SMOOTH)
        for mode in _WHY:
            with _dialog(_flat(), mode=mode) as dlg:
                assert _accepted(dlg) == ContourMode.FILLED
            with _dialog(_flat(start=smooth), mode=mode) as dlg:
                assert _accepted(dlg) == ContourMode.SMOOTH

    def test_the_modes_follow_the_field(self):
        with _dialog(_flat(), ContourField("k", "K")) as dlg:
            dlg.cbo_field.setCurrentIndex(1)
            assert _offered(dlg) == {m: True for m in ContourMode}
            assert not any(_reason(dlg, m) for m in ContourMode)
            dlg.cbo_mode.setCurrentIndex(dlg.cbo_mode.findData(_LINES))
            dlg.cbo_field.setCurrentIndex(0)
            assert _offered(dlg) == {m: m not in _WHY for m in ContourMode}
            assert _accepted(dlg) == ContourMode.FILLED

    def test_the_reason_is_translated_by_the_program(self):
        from ogr_ui.i18n import tr
        why = tr("Filled")          # a text with a translation, as it comes
        with _dialog(ContourField("k", "K",
                                  modes_not_drawn={_LINES: "Filled"})) as dlg:
            assert _reason(dlg, _LINES) == f"<qt>{why}</qt>"
