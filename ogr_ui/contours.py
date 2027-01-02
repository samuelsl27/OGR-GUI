# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
Contour engine — Interpret phase I2.

Turns a scalar field into colours: the palettes, the value-to-colour
mapping and the discretisation into levels. Deliberately **free of Qt**,
returning plain ``#rrggbb`` strings, so the mapping can be tested — and
reused for reports or exports — without a display.

Design points:

* **Banded by default, not smooth.** Engineering contour plots read as
  discrete intervals because that is how a reader extracts a number from
  a colour. A continuous gradient looks prettier and is harder to use, so
  ``FILLED`` snaps each value to the centre of its band and a separate
  ``SMOOTH`` mode is offered for those who want the gradient.
* **The range is separate from the palette.** Clamping outside values to
  the end colours (rather than leaving them uncoloured) means a user who
  narrows the range to inspect a detail still sees the whole model.
* **Auto-ranging is the field's.** A single surface with a factor of
  safety of 40 would otherwise squash every meaningful value into one
  band, so by default the automatic maximum is the 98th percentile. A
  field whose extreme IS the point (the peak stress at a tunnel wall)
  says so with ``ContourField.fit_percentile = 1``: the whole range
  (OGR GUI 0.1.1, spec 002).
* **An interval has a number or a size** (OGR GUI 0.2.11, spec 019). With
  ``interval_size`` the bands all measure that, and the maximum goes up to
  the end of the last one: the programs, the legend and the 3-D view paint
  equal bands from ``vmin`` to ``vmax``, so a narrower last band would be
  drawn where it is not. ``intervals`` is then the number that comes out.
* **A user's own colours travel with the settings** (spec 019):
  ``CUSTOM_PALETTE`` draws with ``table_colours``, not with ``PALETTES``.

**OGR GUI 0.1.0.** In OGR Slip2D this module also listed the fields a
limit-equilibrium result can contour (``SCALAR_FIELDS``,
``available_fields``) and gave the factor of safety its fixed 0–6 range in
``ContourSettings.for_field``. Those are that program's: each program
describes its fields with :class:`ContourField` (its key, its English
label, its starting settings) and its one-click ranges with
:class:`RangePreset`, and hands them to the Contour Options dialog.

