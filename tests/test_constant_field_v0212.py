# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
OGR GUI 0.2.12 — a field of one value is drawn in one colour, with the
round-off of a calculation in it (spec 020, RF-1 and RF-2).

OGR Slip2D's D570. ``fit_to`` widened the range only when the maximum did not
pass the minimum: four values of 25 that differ in 3e-12 came out in four
colours, a variation that is not there.

The invariants: values that differ in 1e-9 of their size or less have one
colour, whatever the sign, the size, the mode, the direction or the
percentile; values that differ in more keep the range of 0.2.11, their own
ends, written by hand.

Author: Samuel Sáez López
"""
from __future__ import annotations

from dataclasses import replace

from ogr_ui.contours import ContourMode, ContourSettings

_START = ContourSettings.automatic("total_head")


def _noisy(value):
    e = abs(value) * 1e-13
    return [value - e, value, value + e / 2, value + 2 * e]


def _colours(values, start=_START, percentile=1.0):
    s = replace(start)
    s.fit_to(values, percentile)
    return {s.colour_for(v) for v in values}


class TestAConstantField:
    def test_its_noise_has_one_colour(self):
        for value in (25.0, -25.0, 1000.0, 4171234.5, 3e-7):
            values = _noisy(value)
            assert len(set(values)) > 1, "the premise: there is noise"
            assert len(_colours(values)) == 1, value

    def test_in_every_mode_and_direction(self):
        for mode in ContourMode:
            for reverse in (False, True):
                start = replace(_START, mode=mode, reverse=reverse)
                assert len(_colours(_noisy(25.0), start)) == 1, (mode, reverse)

    def test_with_a_percentile_and_with_an_interval_size(self):
        assert len(_colours(_noisy(25.0) * 30, percentile=0.98)) == 1
        sized = replace(_START, interval_size=0.5)
        assert len(_colours(_noisy(25.0), sized)) == 1

    def test_it_is_the_range_of_the_same_value_without_noise(self):
        clean, noisy = replace(_START), replace(_START)
        clean.fit_to([25.0, 25.0], 1.0)
        noisy.fit_to(_noisy(25.0), 1.0)
        assert (clean.vmin, clean.vmax) == (25.0, 27.5)
        assert abs(noisy.vmin - 25.0) < 1e-9 and abs(noisy.vmax - 27.5) < 1e-9


class TestAFieldThatVaries:
    def test_it_keeps_its_own_ends(self):
        for lo, hi in ((25.0, 25.0001), (1000.0, 1000.00001),
                       (-3e-9, 2e-9), (1e-9, 2e-9), (0.0, 1e-9)):
            s = replace(_START)
            s.fit_to([lo, hi], 1.0)
            assert (s.vmin, s.vmax) == (lo, hi)
            assert s.colour_for(lo) != s.colour_for(hi)
