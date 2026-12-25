# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.11 (spec 019) — the palettes of other authors are the tables
they publish, and carry their licence.

``tests/data/palettes`` holds the published numbers as they were taken on
2026-12-25 (the sources are in ``LICENSE-PALETTES.txt``): fractions of one,
except Cividis, which its authors also publish in hexadecimal. The colours
of the package are those numbers at eight bits a channel (rule 1: the
reference is the authors' file, not what the code prints).
"""
from __future__ import annotations

from pathlib import Path

from ogr_ui.contours import (DEFAULT_PALETTE, DISCRETE_PALETTES, FIELD_PALETTE,
                             PALETTES, ContourMode, ContourSettings,
                             sample_palette)

_ROOT = Path(__file__).resolve().parent.parent
_DATA = Path(__file__).resolve().parent / "data" / "palettes"
NEW = ("Turbo", "Magma", "Plasma", "Cividis", "Batlow")


def _published(name: str) -> list:
    lines = (_DATA / f"{name.lower()}.txt").read_text(
        encoding="utf-8").split("\n")
    lines = [line for line in lines if line]
    if lines[0].startswith("#"):
        return lines
    return ["#" + "".join(f"{int(float(v) * 255 + 0.5):02x}"
                          for v in line.split()) for line in lines]


def _lightness(colour: str) -> float:
    """CIE 1976 L* of an sRGB colour."""
    def linear(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    y = 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)
    return 116 * (y ** (1 / 3) if y > (6 / 29) ** 3
                  else y / (3 * (6 / 29) ** 2) + 4 / 29) - 16


class TestTheTables:
    def test_every_colour_is_the_published_one(self):
        for name in NEW:
            table = _published(name)
            assert len(table) == 256, name
            assert list(PALETTES[name]) == table, name

    def test_the_ends_known_from_elsewhere(self):
        """The first and last colours, written by hand from the sources."""
        ends = {"Turbo": ("#30123b", "#7a0403"),
                "Magma": ("#000004", "#fcfdbf"),
                "Plasma": ("#0d0887", "#f0f921"),
                "Cividis": ("#00204c", "#ffe945"),
                "Batlow": ("#011959", "#faccfa")}
        for name, (first, last) in ends.items():
            assert (PALETTES[name][0], PALETTES[name][-1]) == (first, last)

    def test_all_but_turbo_grow_in_lightness(self):
        """What makes them readable in grey (D-10), measured in ten bands.
        Turbo is a rainbow: dark at both ends."""
        for name in NEW:
            s = ContourSettings(palette=name, vmin=0, vmax=1, intervals=10)
            ls = [_lightness(c) for c in s.band_colours()]
            grows = all(b > a for a, b in zip(ls, ls[1:]))
            assert grows == (name != "Turbo"), (name, ls)

    def test_they_are_drawn(self):
        """Banded and smooth, each unlike every other palette."""
        for mode in (ContourMode.FILLED, ContourMode.SMOOTH):
            seen = set()
            for name in PALETTES:
                s = ContourSettings(palette=name, vmin=0, vmax=1,
                                    intervals=9, mode=mode)
                seen.add(tuple(s.colour_for(k / 20) for k in range(21)))
            assert len(seen) == len(PALETTES)
        assert sample_palette("Turbo", 1.0) == PALETTES["Turbo"][-1]

    def test_what_a_field_starts_with_is_the_same(self):
        assert (DEFAULT_PALETTE, FIELD_PALETTE) == ("Rainbow (24 bands)",
                                                    "Viridis")
        assert DISCRETE_PALETTES == {"Rainbow (24 bands)"}
        assert len(PALETTES["Viridis"]) == 6


class TestTheLicences:
    def test_the_texts_travel_with_the_package(self):
        """setuptools installs the files called LICEN[CS]E* of the root;
        Apache-2.0, BSD and MIT ask for their text beside the copy."""
        text = " ".join((_ROOT / "LICENSE-PALETTES.txt").read_text(
            encoding="utf-8").split())
        for phrase in ("Copyright 2019 Google LLC", "Apache License",
                       "END OF TERMS AND CONDITIONS", "Anton Mikhailov",
                       "Nathaniel Smith & Stefan van der Walt", "CC0",
                       "Copyright (c) 2017, Battelle Memorial Institute",
                       "Redistributions in binary form",
                       "Copyright (c) 2023, Fabio Crameri",
                       "Permission is hereby granted, free of charge",
                       "10.5281/zenodo.8409685"):
            assert phrase in text, phrase

    def test_the_notice_names_each(self):
        text = (_ROOT / "THIRD_PARTY.md").read_text(encoding="utf-8")
        for phrase in NEW + ("LICENSE-PALETTES.txt", "Apache-2.0", "CC0",
                             "Battelle", "Crameri"):
            assert phrase in text, phrase