Author: Samuel Sáez López
"""
from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum
from numbers import Real

from ogr_ui import palette_tables
from ogr_ui.numbers import format_number


class ContourMode(Enum):
    """How the scalar field is drawn."""

    OFF = "off"
    LINES = "lines"                  # iso-lines only
    FILLED = "filled"                # banded fill
    FILLED_LINES = "filled_lines"    # banded fill with iso-lines
    SMOOTH = "smooth"                # continuous gradient


# Palettes as ordered colour stops. The first two mirror the convention
# used by geotechnical software (red = unsafe), the rest are offered
# because a report may need a colour-blind-safe or greyscale figure.
PALETTES: dict[str, tuple[str, ...]] = {
    # v0.1.82 — the reference program's default factor-of-safety legend,
    # sampled pixel by pixel from a screenshot of the Ej_1 run supplied
    # with the benchmark (`referencias/Ejemplos/Ej_1/`, Interpret view).
    # These are MEASURED values, not a formula guessed from the look of
    # it: 24 bands over a fixed 0–6 range, i.e. one band per 0.25, with
    # the last band carrying everything at or above 6 ("6.000+").
    #
    # They happen to trace an HSV hue ramp from 0° (red) to 230° in 10°
    # steps, with the final band snapped to a pure 240° blue — but the
    # ramp is a description of the measurement, not its source, so the
    # measurement is what is written down.
    "Rainbow (24 bands)": (
        "#ff0000", "#ff2a00", "#ff5500", "#ff7f00", "#ffaa00", "#ffd400",
        "#feff00", "#d4ff00", "#a9ff00", "#7fff00", "#55ff00", "#2aff00",
        "#00ff00", "#00ff2a", "#00ff54", "#00ff7f", "#00ffa9", "#00ffd4",
        "#00ffff", "#00d4ff", "#00a9ff", "#007fff", "#0054ff", "#0000ff",
    ),
    "Stability": ("#dc1e1e", "#f06428", "#f5a03c", "#f5d750",
                  "#c8dc64", "#8cc864", "#64a064", "#6e6e78"),
    "Hot to cold": ("#b2182b", "#ef8a62", "#fddbc7", "#f7f7f7",
                    "#d1e5f0", "#67a9cf", "#2166ac"),
    "Viridis": ("#440154", "#414487", "#2a788e", "#22a884",
                "#7ad151", "#fde725"),
    "Blue to red": ("#2166ac", "#67a9cf", "#d1e5f0", "#fddbc7",
                    "#ef8a62", "#b2182b"),
    "Greyscale": ("#1a1a1a", "#4d4d4d", "#808080", "#b3b3b3",
                  "#e6e6e6"),
    # Colour-blind safe (Okabe-Ito derived), for figures that must remain
    # readable in print and to readers with colour vision deficiency.
    "Accessible": ("#332288", "#117733", "#44AA99", "#88CCEE",
                   "#DDCC77", "#CC6677", "#882255"),
    # 0.2.11 (spec 019) -- the tables their authors publish, whole; where
    # from and under which licence, in LICENSE-PALETTES.txt
    "Turbo": palette_tables.TURBO,
    "Magma": palette_tables.MAGMA,
    "Plasma": palette_tables.PLASMA,
    "Cividis": palette_tables.CIVIDIS,
    "Batlow": palette_tables.BATLOW,
}

DEFAULT_PALETTE = "Rainbow (24 bands)"

#: 0.2.0 -- the starting palette of a field with no start of its own
#: (:meth:`ContourSettings.automatic`), as OGR Slip2D 0.1.506 does for every
#: field that is not the factor of safety (OGR FEM2D's proposal D5, the
#: owner's decision of 2026-11-28). Its lightness (CIELAB L*) grows with the
#: value, so the order of the values reads in a grey copy and to a reader
#: who does not tell red from green; a divergent ramp such as «Hot to cold»,
#: light in the middle, only says something when the middle is a value with
#: a meaning.
FIELD_PALETTE = "Viridis"

# Palettes whose stops ARE the bands, one colour each, rather than a
# continuous ramp to be sampled. When the interval count matches the stop
# count the colour is taken straight from the list, which is the only way
# to reproduce a reference legend exactly: sampling a 24-stop ramp at band
# centres lands halfway between every pair of measured colours.
DISCRETE_PALETTES = frozenset({"Rainbow (24 bands)"})

#: 0.2.11 (spec 019) -- the ``palette`` of settings that draw with their own
#: colours (``table_colours``). It is not in ``PALETTES``: the colours are
#: the settings', not the package's.
CUSTOM_PALETTE = "Custom table"

#: How the colours of a custom table are used: blended from one to the next,
#: or one flat colour per band.
TABLE_INTERPOLATED = "interpolated"
TABLE_BANDS = "bands"
TABLE_MODES = (TABLE_INTERPOLATED, TABLE_BANDS)

#: The most bands an interval size gives, and the most colours of a custom
#: table: as many as the published tables have colours.
MAX_BANDS = 256

_HEX_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")


def _hex_to_rgb(value: str):
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def _rgb_to_hex(rgb) -> str:
    r, g, b = (max(0, min(255, int(round(c)))) for c in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def sample_palette(name: str, t: float) -> str:
    """Colour at position ``t`` in [0, 1] of a palette, interpolated."""
    return sample_colours(PALETTES.get(name) or PALETTES[DEFAULT_PALETTE], t)


def sample_colours(stops, t: float) -> str:
    """Colour at position ``t`` in [0, 1] of the ``#rrggbb`` colours
    ``stops``, evenly spaced and interpolated (0.2.11)."""
    if len(stops) == 1:
        return stops[0]
    t = 0.0 if not math.isfinite(t) else min(max(t, 0.0), 1.0)
    pos = t * (len(stops) - 1)
    i = min(int(pos), len(stops) - 2)
    f = pos - i
    a, b = _hex_to_rgb(stops[i]), _hex_to_rgb(stops[i + 1])
    return _rgb_to_hex(tuple(a[k] + f * (b[k] - a[k]) for k in range(3)))


def is_colour(value) -> bool:
    """Whether ``value`` is a colour written ``#rrggbb``."""
    return isinstance(value, str) and bool(_HEX_COLOUR.fullmatch(value))


def _valid_size(value) -> float:
    """``value`` as an interval size, or 0.0 (by number) if it is not a
    finite number greater than zero."""
    if isinstance(value, bool) or not isinstance(value, Real):
        return 0.0
    try:
        size = float(value)
    except OverflowError:
        return 0.0
    return size if math.isfinite(size) and size > 0 else 0.0


