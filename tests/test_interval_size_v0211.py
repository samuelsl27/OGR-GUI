# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.11 (spec 019) — an interval given by its size.

* The bands are (max - min) / size rounded up, counted here by hand; a
  division that is whole but for the floating-point error adds none.
* Every band measures the size: the maximum goes up to the end of the last.
* Fitting the range works the number out again; a size that is no size
  leaves the bands by number; a tiny one gives bands of a whole multiple.
* The drawing, the levels, the labels and the painted legend agree.
* What 0.2.10 saved is drawn as 0.2.10 drew it
  (``data/contours_v0210.json``, written by that version's code).
"""
from __future__ import annotations

import json
import math
from dataclasses import replace
from pathlib import Path

from ogr_ui.contours import (CUSTOM_PALETTE, MAX_BANDS, ContourMode,
                             ContourSettings, bands_of_size)

_OLD = Path(__file__).resolve().parent / "data" / "contours_v0210.json"


def _sized(vmin, vmax, size, **more):
    return ContourSettings(vmin=vmin, vmax=vmax, interval_size=size,
                           palette="Batlow", **more)


class TestTheCount:
    def test_exact_divisions_add_no_band(self):
        """0.3 / 0.1 is 2.9999999999999996 and 0.7 / 0.1 is
        6.999999999999999, but (0.7 - 0.1) / 0.2 is 2.9999999999999996 and
        (1.1 - 0.2) / 0.3 is 3.0000000000000004: rounded up, one too many."""
        assert math.ceil((1.1 - 0.2) / 0.3) == 4        # the trap
        for vmin, vmax, size, n in (
                (0, 0.3, 0.1, 3), (0, 0.7, 0.1, 7), (0.1, 0.7, 0.2, 3),
                (0.2, 1.1, 0.3, 3), (0, 6, 0.25, 24), (-3.3, 3.3, 0.6, 11),
                (1e6, 1e6 + 0.3, 0.1, 3), (0, 100, 50, 2)):
            s = _sized(vmin, vmax, size)
            assert (s.intervals, s.vmax) == (n, vmax), (vmin, vmax, size)
            assert len(s.band_colours()) == n and len(s.levels()) == n + 1

    def test_the_rest_round_up_and_the_maximum_follows(self):
        for vmin, vmax, size, n, top in (
                (0, 437, 50, 9, 450), (0, 10, 4, 3, 12), (-5, 5, 3, 4, 7),
                (0, 10, 20, 1, 20), (0, 1.0001, 0.5, 3, 1.5)):
            s = _sized(vmin, vmax, size)
            assert s.intervals == n
            assert abs(s.vmax - top) < 1e-12
            widths = [b - a for a, b in zip(s.levels(), s.levels()[1:])]
            assert all(abs(w - size) < 1e-9 for w in widths), widths

    def test_applying_it_again_changes_nothing(self):
        for size in (0.07, 1 / 3, 0.1, 3, 0.001):
            s = _sized(0.4, 9.7, size)
            before = s.to_dict()
            s.apply_interval_size()
            assert s.to_dict() == before
            assert ContourSettings.from_dict(before) == s

    def test_an_empty_or_inverted_range_is_one_band(self):
        assert bands_of_size(3, 3, 2) == (1, 5)
        assert bands_of_size(5, 1, 2) == (1, 7)

    def test_a_size_too_small(self):
        """1000 / 0.5 would be 2000 bands: of 4 (eight sizes) they are 250."""
        s = _sized(0, 1000, 0.5)
        assert (s.intervals, s.vmax, s.interval_size) == (250, 1000, 0.5)
        assert bands_of_size(0, 256, 1) == (MAX_BANDS, 256)
        n, top = bands_of_size(0, 257, 1)
        assert (n, top) == (129, 258)
        for size in (1e-9, 1e-300, 5e-324):
            s = _sized(0, 1e9, size)
            assert 1 <= s.intervals <= MAX_BANDS and s.vmax >= 1e9
            assert len(s.levels()) == s.intervals + 1

    def test_what_is_not_a_size_is_by_number(self):
        for size in (0, -1, float("nan"), float("inf"), None, "2", True, [],
                     10 ** 400):
            s = ContourSettings.from_dict({"vmin": 0, "vmax": 10,
                                           "intervals": 7,
                                           "interval_size": size})
            assert (s.intervals, s.vmax, s.interval_size) == (7, 10, 0.0)


class TestTheRange:
    def test_fitting_works_the_number_out_again(self):
        s = ContourSettings.automatic("stress")
        s.interval_size = 50.0
        s.fit_to([12.0, 437.0], percentile=1)
        assert (s.vmin, s.vmax, s.intervals) == (12.0, 462.0, 9)
        s.fit_to([0.0, 100.0], percentile=1)
        # from the data, not from the maximum it went up to before
        assert (s.vmin, s.vmax, s.intervals) == (0.0, 100.0, 2)

    def test_a_copy_with_other_bounds(self):
        s = _sized(0, 10, 2)
        assert replace(s, vmax=20.0).intervals == 10
        s.vmax = 20.0
        s.apply_interval_size()
        assert s.intervals == 10

    def test_a_smooth_copy_keeps_its_intervals(self):
        """A program draws the gradient with a copy of many intervals."""
        s = _sized(0, 10, 4, mode=ContourMode.SMOOTH)
        assert len(replace(s, intervals=128).levels()) == 129
        # read or fitted, the marks of its legend measure the size
        assert ContourSettings.from_dict(s.to_dict()).levels() == [0, 4, 8, 12]


class TestWhatIsDrawn:
    def test_the_size_changes_colours_levels_and_labels(self):
        a, b = _sized(0, 12, 0), _sized(0, 12, 3)
        a.intervals = 6
        assert a.levels() != b.levels()
        assert a.band_colours() != b.band_colours()
        assert b.levels() == [0, 3, 6, 9, 12]
        assert [b.band_label(i) for i in range(5)] == [
            "0.000", "3.000", "6.000", "9.000", "12.000+"]
        assert b.colour_for(2.99) == b.colour_for(0.01) != b.colour_for(3.01)

    def test_the_legend_paints_those_bands(self):
        from test_colour_table_v0211 import legend_colours
        s = _sized(0, 437, 50)
        assert s.intervals == 9
        assert legend_colours(s) == s.band_colours()
        # each height of the bar has the colour the drawing gives its value
        assert [s.colour_for(50 * k + 25) for k in range(9)] == \
            legend_colours(s)


class TestWhatWasSaved:
    def test_it_is_drawn_as_before(self):
        cases = json.loads(_OLD.read_text(encoding="utf-8"))
        assert len(cases) == 9
        for case in cases:
            saved = case["saved"]
            assert "interval_size" not in saved
            s = ContourSettings.from_dict(saved)
            now = s.to_dict()
            assert {k: now[k] for k in saved} == saved
            assert [s.colour_for(v) for v in case["probes"]] == case["colours"]
            assert s.levels() == case["levels"]
            assert s.band_colours() == case["bands"]
            assert [s.band_label(i) for i in range(s.intervals + 1)] == \
                case["labels"]
            s.fit_to([0.3, 1, 2, 5, 9.7, 40])
            assert [s.vmin, s.vmax, s.intervals, s.band_colours()] == \
                case["fitted"]

    def test_the_new_fields_and_their_defaults(self):
        for s in (ContourSettings(), ContourSettings.from_dict({}),
                  ContourSettings.automatic("x")):
            d = s.to_dict()
            assert (d["interval_size"], d["table_name"], d["table_mode"],
                    d["table_colours"]) == (0.0, "", "interpolated", [])

    def test_everything_survives_json(self):
        s = _sized(0, 437, 50, table_name="Mía", table_mode="bands",
                   table_colours=["#AABBCC", "#000000"])
        s.palette = CUSTOM_PALETTE
        back = ContourSettings.from_dict(json.loads(json.dumps(s.to_dict())))
        assert back == s
        assert back.band_colours() == s.band_colours()
