# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
Contour Options dialog — Interpret phase I2.

Collects the scalar field, the value range, the number of intervals, the
draw mode and the palette, following the specification's *Contour
Options* module.

Two choices worth stating:

* **The palette preview is live.** A list of palette names tells the user
  nothing; a strip of the actual colours does. The preview is drawn from
  the same sampling function the plot uses, so what is previewed is what
  will be drawn.
* **Auto-range is a checkbox, and there are one-shot buttons beside it.**
  Left on, the range follows the data as results change; switched off,
  the user's own bounds are kept. The buttons (*0 to 6*, *Fit to results*)
  set the bounds once and turn the checkbox off, which is the honest way
  to offer them: a "fit" that pretended to keep following the data would
  silently go stale the next time the method changed.
* **The range follows the scalar.** Switching field resets the bounds to
  that field's defaults, because a 0–6 range means everything for a
  factor of safety and nothing for a total head in metres.
* **So does the fit** (OGR GUI 0.1.1, spec 002). The three fits -- the
  checkbox, *Fit to results* and *Restore Defaults* -- use the selected
  field's ``fit_percentile``, and the checkbox's help says whether that
  field trims the extreme values or keeps the whole range.
* **The intervals go by their number or by their size** (OGR GUI 0.2.11,
  spec 019). The one not chosen is shown, disabled, with what comes out;
  with a size, a note says how many intervals there are and where the
  scale ends, which may be above the maximum written.
* **The user's own table is edited here** (spec 019), beside the preview,
  in :class:`~ogr_ui.dialogs.colour_table_editor.ColourTableEditor`.
  Restoring the defaults or changing field stops using it but does not
  delete it.
* **Only the modes the program draws can be chosen** (OGR GUI 0.2.12, spec
  020). The others are shown disabled, with the reason the field gives
  (``ContourField.modes_not_drawn``).
* **So with the one-click ranges** (OGR GUI 0.2.13, spec 024): the ones that
  mean nothing for the selected field (``RangePreset.not_for``).

**OGR GUI 0.1.0.** The fields came from Slip2D's ``SCALAR_FIELDS`` and
the one-click range was its factor-of-safety «0 to 6»; both are now the
program's: ``fields`` is a list of :class:`~ogr_ui.contours.ContourField`
and ``presets`` of :class:`~ogr_ui.contours.RangePreset`, one button each.

Author: Samuel Sáez López
"""
from __future__ import annotations

import math
from html import escape

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ogr_ui.widgets.number_box import (
    NumberBox,
    PreciseNumberBox,
    keep_value,
    kept_value,
)
from ogr_ui.contours import (
    CUSTOM_PALETTE,
    DEFAULT_PALETTE,
    DISCRETE_PALETTES,
    MAX_BANDS,
    PALETTES,
    TABLE_BANDS,
    TABLE_INTERPOLATED,
    ContourField,
    ContourMode,
    ContourSettings,
    sample_colours,
)
from ogr_ui.dialogs.colour_table_editor import ColourTableEditor
from ogr_ui.i18n import tr
from ogr_ui.numbers import exact_text

_MODE_LABELS = [
    (ContourMode.FILLED, "Filled"),
    (ContourMode.FILLED_LINES, "Filled (with lines)"),
    (ContourMode.LINES, "Lines"),
    (ContourMode.SMOOTH, "Smooth gradient"),
    (ContourMode.OFF, "Off"),
]

_BY_NUMBER, _BY_SIZE = "number", "size"
#: The numbers of intervals the box offers.
_FEWEST, _MOST = 2, 40
#: How many colours a custom table takes from a table too long to edit.
_SAMPLES = 11


def _short(value: float) -> str:
    """``value`` to six figures, for a note."""
    return exact_text(float(f"{value:.6g}"))


def _round_up(value: float) -> float:
    """``value`` to three figures, never below it: a size to start from
    that gives no more intervals than there were."""
    if not (math.isfinite(value) and value > 0):
        return 1.0
    unit = 10.0 ** (math.floor(math.log10(value)) - 2)
    return float(f"{math.ceil(value / unit - 1e-9) * unit:.3g}")


class PalettePreview(QWidget):
    """A strip of the actual band colours."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._settings = ContourSettings()
        self.setMinimumHeight(28)

    def set_settings(self, settings: ContourSettings) -> None:
        self._settings = settings
        self.update()

    def paintEvent(self, _event):  # noqa: N802
        p = QPainter(self)
        colours = self._settings.band_colours()
        if not colours:
            p.end()
            return
        w = self.width() / len(colours)
        for i, c in enumerate(colours):
            p.fillRect(int(i * w), 0, int(w) + 1, self.height(),
                       QColor(c))
        p.setPen(QColor("#404040"))
        p.drawRect(0, 0, self.width() - 1, self.height() - 1)
        p.end()