def bands_of_size(vmin: float, vmax: float, size: float) -> tuple[int, float]:
    """``(number of bands, where the last one ends)`` of ``size`` from
    ``vmin`` until they cover ``vmax`` (0.2.11, spec 019).

    The number is (vmax - vmin) / size rounded up. A division that is whole
    but for the floating-point error adds no band, and then the end is
    ``vmax`` itself. An empty or inverted range is one band. If more than
    ``MAX_BANDS`` come out, each measures the least whole multiple of
    ``size`` that gives no more than those.
    """
    span = vmax - vmin
    if not span > 0:
        return 1, vmin + size
    ratio = span / size
    if ratio > 2 ** 53:
        # no whole multiple can be told from the next one any more
        return MAX_BANDS, vmax
    # what the three numbers can be off by, seen in the ratio
    error = min(1e-9 * max(ratio, 1.0)
                + 4 * math.ulp(max(abs(vmin), abs(vmax))) / size, 1e-3)
    if ratio > MAX_BANDS + error:
        size *= math.ceil(ratio / MAX_BANDS - error / MAX_BANDS)
        ratio = span / size
        error = min(error, 1e-9 * max(ratio, 1.0))
    n = max(1, math.ceil(ratio - error))
    return n, (vmax if abs(ratio - n) <= error else vmin + n * size)


