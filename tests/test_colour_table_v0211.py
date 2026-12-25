# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.11 (spec 019) — the user's own colour table, and the controls of
the Contour Options dialog for it and for the size of the intervals.

Every control moves what the dialog gives back (rule 7), every one of those
moves the drawing, and the legend, read pixel by pixel, has the colours of
the bands.
"""
from __future__ import annotations

import contextlib

from ogr_ui.contours import (CUSTOM_PALETTE, DEFAULT_PALETTE, PALETTES,
                             ContourField, ContourMode, ContourSettings,
                             RangePreset, sample_palette)

RGB = ("#ff0000", "#00ff00", "#0000ff")


def _app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def legend_colours(s) -> list:
    """The colour painted in the middle of each band of the legend, from
    the lowest, configured as the programs do."""
    import shiboken6
    from ogr_ui.widgets import ColourScaleLegend
    _app()
    w = ColourScaleLegend()
    try:
        w.resize(120, 700)
        n = s.intervals
        w.configure(s.vmin, s.vmax, s.colour_for, title="", steps=n,
                    bands=s.band_colours(),
                    labels=[s.band_label(i) for i in range(n + 1)])
        image = w.grab().toImage()
        ratio = image.devicePixelRatio()
        top, bottom = w.title_rect(w.width()).height() + 8, w.height() - 4
        return [image.pixelColor(
            int(12 * ratio),
            int((bottom - (i + 0.5) / n * (bottom - top)) * ratio)).name()
            for i in range(n)]
    finally:
        shiboken6.delete(w)


def _table(use="interpolated", **more):
    values = dict(vmin=0, vmax=3, intervals=3, palette=CUSTOM_PALETTE,
                  table_mode=use, table_colours=RGB)
    values.update(more)
    return ContourSettings(**values)


# ======================================================================
class TestTheEngine:
    def test_one_colour_per_band(self):
        s = _table("bands")
        assert s.band_colours() == list(RGB)
        assert legend_colours(s) == list(RGB)

    def test_blended(self):
        """Five bands over three colours: their centres are at 0.1, 0.3,
        0.5, 0.7 and 0.9, by hand 0.2 of the way from red to green..."""
        s = _table(intervals=5)
        assert s.band_colours() == ["#cc3300", "#669900", "#00ff00",
                                    "#009966", "#0033cc"]
        assert legend_colours(s) == s.band_colours()

    def test_missing_colours_repeat_the_last_and_spare_ones_wait(self):
        assert _table("bands", intervals=5).band_colours() == \
            list(RGB) + [RGB[-1]] * 2
        assert _table("bands", intervals=2).band_colours() == list(RGB[:2])

    def test_reversed(self):
        for mode in ("bands", "interpolated"):
            assert _table(mode, reverse=True).band_colours() == \
                _table(mode).band_colours()[::-1]

    def test_smooth_blends_either_way(self):
        for mode in ("bands", "interpolated"):
            s = _table(mode, mode=ContourMode.SMOOTH)
            assert s.colour_for(0) == RGB[0] and s.colour_for(3) == RGB[2]
            assert s.colour_for(0.75) == "#808000"

    def test_with_a_size(self):
        s = _table("bands", vmax=2.5, intervals=9, interval_size=1.0)
        assert s.band_colours() == list(RGB) and s.vmax == 3

    def test_no_valid_table_draws_the_default_palette(self):
        plain = ContourSettings(vmin=0, vmax=3, intervals=3)
        for bad in ([], None, "#ff0000", ["red", "#00ff00"], [1, 2], {},
                    ["#ff0000"] * 257, ["#ff0000\n"]):
            s = ContourSettings.from_dict(dict(
                _table().to_dict(), table_colours=bad))
            assert s.table_colours == ()
            assert s.band_colours() == plain.band_colours(), bad
        assert sample_palette(CUSTOM_PALETTE, 0) == PALETTES[
            DEFAULT_PALETTE][0]
        assert _table("something else").table_mode == "interpolated"

    def test_kept_but_not_drawn_with_another_palette(self):
        s = _table(palette="Magma")
        assert s.to_dict()["table_colours"] == list(RGB)
        assert s.band_colours() == ContourSettings(
            vmin=0, vmax=3, intervals=3, palette="Magma").band_colours()


# ======================================================================
_FIELD = ContourField("f", "f", fit_percentile=1.0)


@contextlib.contextmanager
def _dialog(settings=None, values=None, presets=(), language="en"):
    import shiboken6
    from ogr_ui.dialogs.contour_options_dialog import ContourOptionsDialog
    from ogr_ui.i18n import current_language, set_language
    _app()
    before = current_language()
    try:
        set_language(language)
        d = ContourOptionsDialog(
            settings or ContourSettings(vmin=0, vmax=10, intervals=5,
                                        palette="Viridis", field="f"),
            (_FIELD,), values, presets)
        try:
            yield d
        finally:
            if shiboken6.isValid(d):
                shiboken6.delete(d)
    finally:
        set_language(before)


def _choose(combo, data):
    combo.setCurrentIndex(combo.findData(data))


def _accepted(d):
    d._accept()
    return d.settings


class TestTheSizeInTheDialog:
    def test_the_size_moves_the_settings_and_the_drawing(self):
        with _dialog() as d:
            _choose(d.cbo_by, "size")
            assert d.sp_size.isEnabled() and not d.sp_int.isEnabled()
            assert d.sp_int.toolTip()
            # it starts where the number was: nothing moves
            assert d.sp_size.value() == 2 and d._collect().intervals == 5
            before = d.preview._settings.band_colours()
            d.sp_size.setValue(4)
            assert d.sp_int.value() == 3
            assert d.lbl_scale.text() == "3 intervals; the scale ends at 12."
            assert d.preview._settings.band_colours() != before
            s = _accepted(d)
            assert (s.interval_size, s.intervals, s.vmax) == (4, 3, 12)
        with _dialog(s) as d:
            assert d.cbo_by.currentData() == "size"
            assert _accepted(d) == s

    def test_back_to_the_number(self):
        with _dialog() as d:
            _choose(d.cbo_by, "size")
            d.sp_size.setValue(0.01)
            assert d.sp_int.value() == 250
            assert "0.04" in d.lbl_scale.text()
            _choose(d.cbo_by, "number")
            assert (d.sp_int.value(), d.sp_int.maximum()) == (5, 40)
            assert d.lbl_scale.text() == "" and d.sp_size.toolTip()
            s = _accepted(d)
            assert (s.interval_size, s.intervals, s.vmax) == (0, 5, 10)

    def test_the_first_size_never_gives_more_intervals(self):
        for vmax, n in ((10, 3), (0.007, 7), (43700, 8), (1, 6)):
            with _dialog(ContourSettings(vmin=0, vmax=vmax,
                                         intervals=n)) as d:
                _choose(d.cbo_by, "size")
                assert d._collect().intervals <= n, (vmax, n)

    def test_an_automatic_range_follows_the_size(self):
        s = ContourSettings.automatic("f")
        with _dialog(s, values=[0.0, 437.0]) as d:
            _choose(d.cbo_by, "size")
            d.sp_size.setValue(50)
            assert (d.sp_max.value(), d.sp_int.value()) == (450, 9)
            d.sp_size.setValue(100)
            assert (d.sp_max.value(), d.sp_int.value()) == (500, 5)
            _choose(d.cbo_by, "number")
            assert d.sp_max.value() == 437

    def test_an_automatic_range_with_no_results_here(self):
        with _dialog(ContourSettings.automatic("f")) as d:
            _choose(d.cbo_by, "size")
            assert d.sp_int.text() == "From the results"
            assert "follow" in d.lbl_scale.text()
            d.chk_auto.setChecked(False)
            assert d.sp_int.text() == str(d._collect().intervals)

    def test_a_preset_and_the_defaults_go_back_to_the_number(self):
        with _dialog(presets=(RangePreset("p", 0, 6, 24),)) as d:
            _choose(d.cbo_by, "size")
            d.preset_buttons[0].click()
            s = d._collect()
            assert (s.interval_size, s.intervals, s.vmax) == (0, 24, 6)
            _choose(d.cbo_by, "size")
            d._defaults()
            assert d._collect().interval_size == 0
            assert d._collect().intervals == 8

    def test_the_defaults_of_a_field_by_size(self):
        import shiboken6
        from ogr_ui.dialogs.contour_options_dialog import ContourOptionsDialog
        _app()
        start = ContourSettings(vmin=0, vmax=10, interval_size=2.5,
                                palette=CUSTOM_PALETTE, table_colours=RGB)
        field = ContourField("g", "g", start)
        d = ContourOptionsDialog(field.defaults(), (field,))
        try:
            _choose(d.cbo_by, "number")
            _choose(d.cbo_palette, "Magma")
            d.table._remove()
            d._defaults()
            assert d._collect() == field.defaults()
        finally:
            shiboken6.delete(d)


class TestTheTableInTheDialog:
    def test_off_until_it_is_chosen(self):
        with _dialog() as d:
            assert not d.table.isEnabled() and d.table.toolTip()
            _choose(d.cbo_palette, CUSTOM_PALETTE)
            assert d.table.isEnabled() and not d.table.toolTip()

    def test_it_starts_as_the_palette_there_was(self):
        for name, n in (("Viridis", 5), (DEFAULT_PALETTE, 24)):
            with _dialog(ContourSettings(palette=name, intervals=n)) as d:
                before = d._collect().band_colours()
                _choose(d.cbo_palette, CUSTOM_PALETTE)
                assert d._collect().band_colours() == before, name
        with _dialog(ContourSettings(palette="Batlow")) as d:
            _choose(d.cbo_palette, CUSTOM_PALETTE)
            colours = d.table.colours()
            assert len(colours) == 11
            assert (colours[0], colours[-1]) == (PALETTES["Batlow"][0],
                                                 PALETTES["Batlow"][-1])

    def test_every_control_moves_the_settings(self):
        with _dialog(_table()) as d:
            t = d.table
            seen = [_accepted(d)]

            def moved(change, *names):
                change()
                now = _accepted(d)
                assert [n for n in ("table_name", "table_mode",
                                    "table_colours")
                        if getattr(now, n) != getattr(seen[-1], n)] == \
                    list(names)
                if names != ("table_name",):
                    assert now.band_colours() != seen[-1].band_colours()
                    assert d.preview._settings == now
                seen.append(now)

            moved(lambda: t.ed_name.setText(" Mine "), "table_name")
            assert seen[-1].table_name == "Mine"
            assert d.cbo_palette.currentText() == "Mine"
            t.ed_name.setText("")
            assert d.cbo_palette.currentText() == "Custom table"
            t.ed_name.setText("Mine")
            moved(lambda: _choose(t.cbo_use, "bands"), "table_mode")
            t.list.setCurrentRow(0)
            moved(t.btn_down.click, "table_colours")
            assert seen[-1].table_colours == (RGB[1], RGB[0], RGB[2])
            moved(t.btn_up.click, "table_colours")
            assert seen[-1].table_colours == RGB
            moved(t.btn_add.click, "table_colours")
            assert seen[-1].table_colours == (RGB[0],) + RGB
            moved(t.btn_remove.click, "table_colours")
            assert seen[-1].table_colours == RGB
            moved(lambda: t.list.item(1).setText("ABCDEF"), "table_colours")
            assert seen[-1].table_colours == (RGB[0], "#abcdef", RGB[2])

    def test_a_colour_picked(self):
        from PySide6.QtGui import QColor
        from PySide6.QtWidgets import QColorDialog
        with _dialog(_table()) as d:
            d.table.list.setCurrentRow(2)
            d.table.btn_pick.click()
            picker = d.table.findChild(QColorDialog)
            assert picker.currentColor().name() == RGB[2]
            picker.colorSelected.emit(QColor("#123456"))
            picker.close()
            assert _accepted(d).table_colours == RGB[:2] + ("#123456",)

    def test_a_colour_badly_written_does_not_go_in(self):
        with _dialog(_table()) as d:
            for bad in ("red", "#12", "", "#12345g"):
                d.table.list.item(0).setText(bad)
                assert d.table.list.item(0).text() == RGB[0]
                assert "#rrggbb" in d.table.lbl_note.text()
            assert _accepted(d).table_colours == RGB
            d.table.list.item(0).setText("#111111")
            assert "#rrggbb" not in d.table.lbl_note.text()

    def test_the_fewest_and_the_most(self):
        with _dialog(_table(table_colours=RGB[:2])) as d:
            assert not d.table.btn_remove.isEnabled()
            assert d.table.btn_remove.toolTip()
        with _dialog(_table(table_colours=RGB[:1] * 256)) as d:
            assert not d.table.btn_add.isEnabled()
            assert d.table.btn_add.toolTip()

    def test_it_says_when_the_colours_are_not_as_many(self):
        with _dialog(_table("bands")) as d:
            assert d.table.lbl_note.text() == ""
            d.sp_int.setValue(5)
            assert "repeated" in d.table.lbl_note.text()
            d.sp_int.setValue(2)
            assert "not used" in d.table.lbl_note.text()
            _choose(d.table.cbo_use, "interpolated")
            assert d.table.lbl_note.text() == ""

    def test_a_gradient_always_blends(self):
        with _dialog(_table("bands")) as d:
            _choose(d.cbo_mode, ContourMode.SMOOTH)
            assert not d.table.cbo_use.isEnabled()
            assert d.table.cbo_use.toolTip()
            assert _accepted(d).table_mode == "bands"

    def test_the_defaults_do_not_delete_it(self):
        with _dialog(_table()) as d:
            d._defaults()
            s = _accepted(d)
            assert s.palette == "Viridis" and s.table_colours == RGB

    def test_opened_and_accepted_it_is_the_same(self):
        for s in (_table("bands", table_name="Mine", field="f"),
                  _table(palette="Magma", field="f")):
            with _dialog(s) as d:
                assert _accepted(d) == s


class TestItFits:
    def test_in_both_languages(self):
        """1366 x 728, the room of the smallest screen the suite supports."""
        for language in ("en", "es"):
            with _dialog(_table("bands"), language=language,
                         presets=(RangePreset("0 to 6", 0, 6, 24),)) as d:
                need = d.minimumSizeHint().expandedTo(d.sizeHint())
                assert need.width() <= 1366 and need.height() <= 728, need
                if language == "es":
                    assert d.table.title() == "Tabla propia"
