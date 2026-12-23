# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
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

**OGR GUI 0.1.0.** The fields came from Slip2D's ``SCALAR_FIELDS`` and
the one-click range was its factor-of-safety «0 to 6»; both are now the
program's: ``fields`` is a list of :class:`~ogr_ui.contours.ContourField`
and ``presets`` of :class:`~ogr_ui.contours.RangePreset`, one button each.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ogr_ui.widgets.number_box import NumberBox, keep_value, kept_value
from ogr_ui.contours import (
    PALETTES,
    ContourField,
    ContourMode,
    ContourSettings,
)
from ogr_ui.i18n import tr

_MODE_LABELS = [
    (ContourMode.FILLED, "Filled"),
    (ContourMode.FILLED_LINES, "Filled (with lines)"),
    (ContourMode.LINES, "Lines"),
    (ContourMode.SMOOTH, "Smooth gradient"),
    (ContourMode.OFF, "Off"),
]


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
        self.resize(460, 480)
        self._values = list(values or [])
        self.settings = ContourSettings.from_dict(settings.to_dict())
        # The sample values belong to ONE field — the one that was active
        # when the dialog opened. Fitting a range to them after the user
        # picks a different scalar would fit metres of head to factors of
        # safety, so the fit is only offered while the field matches.
        self._values_field = self.settings.field

        v = QVBoxLayout(self)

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
        self.sp_int = QSpinBox()
        self.sp_int.setRange(2, 40)
        keep_value(self.sp_int, self.settings.intervals)
        fr.addRow(tr("Number of intervals:"), self.sp_int)
        self.lbl_step = QLabel("")
        fr.addRow(tr("Interval size:"), self.lbl_step)
        # v0.1.82 — one-click ranges. The program's presets (OGR Slip2D's
        # «0 to 6», the published default of a factor of safety), and «Fit
        # to results», the one-shot version of the checkbox above, for
        # when the user wants today's data but not a range that keeps
        # moving under them.
        row = QWidget()
        hb = QVBoxLayout(row)
        hb.setContentsMargins(0, 0, 0, 0)
        self.preset_buttons = []
        for preset in presets:
            btn = QPushButton(tr(preset.label))
            if preset.tooltip:
                btn.setToolTip(tr(preset.tooltip))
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
        k = self.cbo_palette.findData(self.settings.palette)
        self.cbo_palette.setCurrentIndex(max(0, k))
        fs.addRow(tr("Palette:"), self.cbo_palette)
        self.chk_rev = QCheckBox(tr("Reverse colours"))
        self.chk_rev.setChecked(self.settings.reverse)
        fs.addRow("", self.chk_rev)
        self.preview = PalettePreview()
        fs.addRow(tr("Preview:"), self.preview)
        v.addWidget(gb_s)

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

        for w in (self.sp_min, self.sp_max, self.sp_int, self.sp_dec):
            w.valueChanged.connect(self._refresh)
        for w in (self.cbo_mode, self.cbo_palette):
            w.currentIndexChanged.connect(self._refresh)
        self.cbo_field.currentIndexChanged.connect(self._on_field_changed)
        for w in (self.chk_rev, self.chk_sci):
            w.toggled.connect(self._refresh)

        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel
                              | QDialogButtonBox.RestoreDefaults)
        bb.accepted.connect(self._accept)
        bb.rejected.connect(self.reject)
        bb.button(QDialogButtonBox.RestoreDefaults).clicked.connect(
            self._defaults)
        v.addWidget(bb)

        self._auto_help()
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
        if on and self._fittable():
            probe = ContourSettings.from_dict(self.settings.to_dict())
            probe.fit_to(self._values, percentile=self._fit_percentile())
            self.sp_min.blockSignals(True)
            self.sp_max.blockSignals(True)
            keep_value(self.sp_min, probe.vmin)
            keep_value(self.sp_max, probe.vmax)
            self.sp_min.blockSignals(False)
            self.sp_max.blockSignals(False)
        self._refresh()

    def _collect(self) -> ContourSettings:
        return ContourSettings(
            mode=self.cbo_mode.currentData(),
            palette=self.cbo_palette.currentData(),
            vmin=kept_value(self.sp_min),
            vmax=kept_value(self.sp_max),
            intervals=kept_value(self.sp_int),
            reverse=self.chk_rev.isChecked(),
            auto_range=self.chk_auto.isChecked(),
            field=self._field_key(),
            decimals=kept_value(self.sp_dec),
            scientific=self.chk_sci.isChecked(),
            opacity=self.settings.opacity,
        )

    def _refresh(self, *_a) -> None:
        s = self._collect()
        self.preview.set_settings(s)
        step = s.span / max(1, s.intervals)
        self.lbl_step.setText(s.format_value(step))

    def _on_field_changed(self, *_a) -> None:
        """A different scalar needs a different range, not the last one,
        and the help of the checkbox says what the new one's fit does."""
        self._auto_help()
        self._defaults()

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
        keep_value(self.sp_min, fresh.vmin)
        keep_value(self.sp_max, fresh.vmax)
        keep_value(self.sp_int, fresh.intervals)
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
        self.cbo_palette.setCurrentIndex(
            max(0, self.cbo_palette.findData(fresh.palette)))
        self._refresh()

    def _accept(self) -> None:
        self.settings = self._collect()
        self.accept()