# ======================================================================
@dataclass
class ContourSettings:
    """Everything the contour dialog collects.

    ``interval_size`` (0.2.11, spec 019) greater than 0 gives the bands by
    their size: ``intervals`` is then worked out from it and ``vmax`` goes
    up to the end of the last band, when the settings are built or read
    (:meth:`from_dict`) and by :meth:`fit_to`. Whoever assigns ``vmin``,
    ``vmax`` or ``interval_size`` afterwards calls
    :meth:`apply_interval_size`. In ``SMOOTH`` mode building them does not
    do it, so a copy with other ``intervals`` keeps them.

    ``table_colours``, from the lowest value to the highest, are drawn when
    ``palette`` is ``CUSTOM_PALETTE``, and kept when it is not.
    """

    mode: ContourMode = ContourMode.FILLED
    palette: str = DEFAULT_PALETTE
    vmin: float = 0.0
    vmax: float = 6.0
    intervals: int = 24
    reverse: bool = False
    auto_range: bool = False
    field: str = ""              # which scalar is being contoured
    # Number formatting, shared with the legend
    decimals: int = 3
    scientific: bool = False
    opacity: float = 1.0
    # 0.2.11 (spec 019)
    interval_size: float = 0.0   # 0: by number (``intervals``)
    table_name: str = ""
    table_mode: str = TABLE_INTERPOLATED
    table_colours: tuple = ()    # "#rrggbb", lowest value first

    def __post_init__(self) -> None:
        self.interval_size = _valid_size(self.interval_size)
        if self.table_mode not in TABLE_MODES:
            self.table_mode = TABLE_INTERPOLATED
        colours = self.table_colours
        ok = (isinstance(colours, (list, tuple))
              and len(colours) <= MAX_BANDS and all(map(is_colour, colours)))
        # one bad colour would move the others to other values
        self.table_colours = tuple(c.lower() for c in colours) if ok else ()
        if self.mode != ContourMode.SMOOTH:
            self.apply_interval_size()

    def apply_interval_size(self) -> None:
        """Work out ``intervals`` from ``interval_size``, and take ``vmax``
        up to the end of the last band (:func:`bands_of_size`). It does
        nothing if the bands are given by their number. Applying it again
        changes nothing."""
        size = _valid_size(self.interval_size)
        if size and math.isfinite(self.vmin) and math.isfinite(self.vmax):
            self.intervals, self.vmax = bands_of_size(self.vmin, self.vmax,
                                                      size)

    # ------------------------------------------------------------------
    def colours(self) -> tuple:
        """The colours of the palette, or of the custom table when it is
        the one chosen and has any."""
        if self.palette == CUSTOM_PALETTE and self.table_colours:
            return tuple(self.table_colours)
        return PALETTES.get(self.palette) or PALETTES[DEFAULT_PALETTE]

    # ------------------------------------------------------------------
    @property
    def span(self) -> float:
        return max(self.vmax - self.vmin, 1e-12)

    def normalised(self, value: float) -> float:
        """Value mapped to [0, 1], clamped.

        Clamping (rather than returning None outside the range) means a
        user who narrows the range to study a detail still sees the whole
        model, drawn in the end colours.
        """
        if not math.isfinite(value):
            return 0.0
        t = (value - self.vmin) / self.span
        t = min(max(t, 0.0), 1.0)
        return 1.0 - t if self.reverse else t

    def level_index(self, value: float) -> int:
        """Which band a value falls in, 0 .. intervals-1."""
        n = max(1, self.intervals)
        idx = int(self.normalised(value) * n)
        return min(max(idx, 0), n - 1)

    def colour_for(self, value: float) -> str:
        """Colour of a value, honouring the mode.

        ``FILLED`` snaps to the centre of the band so the plot reads as
        discrete intervals, which is how an engineer takes a number off a
        colour scale. ``SMOOTH`` interpolates continuously, a custom table
        of one colour per band too: it has no bands.
        """
        if self.mode == ContourMode.SMOOTH:
            return sample_colours(self.colours(), self.normalised(value))
        n = max(1, self.intervals)
        stops = self.colours()
        if (self.palette == CUSTOM_PALETTE and self.table_colours
                and self.table_mode == TABLE_BANDS):
            # One colour per band; the bands past the last colour keep it.
            return stops[min(self.level_index(value), len(stops) - 1)]
        if (self.palette in DISCRETE_PALETTES and stops
                and len(stops) == n):
            # One measured colour per band: index it, do not interpolate.
            return stops[self.level_index(value)]
        centre = (self.level_index(value) + 0.5) / n
        return sample_colours(stops, centre)

    # ------------------------------------------------------------------
    def band_label(self, i: int) -> str:
        """Label of band ``i``: its lower bound, or ``"6.000+"`` for the
        last one.

        The mapping saturates (``normalised`` clamps), so everything above
        ``vmax`` shares the top band's colour. Labelling that band with a
        plain number would claim a precision the plot does not have; the
        reference writes it with a trailing ``+`` and so do we.
        """
        n = max(1, self.intervals)
        v = self.vmin + self.span * min(i, n) / n
        text = self.format_value(v)
        return f"{text}+" if i >= n else text

    def levels(self) -> list:
        """Boundary values of the bands, ``intervals + 1`` of them."""
        n = max(1, self.intervals)
        return [self.vmin + self.span * i / n for i in range(n + 1)]

    def band_colours(self) -> list:
        """One colour per band, for drawing the legend."""
        n = max(1, self.intervals)
        return [self.colour_for(self.vmin + self.span * (i + 0.5) / n)
                for i in range(n)]

    def format_value(self, v: float) -> str:
        # 0.1.4 (spec 005) -- always a decimal point, in every language
        return format_number(v, self.decimals, scientific=self.scientific)

    # ------------------------------------------------------------------
    def fit_to(self, values, percentile: float = 0.98) -> None:
        """Set the range from data, ignoring extreme outliers.

        A single surface with a factor of safety of 40 would otherwise
        squash every meaningful value into one band, so the upper bound
        comes from a percentile rather than the maximum. The minimum is
        taken as-is: the low end is exactly what matters in stability.

        With an ``interval_size`` the number of bands is worked out again
        and the maximum goes up to the end of the last one (0.2.11).

        Values that differ in 1e-9 of their size or less are one value with
        the round-off of the calculation, and have one colour (0.2.12, spec
        020): fitted to that noise, a constant field filled the palette.
        Noise around zero cannot be told from a small field, and is not.
        """
        vals = sorted(v for v in values if math.isfinite(v))
        if not vals:
            return
        lo = vals[0]
        k = min(len(vals) - 1, int(round(percentile * (len(vals) - 1))))
        hi = vals[k]
        if hi - lo <= 1e-9 * max(abs(lo), abs(hi)):
            hi = lo + max(abs(lo) * 0.1, 1.0)
        self.vmin, self.vmax = float(lo), float(hi)
        self.apply_interval_size()

    def to_dict(self) -> dict:
        return {"mode": self.mode.value, "palette": self.palette,
                "vmin": self.vmin, "vmax": self.vmax,
                "intervals": self.intervals, "reverse": self.reverse,
                "auto_range": self.auto_range, "field": self.field,
                "decimals": self.decimals, "scientific": self.scientific,
                "opacity": self.opacity,
                "interval_size": self.interval_size,
                "table_name": self.table_name,
                "table_mode": self.table_mode,
                "table_colours": list(self.table_colours)}

    # ------------------------------------------------------------------
    @classmethod
    def automatic(cls, field: str) -> "ContourSettings":
        """The starting point of a field with no fixed range: the range
        follows the data, in eight bands of ``FIELD_PALETTE`` (0.2.0, as
        OGR Slip2D 0.1.506; until then «Hot to cold», a diverging one).

        In OGR Slip2D this was what every field but the factor of safety
        started from (``for_field``), because a total head in metres does
        not live in 0–6 and no fixed range would suit two models."""
        return cls(field=field, palette=FIELD_PALETTE, intervals=8,
                   auto_range=True, decimals=2)

    @classmethod
    def from_dict(cls, d: dict) -> "ContourSettings":
        settings = cls(
            mode=ContourMode(d.get("mode", "filled")),
            palette=str(d.get("palette", DEFAULT_PALETTE)),
            vmin=float(d.get("vmin", 0.0)),
            vmax=float(d.get("vmax", 6.0)),
            intervals=int(d.get("intervals", 24)),
            reverse=bool(d.get("reverse", False)),
            auto_range=bool(d.get("auto_range", False)),
            field=str(d.get("field", "")),
            decimals=int(d.get("decimals", 3)),
            scientific=bool(d.get("scientific", False)),
            opacity=float(d.get("opacity", 1.0)),
            interval_size=d.get("interval_size", 0.0),
            table_name=str(d.get("table_name") or ""),
            table_mode=d.get("table_mode", TABLE_INTERPOLATED),
            table_colours=d.get("table_colours") or (),
        )
        settings.apply_interval_size()
        return settings