class ContourOptionsDialog(QDialog):
    """Configure the contour plot."""

    def __init__(self, settings: ContourSettings, fields=(),
                 values=None, presets=(), parent=None):
        super().__init__(parent)
        self._fields = {f.key: f for f in fields}
        if not self._fields:
            # a settings object with no field list: the field it names,
            # with the automatic start
            key = settings.field
            self._fields = {key: ContourField(key, key)}
        self.setWindowTitle(tr("Contour Options"))
        self._values = list(values or [])
        # where a custom table with no colours yet starts from
        self._last_palette = DEFAULT_PALETTE
        self.settings = ContourSettings.from_dict(settings.to_dict())
        # The sample values belong to ONE field — the one that was active
        # when the dialog opened. Fitting a range to them after the user
        # picks a different scalar would fit metres of head to factors of
        # safety, so the fit is only offered while the field matches.
        self._values_field = self.settings.field

        root = QVBoxLayout(self)
        # 0.2.11 -- two columns: with the custom table in one, the dialog
        # did not fit a screen of 768 px
        columns = QHBoxLayout()
        v, right = QVBoxLayout(), QVBoxLayout()
        columns.addLayout(v, 1)
        columns.addLayout(right, 1)
        root.addLayout(columns)

        gb_f = QGroupBox(tr("Scalar field"))
        ff = QFormLayout(gb_f)
        self.cbo_field = QComboBox()
        for f in self._fields.values():
            self.cbo_field.addItem(tr(f.label) if f.label else f.key, f.key)
        i = self.cbo_field.findData(self.settings.field)
        self.cbo_field.setCurrentIndex(max(0, i))
        ff.addRow(tr("Show:"), self.cbo_field)
        v.addWidget(gb_f)

        gb_r = QGroupBox(tr("Range"))
        fr = QFormLayout(gb_r)
        self.chk_auto = QCheckBox(tr("Automatic range from the results"))
        self.chk_auto.setChecked(self.settings.auto_range)
        self.chk_auto.toggled.connect(self._on_auto_toggled)
        fr.addRow("", self.chk_auto)
        # 0.1.4 (spec 005) -- a decimal point on any machine: a Qt box on a
        # Spanish one read «2.5» as 25
        # 0.2.8 (spec 016) -- each number is loaded with keep_value and read
        # with kept_value: what nobody touched comes back to the last bit
        self.sp_min = NumberBox()
        self.sp_min.setDecimals(4)
        self.sp_min.setRange(-1e9, 1e9)
        keep_value(self.sp_min, self.settings.vmin)
        fr.addRow(tr("Minimum:"), self.sp_min)
        self.sp_max = NumberBox()
        self.sp_max.setDecimals(4)
        self.sp_max.setRange(-1e9, 1e9)
        keep_value(self.sp_max, self.settings.vmax)
        fr.addRow(tr("Maximum:"), self.sp_max)
        # 0.2.11 (spec 019) -- by their number or by their size
        self.cbo_by = QComboBox()
        self.cbo_by.addItem(tr("Their number"), _BY_NUMBER)
        self.cbo_by.addItem(tr("Their size"), _BY_SIZE)
        fr.addRow(tr("Intervals given by:"), self.cbo_by)
        self.sp_int = QSpinBox()
        fr.addRow(tr("Number of intervals:"), self.sp_int)
        self.sp_size = PreciseNumberBox()
        self.sp_size.setRange(1e-9, 2e9)
        self.sp_size.setStepType(QSpinBox.StepType.AdaptiveDecimalStepType)
        fr.addRow(tr("Interval size:"), self.sp_size)
        self.lbl_scale = QLabel("")
        self.lbl_scale.setWordWrap(True)
        # room for its lines from the start: nothing below it jumps
        self.lbl_scale.setMinimumHeight(
            2 * self.lbl_scale.fontMetrics().lineSpacing())
        self.lbl_scale.setAlignment(Qt.AlignmentFlag.AlignTop
                                    | Qt.AlignmentFlag.AlignLeft)
        fr.addRow(self.lbl_scale)
        self._load_intervals(self.settings)
        # v0.1.82 — one-click ranges. The program's presets (OGR Slip2D's
        # «0 to 6», the published default of a factor of safety), and «Fit
        # to results», the one-shot version of the checkbox above, for
        # when the user wants today's data but not a range that keeps
        # moving under them.
        row = QWidget()
        hb = QVBoxLayout(row)
        hb.setContentsMargins(0, 0, 0, 0)
        self._presets = tuple(presets)
        self.preset_buttons = []
        for preset in self._presets:
            btn = QPushButton(tr(preset.label))
            btn.clicked.connect(
                lambda _=False, pr=preset: self._range_preset(pr))
            hb.addWidget(btn)
            self.preset_buttons.append(btn)
        self.btn_fit = QPushButton(tr("Fit to results"))
        self.btn_fit.setToolTip(tr(
            "Set the range from the values actually present, once."))
        self.btn_fit.clicked.connect(self._range_fit)
        hb.addWidget(self.btn_fit)
        fr.addRow("", row)
        v.addWidget(gb_r)

        gb_s = QGroupBox(tr("Appearance"))
        fs = QFormLayout(gb_s)
        self.cbo_mode = QComboBox()
        for mode, label in _MODE_LABELS:
            self.cbo_mode.addItem(tr(label), mode)
        j = self.cbo_mode.findData(self.settings.mode)
        self.cbo_mode.setCurrentIndex(max(0, j))
        fs.addRow(tr("Mode:"), self.cbo_mode)
        self.cbo_palette = QComboBox()
        for name in PALETTES:
            # The palette name is both DATA (the key) and LABEL: translate
            # what is shown and store the key, exactly as the mode combo
            # two lines above already does.
            self.cbo_palette.addItem(tr(name), name)
        self.cbo_palette.addItem(tr("Custom table"), CUSTOM_PALETTE)
        k = self.cbo_palette.findData(self.settings.palette)
        self.cbo_palette.setCurrentIndex(max(0, k))
        fs.addRow(tr("Palette:"), self.cbo_palette)
        self.chk_rev = QCheckBox(tr("Reverse colours"))
        self.chk_rev.setChecked(self.settings.reverse)
        fs.addRow("", self.chk_rev)
        self.preview = PalettePreview()
        fs.addRow(tr("Preview:"), self.preview)
        right.addWidget(gb_s)
        self.table = ColourTableEditor()
        self.table.set_table(self.settings.table_name,
                             self.settings.table_mode,
                             self.settings.table_colours)
        right.addWidget(self.table, 1)

        gb_n = QGroupBox(tr("Number format"))
        fn = QFormLayout(gb_n)
        self.sp_dec = QSpinBox()
        self.sp_dec.setRange(0, 8)
        keep_value(self.sp_dec, self.settings.decimals)
        fn.addRow(tr("Decimal places:"), self.sp_dec)
        self.chk_sci = QCheckBox(tr("Scientific notation"))
        self.chk_sci.setChecked(self.settings.scientific)
        fn.addRow("", self.chk_sci)
        v.addWidget(gb_n)
        v.addStretch(1)

        for w in (self.sp_min, self.sp_max, self.sp_int, self.sp_size,
                  self.sp_dec):
            w.valueChanged.connect(self._refresh)
        for w in (self.cbo_mode, self.cbo_palette):
            w.currentIndexChanged.connect(self._refresh)
        self.cbo_by.currentIndexChanged.connect(self._on_by_changed)
        self.table.changed.connect(self._refresh)
        self.cbo_field.currentIndexChanged.connect(self._on_field_changed)
        for w in (self.chk_rev, self.chk_sci):
            w.toggled.connect(self._refresh)

        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel
                              | QDialogButtonBox.RestoreDefaults)
        bb.accepted.connect(self._accept)
        bb.rejected.connect(self.reject)
        bb.button(QDialogButtonBox.RestoreDefaults).clicked.connect(
            self._defaults)
        root.addWidget(bb)

        self._auto_help()
        self._gate_modes()
        self._gate_presets()
        self._on_auto_toggled(self.chk_auto.isChecked())
        self._refresh()

    # ------------------------------------------------------------------
    def _fittable(self) -> bool:
        """True when the sample values belong to the selected field."""
        return bool(self._values) and (
            self._field_key() == self._values_field)

    def _on_auto_toggled(self, on: bool) -> None:
        self.sp_min.setEnabled(not on)
        self.sp_max.setEnabled(not on)
        self.btn_fit.setEnabled(self._fittable())
        self._refresh()

    def _fit_bounds(self) -> None:
        """The bounds of the automatic range, shown: with a size they
        depend on it too (0.2.11)."""
        probe = self._collect()
        probe.fit_to(self._values, percentile=self._fit_percentile())
        self._show_value(self.sp_min, probe.vmin)
        self._show_value(self.sp_max, probe.vmax)

    @staticmethod
    def _show_value(box, value) -> None:
        """``value`` in ``box``, without its ``valueChanged``."""
        blocked = box.blockSignals(True)
        try:
            keep_value(box, value)
        finally:
            box.blockSignals(blocked)

    # ------------------------------------------------------------------
    # The intervals, by number or by size (0.2.11, spec 019)
    # ------------------------------------------------------------------
    def _by_size(self) -> bool:
        return self.cbo_by.currentData() == _BY_SIZE

    def _load_intervals(self, s: ContourSettings) -> None:
        """Show the intervals of ``s``, without a refresh."""
        by = _BY_SIZE if s.interval_size else _BY_NUMBER
        blocked = self.cbo_by.blockSignals(True)
        try:
            self.cbo_by.setCurrentIndex(self.cbo_by.findData(by))
        finally:
            self.cbo_by.blockSignals(blocked)
        # the number to go back to; with a size, the one that came out if
        # the box offers it
        self._number = s.intervals if by == _BY_NUMBER else \
            min(max(s.intervals, _FEWEST), _MOST)
        self._show_number(self._number)
        if s.interval_size:
            self._show_value(self.sp_size, s.interval_size)
        self._enable_intervals()

    def _show_number(self, n: int) -> None:
        blocked = self.sp_int.blockSignals(True)
        try:
            self.sp_int.setSpecialValueText("")
            self.sp_int.setRange(_FEWEST, _MOST)
        finally:
            self.sp_int.blockSignals(blocked)
        self._show_value(self.sp_int, n)

    def _enable_intervals(self) -> None:
        by_size = self._by_size()
        self.sp_int.setEnabled(not by_size)
        self.sp_int.setToolTip(
            tr("It comes out of the size of the intervals.")
            if by_size else "")
        self.sp_size.setEnabled(by_size)
        self.sp_size.setToolTip(
            "" if by_size else
            tr("It comes out of the number of intervals."))

    def _on_by_changed(self, *_a) -> None:
        if self._by_size():
            # start from the intervals there are, not from another drawing
            self._number = kept_value(self.sp_int)
            span = max(kept_value(self.sp_max) - kept_value(self.sp_min), 0)
            self._show_value(self.sp_size, _round_up(span / self._number))
        else:
            self._show_number(self._number)
        self._enable_intervals()
        self._refresh()

    def _show_intervals(self, s: ContourSettings) -> None:
        """What comes out of the half not chosen, and the note."""
        step = s.span / max(1, s.intervals)
        if not self._by_size():
            self._show_value(self.sp_size, float(f"{step:.6g}"))
            self.lbl_scale.setText("")
            return
        if s.auto_range and not self._fittable():
            # the range is not known here: the program fits it on drawing
            self.sp_int.setSpecialValueText(tr("From the results"))
            self._show_value(self.sp_int, 0)
            self.lbl_scale.setText(tr(
                "Their number will follow the range of the results."))
            return
        self.sp_int.setSpecialValueText("")
        self._show_value(self.sp_int, s.intervals)
        if step > 1.5 * s.interval_size:
            text = tr("That size gives more than {0} intervals: they will "
                      "measure {1}, up to {2}.").format(
                          MAX_BANDS, _short(step), _short(s.vmax))
        elif s.intervals == 1:
            text = tr("One interval; the scale ends at {0}.").format(
                _short(s.vmax))
        else:
            text = tr("{0} intervals; the scale ends at {1}.").format(
                s.intervals, _short(s.vmax))
        self.lbl_scale.setText(text)

    # ------------------------------------------------------------------
    # The custom table (0.2.11, spec 019)
    # ------------------------------------------------------------------
    def _start_table(self) -> None:
        """The first time the custom table is chosen it starts from the
        palette there was, so that the drawing does not change."""
        palette = self._last_palette
        colours, use = PALETTES[palette], TABLE_INTERPOLATED
        if palette in DISCRETE_PALETTES \
                and self._collect().intervals == len(colours):
            use = TABLE_BANDS
        elif len(colours) > _MOST:
            colours = [sample_colours(colours, i / (_SAMPLES - 1))
                       for i in range(_SAMPLES)]
        self.table.set_table(self.table.name(), use, colours)

    def _show_table(self, s: ContourSettings) -> None:
        custom = s.palette == CUSTOM_PALETTE
        self.table.setEnabled(custom)
        self.table.setToolTip("" if custom else tr(
            "Choose the custom table in «Palette:» to use its colours."))
        smooth = s.mode == ContourMode.SMOOTH
        self.table.set_blended_only(smooth)
        self.cbo_palette.setItemText(
            self.cbo_palette.findData(CUSTOM_PALETTE),
            s.table_name or tr("Custom table"))
        n, k, note = s.intervals, len(s.table_colours), ""
        unknown = self._by_size() and s.auto_range and not self._fittable()
        if custom and s.table_mode == TABLE_BANDS and not smooth \
                and not unknown:
            if n > k:
                note = tr("{0} colours for {1} intervals: the last colour "
                          "is repeated.").format(k, n)
            elif n < k:
                note = tr("{0} colours for {1} intervals: the last ones are "
                          "not used.").format(k, n)
        self.table.set_usage_note(note)

    def _collect(self) -> ContourSettings:
        by_size = self._by_size()
        s = ContourSettings(
            mode=self.cbo_mode.currentData(),
            palette=self.cbo_palette.currentData(),
            vmin=kept_value(self.sp_min),
            vmax=kept_value(self.sp_max),
            intervals=self._number if by_size else kept_value(self.sp_int),
            reverse=self.chk_rev.isChecked(),
            auto_range=self.chk_auto.isChecked(),
            field=self._field_key(),
            decimals=kept_value(self.sp_dec),
            scientific=self.chk_sci.isChecked(),
            opacity=self.settings.opacity,
            interval_size=kept_value(self.sp_size) if by_size else 0.0,
            table_name=self.table.name(),
            table_mode=self.table.use(),
            table_colours=self.table.colours(),
        )
        s.apply_interval_size()
        return s

    def _refresh(self, *_a) -> None:
        palette = self.cbo_palette.currentData()
        if palette != CUSTOM_PALETTE:
            self._last_palette = palette
        elif not self.table.colours():
            self._start_table()
        if self.chk_auto.isChecked() and self._fittable():
            self._fit_bounds()
        s = self._collect()
        self.preview.set_settings(s)
        self._show_intervals(s)
        self._show_table(s)

    def _on_field_changed(self, *_a) -> None:
        """A different scalar needs a different range, not the last one,
        and the help of the checkbox says what the new one's fit does."""
        self._auto_help()
        self._gate_modes()
        self._gate_presets()
        self._defaults()

    def _gate_modes(self) -> None:
        """The modes the selected field does not draw, disabled saying why
        (0.2.12, spec 020). If one was chosen, the mode the field starts
        from, which it draws."""
        field = self._field()
        for i in range(self.cbo_mode.count()):
            reason = field.modes_not_drawn.get(self.cbo_mode.itemData(i))
            self.cbo_mode.model().item(i).setEnabled(reason is None)
            # as rich text: Qt breaks the lines of no other tooltip
            self.cbo_mode.setItemData(
                i, None if reason is None else f"<qt>{escape(tr(reason))}</qt>",
                Qt.ItemDataRole.ToolTipRole)
        if self.cbo_mode.currentData() in field.modes_not_drawn:
            self.cbo_mode.setCurrentIndex(
                self.cbo_mode.findData(field.defaults().mode))

    def _gate_presets(self) -> None:
        """The ranges that mean nothing for the selected field, disabled
        saying why; the others, with their own help (0.2.13, spec 024)."""
        key = self._field_key()
        for preset, btn in zip(self._presets, self.preset_buttons):
            reason = preset.not_for.get(key)
            btn.setEnabled(reason is None)
            btn.setToolTip(tr(preset.tooltip) if reason is None
                           else f"<qt>{escape(tr(reason))}</qt>")

    def _auto_help(self) -> None:
        """The help of the automatic-range checkbox, for the selected
        field (OGR GUI 0.1.1, spec 002): a field that keeps the whole range
        does not trim, and saying it does would be false."""
        if self._fit_percentile() >= 1:
            text = tr("Left on, the range follows the data as results "
                      "change, from the smallest value to the largest.")
        else:
            text = tr("Left on, the range follows the data as results "
                      "change. The upper bound uses a percentile so a "
                      "single extreme value cannot squash everything else "
                      "into one band.")
        self.chk_auto.setToolTip(text)

    def _field_key(self) -> str:
        key = self.cbo_field.currentData()
        return key if key is not None else ""

    def _field(self) -> ContourField:
        """The selected field as the program declared it."""
        key = self._field_key()
        return self._fields.get(key) or ContourField(key, key)

    def _fit_percentile(self) -> float:
        """The share of the values the selected field's fit covers
        (OGR GUI 0.1.1, spec 002): 0.98 unless the program says so."""
        return self._field().fit_percentile

    def _range_preset(self, preset) -> None:
        self.chk_auto.setChecked(False)
        keep_value(self.sp_min, preset.vmin)
        keep_value(self.sp_max, preset.vmax)
        # a preset says how many intervals, not how big
        self.cbo_by.setCurrentIndex(self.cbo_by.findData(_BY_NUMBER))
        keep_value(self.sp_int, preset.intervals)
        self._refresh()

    def _range_fit(self) -> None:
        if not self._fittable():
            return
        probe = self._collect()
        probe.fit_to(self._values, percentile=self._fit_percentile())
        self.chk_auto.setChecked(False)
        keep_value(self.sp_min, probe.vmin)
        keep_value(self.sp_max, probe.vmax)
        self._refresh()

    def _defaults(self) -> None:
        field = self._field()
        fresh = field.defaults()
        if fresh.auto_range and self._fittable():
            fresh.fit_to(self._values, percentile=field.fit_percentile)
        self._load_intervals(fresh)
        keep_value(self.sp_min, fresh.vmin)
        keep_value(self.sp_max, fresh.vmax)
        keep_value(self.sp_dec, fresh.decimals)
        self.chk_auto.setChecked(fresh.auto_range)
        # OGR GUI 0.1.0 -- the field's own start, every control of it. In
        # Slip2D every field started FILLED, not reversed and not
        # scientific, so writing those three as constants was the same
        # thing; a field that starts otherwise came back to Slip2D's
        # constants (found porting the tests, test_contours_v010).
        self.chk_rev.setChecked(fresh.reverse)
        self.chk_sci.setChecked(fresh.scientific)
        self.cbo_mode.setCurrentIndex(
            max(0, self.cbo_mode.findData(fresh.mode)))
        if fresh.table_colours:
            # a table of the user's is not deleted: it stops being used
            self.table.set_table(fresh.table_name, fresh.table_mode,
                                 fresh.table_colours)
        self.cbo_palette.setCurrentIndex(
            max(0, self.cbo_palette.findData(fresh.palette)))
        self._refresh()

    def _accept(self) -> None:
        self.settings = self._collect()
        self.accept()
