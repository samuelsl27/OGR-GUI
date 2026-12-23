# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.8 — opening a dialog and accepting it changes no number
(spec 016, RF-12 and RF-14).

Adapted from OGR Slip2D's ``tests/test_settings_keep_values_v1593.py``. A
box rounds to its decimals and clips to its range, and a dialog writes every
box on OK. Measured in 0.2.7: the contour dialog gave back 0.1235 for
0.123456 and 40 intervals for 50; the snap dialog, 100 px for 150 and a
spacing of 0 for 0.00004; «Fit to results» of values around 1e-6 gave the
range 0-0.

The invariants: ``kept_value`` gives back what ``keep_value`` loaded, to the
last bit, until the box is edited; what is written over it counts, also when
it is the number shown; and every box of the two dialogs of this package
still moves what the dialog returns (rule 7).

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import contextlib


def _app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@contextlib.contextmanager
def _freed(widget):
    import shiboken6
    try:
        yield widget
    finally:
        if shiboken6.isValid(widget):
            shiboken6.delete(widget)
        _app().processEvents()


def _number_box(decimals=3, lo=0.0, hi=50.0):
    from ogr_ui.widgets import NumberBox
    _app()
    box = NumberBox()
    box.setDecimals(decimals)
    box.setRange(lo, hi)
    return box


def _write(box, text):
    from PySide6.QtTest import QTest
    box.selectAll()
    QTest.keyClicks(box, text)
    box.interpretText()


class TestKeepingAValue:
    def test_untouched_it_comes_back_to_the_last_bit(self):
        from ogr_ui.widgets import keep_value, kept_value
        with _freed(_number_box()) as box:
            for value in (9.80665, 1 / 3, 1.5e-7, 20.0):
                keep_value(box, value)
                assert kept_value(box) == value
            keep_value(box, 9.80665)
            assert box.text() == "9.807"

    def test_the_number_shown_typed_over_it_is_an_edit(self):
        from ogr_ui.widgets import keep_value, kept_value
        with _freed(_number_box()) as box:
            keep_value(box, 9.80665)
            _write(box, "9.807")
            assert kept_value(box) == 9.807
            keep_value(box, 9.80665)
            assert kept_value(box) == 9.80665

    def test_an_edit_is_what_it_gives(self):
        from ogr_ui.widgets import keep_value, kept_value
        with _freed(_number_box()) as box:
            keep_value(box, 9.80665)
            box.stepUp()
            assert kept_value(box) == 10.807
            keep_value(box, 9.80665)
            box.setValue(3.0)
            assert kept_value(box) == 3.0

    def test_a_value_out_of_the_range_is_shown_not_clipped(self):
        from PySide6.QtWidgets import QSpinBox
        from ogr_ui.widgets import keep_value, kept_value
        with _freed(_number_box()) as box:
            keep_value(box, 700.5)
            assert (box.value(), kept_value(box)) == (700.5, 700.5)
            keep_value(box, -3.0)
            assert (box.value(), box.minimum()) == (-3.0, -3.0)
        with _freed(QSpinBox()) as box:
            box.setRange(1, 500)
            keep_value(box, 700)
            assert (box.value(), kept_value(box)) == (700, 700)

    def test_a_box_that_shows_something_else(self):
        from ogr_ui.widgets import keep_value, kept_value
        with _freed(_number_box()) as box:
            keep_value(box, -9.80665, shown=9.80665)
            assert box.text() == "9.807"
            assert kept_value(box) == -9.80665

    def test_a_box_never_loaded_gives_its_value(self):
        from ogr_ui.widgets import kept_value
        with _freed(_number_box()) as box:
            box.setValue(2.5)
            assert kept_value(box) == 2.5


# ======================================================================
# The two dialogs of this package (RF-14)
# ======================================================================
def _contours(values=(), **settings):
    from ogr_ui.contours import ContourField, ContourSettings
    from ogr_ui.dialogs.contour_options_dialog import ContourOptionsDialog
    _app()
    s = ContourSettings(field="r", **settings)
    return s, ContourOptionsDialog(s, (ContourField("r", "R"),),
                                   list(values), (), None)


_SNAP = {"grid_h": 0.00004, "grid_v": 1 / 3, "vertex_tolerance_px": 12.34,
         "line_tolerance_px": 150.0, "grid_tolerance_px": 0.25,
         "extension_tolerance_px": 7.77, "ortho_snap_angle_deg": 3.14159}


def _snap():
    from ogr_ui.canvas.snap_engine import SnapSettings
    from ogr_ui.dialogs.snap_dialog import SnapDialog
    _app()
    s = SnapSettings()
    for name, value in _SNAP.items():
        assert hasattr(s, name), name
        setattr(s, name, value)
    return s, SnapDialog(s)


class TestTheContourDialog:
    def test_untouched_nothing_moves(self):
        s, dialog = _contours(vmin=0.123456, vmax=9.80665, intervals=50,
                              decimals=9, auto_range=False)
        with _freed(dialog) as d:
            d._accept()
            assert d.settings.to_dict() == s.to_dict()

    def test_fit_to_results_takes_the_exact_range(self):
        _s, dialog = _contours([1e-6, 3e-6], auto_range=False)
        with _freed(dialog) as d:
            d._range_fit()
            got = d._collect()
            assert got.vmin == 1e-6
            assert 2.9e-6 < got.vmax <= 3e-6

    def test_the_automatic_range_too(self):
        _s, dialog = _contours([1e-6, 3e-6], auto_range=True)
        with _freed(dialog) as d:
            assert d._collect().vmin == 1e-6

    def test_every_box_still_writes(self):
        _s, dialog = _contours(vmin=0.123456, vmax=9.80665, intervals=50,
                               decimals=9, auto_range=False)
        with _freed(dialog) as d:
            _write(d.sp_min, "0.1235")          # the number it showed
            _write(d.sp_max, "8.5")
            d.sp_int.setValue(12)
            d.sp_dec.setValue(2)
            got = d._collect()
            assert (got.vmin, got.vmax, got.intervals, got.decimals) == (
                0.1235, 8.5, 12, 2)


class TestTheSnapDialog:
    def test_untouched_nothing_moves(self):
        s, dialog = _snap()
        with _freed(dialog) as d:
            d._accept()
            assert {k: getattr(s, k) for k in _SNAP} == _SNAP

    def test_every_box_still_writes(self):
        boxes = {"grid_h": "sp_gh", "grid_v": "sp_gv",
                 "vertex_tolerance_px": "sp_vertex",
                 "line_tolerance_px": "sp_line",
                 "grid_tolerance_px": "sp_grid",
                 "extension_tolerance_px": "sp_ext",
                 "ortho_snap_angle_deg": "sp_angle"}
        s, dialog = _snap()
        with _freed(dialog) as d:
            _write(d.sp_vertex, "12.3")         # the number it showed
            d._accept()
            assert s.vertex_tolerance_px == 12.3
            assert s.grid_v == 1 / 3
        s, dialog = _snap()
        with _freed(dialog) as d:
            for name in boxes.values():
                getattr(d, name).setValue(4.5)
            d._accept()
            assert {k: getattr(s, k) for k in boxes} == dict.fromkeys(
                boxes, 4.5)