# ======================================================================
# What a program says about its fields
# ======================================================================
@dataclass(frozen=True)
class ContourField:
    """One scalar a program can contour.

    ``label`` is English and is shown through ``tr()``: the program adds
    its translation. ``start`` is the settings the field starts from and
    goes back to with *Restore Defaults*; None is
    :meth:`ContourSettings.automatic`.

    ``fit_percentile`` (OGR GUI 0.1.1, spec 002) is the share of the
    values the automatic maximum covers, in (0, 1]: 0.98 leaves a single
    extreme value out, 1 is the whole range. The dialog fits with it; a
    program that fits the range itself when it draws passes the same one
    to :meth:`ContourSettings.fit_to`, or the drawing and the dialog
    disagree. A wrong one is refused here, where it is declared, not when
    the dialog opens.

    ``modes_not_drawn`` (0.2.12, spec 020) is each :class:`ContourMode` the
    program does not draw for this field, with the reason: English, shown
    through ``tr()``. The dialog offers them disabled, saying it. The mode
    the field starts from cannot be one of them."""

    key: str
    label: str
    start: "ContourSettings | None" = None
    fit_percentile: float = 0.98
    modes_not_drawn: "Mapping[ContourMode, str] | None" = field(
        default=None, hash=False)

    def __post_init__(self) -> None:
        p = self.fit_percentile
        ok = (isinstance(p, (int, float)) and not isinstance(p, bool)
              and math.isfinite(p) and 0 < p <= 1)
        if not ok:
            raise ValueError(
                f"the fit percentile of the field {self.key!r} must be a "
                f"number in (0, 1], not {p!r}")
        modes = dict(self.modes_not_drawn or {})
        for mode, reason in modes.items():
            if not isinstance(mode, ContourMode):
                raise ValueError(f"the field {self.key!r} does not draw "
                                 f"{mode!r}, which is not a ContourMode")
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(f"the field {self.key!r} does not draw "
                                 f"{mode} and does not say why")
        if modes and self.defaults().mode in modes:
            raise ValueError(f"the field {self.key!r} starts from "
                             f"{self.defaults().mode}, which it does not draw")
        object.__setattr__(self, "modes_not_drawn", modes)

    def defaults(self) -> ContourSettings:
        if self.start is None:
            return ContourSettings.automatic(self.key)
        fresh = ContourSettings.from_dict(self.start.to_dict())
        fresh.field = self.key
        return fresh


@dataclass(frozen=True)
class RangePreset:
    """A one-click range of the Contour Options dialog: it sets the bounds
    and the intervals once and turns the automatic range off. ``label`` and
    ``tooltip`` are English, shown through ``tr()``.

    ``not_for`` (0.2.13, spec 024) is each field the range means nothing
    for, by its key, with the reason: English, shown through ``tr()``. With
    that field selected the dialog offers the range disabled, saying it."""

    label: str
    vmin: float
    vmax: float
    intervals: int
    tooltip: str = ""
    not_for: "Mapping[str, str] | None" = field(default=None, hash=False)

    def __post_init__(self) -> None:
        fields = dict(self.not_for or {})
        for key, reason in fields.items():
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(f"the range {self.label!r} is not for the "
                                 f"field {key!r} and does not say why")
        object.__setattr__(self, "not_for", fields)
