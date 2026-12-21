# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.7 — the arrows of a numeric field, the chosen row of a list,
the active tab and the indicators that are off, seen in both themes
(spec 015).

OGR InfraBlock's R01-28, measured on Windows 11 with OGR GUI 0.2.5: the
arrows of ``QSpinBox`` were not drawn (``Fusion`` left a dot), the chosen
row of a list had 1.03 (dark) and 1.09 (light) against the list with
``windows11``, the active tab 1.24 and 1.27 against the next one, and the
indicators of the status bar that are off 4.04 and 4.08 on the bar, looking
as a disabled button. WCAG 2.1: 3:1 for a control or a state (1.4.11),
4.5:1 for a text (1.4.3).

The invariants:

* with the style of the suite on, the arrows are a triangle in the colour
  of the text, at 3:1 or more, and in the theme's ``disabled`` colour where
  the field cannot go or is disabled (RF-1, RF-2); without it, the control,
  ``Fusion`` leaves a dot;
* the chosen row carries a bar of 3 px at 3:1 or more against the list,
  once per row (RF-3);
* the active tab carries a line of 2 px at 3:1 or more against the next
  tab, and keeps its height (RF-4);
* an indicator that is off reads at 4.5:1 or more on the bar, with a border
  of its colour, and measures as one that is on (RF-5);
* the style is put on once and taken off again, and draws everything else
  as the style beneath (RF-6, RF-7).

Off screen the style is ``Fusion``; on Windows, a process of its own with
the ``windows`` platform measures ``windows11``, ``windowsvista``,
``Windows`` and ``Fusion`` (RF-1, RF-3, RF-4). The style, the sheet, the
palette and the scheme are put back (rule 5).

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication

_ROOT = Path(__file__).resolve().parent.parent

#: What is measured, the same here and in the process with the Windows
#: platform: device pixels, at the ratio of the screen.
_PROBES = r"""
from collections import Counter
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (QListWidget, QSpinBox, QStyle,
                               QStyleOptionSpinBox, QTableWidget,
                               QTableWidgetItem, QTabWidget, QWidget)


def contrast(one, other):
    def channel(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    def lum(c):
        return (0.2126 * channel(c.red()) + 0.7152 * channel(c.green())
                + 0.0722 * channel(c.blue()))
    hi, lo = sorted((lum(QColor(one)), lum(QColor(other))), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _shown(app, widget, w=None, h=None):
    widget.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    if w:
        widget.resize(w, h)
    widget.show()
    app.processEvents()


def _done(app, widget):
    widget.close()
    widget.deleteLater()
    app.processEvents()


class _Box(QSpinBox):
    def option(self):
        o = QStyleOptionSpinBox()
        self.initStyleOption(o)
        return o


def arrows(app, value=5, enabled=True):
    # [(pixels at 3:1 or more, colour farthest from the button, its
    # contrast, the colour of the text of the field)] for the up and the
    # down button, inside them (their border is not the arrow)
    box = _Box()
    box.setRange(0, 10)
    box.setValue(value)
    box.setEnabled(enabled)
    _shown(app, box, 120, 30)
    image = box.grab().toImage()
    k = image.devicePixelRatio()
    text = box.palette().color(QPalette.ColorGroup.Normal,
                               QPalette.ColorRole.Text).name()
    out = []
    for sub in (QStyle.SubControl.SC_SpinBoxUp,
                QStyle.SubControl.SC_SpinBoxDown):
        r = box.style().subControlRect(QStyle.ComplexControl.CC_SpinBox,
                                       box.option(), sub, box)
        r = r.adjusted(3, 3, -3, -3)
        pixels = [image.pixelColor(x, y)
                  for x in range(int(r.left() * k), int((r.right() + 1) * k))
                  for y in range(int(r.top() * k), int((r.bottom() + 1) * k))]
        back = QColor(Counter(c.name() for c in pixels).most_common(1)[0][0])
        far = max(pixels, key=lambda c: contrast(c, back))
        out.append([sum(1 for c in pixels if contrast(c, back) >= 3.0),
                    far.name(), round(contrast(far, back), 2), text])
    _done(app, box)
    return out


def _bar_and_list(image, k, rect, bottom):
    y = int(rect.center().y() * k)
    bar = image.pixelColor(int((rect.x() + 1.5) * k), y)
    fill = image.pixelColor(int((rect.right() - 6) * k), y)
    empty = image.pixelColor(int((rect.right() - 6) * k), int(bottom * k))
    return bar, fill, empty


def row(app):
    # the chosen row of a list: its bar, its fill and the list, and the
    # contrast of the bar with the list
    view = QListWidget()
    view.addItems(["one", "two", "three"])
    _shown(app, view, 200, 140)
    view.setCurrentRow(1)
    app.processEvents()
    image = view.viewport().grab().toImage()
    bar, fill, empty = _bar_and_list(image, image.devicePixelRatio(),
                                     view.visualItemRect(view.item(1)),
                                     view.viewport().height() - 4)
    _done(app, view)
    return [bar.name(), fill.name(), empty.name(),
            round(contrast(bar, empty), 2)]


def table_row(app):
    # a chosen row of a table: the bar in its first cell, and the colour at
    # the same place of its second cell, against the fill
    view = QTableWidget(3, 2)
    for r in range(3):
        for c in range(2):
            view.setItem(r, c, QTableWidgetItem(f"{r}{c}"))
    view.verticalHeader().hide()
    _shown(app, view, 260, 160)
    view.selectRow(1)
    app.processEvents()
    image = view.viewport().grab().toImage()
    k = image.devicePixelRatio()
    first = view.visualRect(view.model().index(1, 0))
    second = view.visualRect(view.model().index(1, 1))
    bar, fill, _ = _bar_and_list(image, k, first, first.bottom())
    other, fill2, _ = _bar_and_list(image, k, second, second.bottom())
    _done(app, view)
    return [round(contrast(bar, fill), 2), round(contrast(other, fill2), 2)]


def tab(app):
    # the heights of the active tab and of the next one, the colour of the
    # top line of each, and the next tab's background, in its padding (its
    # text is antialiased, in colour on some platforms)
    tabs = QTabWidget()
    tabs.addTab(QWidget(), "First")
    tabs.addTab(QWidget(), "Second")
    _shown(app, tabs, 300, 160)
    bar = tabs.tabBar()
    image = bar.grab().toImage()
    k = image.devicePixelRatio()
    one, two = bar.tabRect(0), bar.tabRect(1)
    top = image.pixelColor(int(one.center().x() * k), int(one.top() * k))
    top2 = image.pixelColor(int(two.center().x() * k), int(two.top() * k))
    back2 = image.pixelColor(int((two.left() + 4) * k),
                             int(two.center().y() * k))
    out = [one.height(), two.height(), top.name(), top2.name(), back2.name(),
           round(contrast(top, back2), 2)]
    _done(app, tabs)
    return out
"""


def _probes() -> dict:
    space: dict = {}
    exec(_PROBES, space)  # noqa: S102 -- this file's own code
    return space


def _app():
    return QApplication.instance() or QApplication([])


@contextlib.contextmanager
def _theme(name, styled=True):
    """``name`` applied, with the style of the suite on when ``styled``;
    the style, the sheet, the palette and the scheme put back."""
    from ogr_ui.resources import icons
    from ogr_ui.themes import (apply_theme, forget_color_scheme,
                               install_style, remove_style)
    app = _app()
    sheet, palette = app.styleSheet(), QPalette(app.palette())
    try:
        apply_theme(app, name)
        if styled:
            install_style(app)
        yield app
    finally:
        remove_style(app)
        forget_color_scheme(app)
        app.setStyleSheet(sheet)
        app.setPalette(palette)
        icons.reset_cache()


def _rule(qss, selector, prop):
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", qss)
    assert m, selector
    found = re.search(prop + r":\s*([^;]+);", m.group(1))
    return found.group(1).strip() if found else None


# ======================================================================
class TestPuttingItOn:
    def test_once_and_off_again(self):
        """RF-6: a second call puts no second style on; taking it off gives
        back the style that was beneath."""
        from ogr_ui.themes import install_style, remove_style
        from ogr_ui.themes.suite_style import SuiteStyle, installed
        app = _app()
        before = app.style().name()
        palette = QPalette(app.palette())
        try:
            assert not installed(app)
            install_style(app)
            first = app.style()
            install_style(app)
            assert app.style() is first
            assert isinstance(first, SuiteStyle)
            assert not isinstance(first.baseStyle(), SuiteStyle)
            assert first.baseStyle().name() == before
            assert installed(app)
        finally:
            remove_style(app)
            app.setPalette(palette)
        assert not installed(app)
        assert app.style().name() == before
        assert not isinstance(app.style(), SuiteStyle)
        remove_style(app)  # off already: nothing

    def test_under_a_sheet_it_finds_the_style_beneath(self):
        """With a sheet ``app.style()`` has no name: the one beneath is
        read with the sheet off for a moment, and the sheet comes back."""
        app = _app()
        before = app.style().name()
        with _theme("dark") as app:
            from ogr_ui.themes import THEMES
            from ogr_ui.themes.suite_style import _BASE, installed
            assert installed(app)
            assert app.property(_BASE) == before
            assert app.styleSheet() == THEMES["dark"]
        assert app.style().name() == before

    def test_everything_else_is_drawn_as_beneath(self):
        """RF-7: a button, a check box and a line edit, pixel for pixel."""
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import (QCheckBox, QLineEdit, QPushButton,
                                       QVBoxLayout, QWidget)

        def picture(app):
            holder = QWidget()
            holder.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
            lay = QVBoxLayout(holder)
            lay.addWidget(QPushButton("Apply"))
            box = QCheckBox("Reverse colours")
            box.setChecked(True)
            lay.addWidget(box)
            lay.addWidget(QLineEdit("12.5"))
            holder.resize(220, 120)
            holder.show()
            app.processEvents()
            image = holder.grab().toImage()
            holder.close()
            holder.deleteLater()
            app.processEvents()
            return image

        for name in ("light", "dark"):
            with _theme(name, styled=False) as app:
                plain = picture(app)
            with _theme(name) as app:
                styled = picture(app)
            assert plain == styled, name


class TestTheArrows:
    def test_both_drawn_at_3_to_1_in_both_themes(self):
        """RF-1: a triangle in the colour of the text, at 3:1 or more with
        its button; the control, without the style: Fusion's dot."""
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name, styled=False) as app:
                plain = probes["arrows"](app)
            with _theme(name) as app:
                styled = probes["arrows"](app)
            for count, far, ratio, text in styled:
                assert count >= 8, (name, styled)
                assert ratio >= 3.0, (name, styled)
                assert far == text, (name, styled)
            # the control, where it was measured: Fusion with the font of
            # Linux and Windows. On macOS its larger font gives a larger
            # button, and Fusion's dot grows with it (9 pixels in the CI)
            if app.style().name().lower() == "fusion" \
                    and sys.platform != "darwin":
                assert max(c for c, _f, _r, _t in plain) < 8, (name, plain)

    def test_grey_where_the_field_cannot_go(self):
        """RF-2: at its maximum the up arrow is in the theme's disabled
        colour, the down one is not; a disabled field, both."""
        from ogr_ui.themes import theme_color
        probes = _probes()
        for name in ("light", "dark"):
            grey = theme_color("disabled", name)
            with _theme(name) as app:
                up, down = probes["arrows"](app, value=10)
                assert up[1] == grey and up[0] > 0, (name, up)
                assert down[1] != grey, (name, down)
                up, down = probes["arrows"](app, enabled=False)
                assert up[1] == grey and down[1] == grey, (name, up, down)


class TestTheChosenRow:
    def test_a_bar_at_3_to_1_against_the_list(self):
        """RF-3, and the control: without the style, under 3."""
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name, styled=False) as app:
                plain = probes["row"](app)
            with _theme(name) as app:
                styled = probes["row"](app)
            assert styled[3] >= 3.0, (name, styled)
            assert plain[3] < 3.0, (name, plain)

    def test_its_mark_is_the_theme_s(self):
        from PySide6.QtGui import QColor
        from ogr_ui.themes import theme_color
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name) as app:
                bar = probes["row"](app)[0]
            mark = QColor(theme_color("selection_mark", name))
            got = QColor(bar)
            # Fusion lays a faint frame over the row: close, not equal
            assert max(abs(got.red() - mark.red()),
                       abs(got.green() - mark.green()),
                       abs(got.blue() - mark.blue())) <= 40, (name, bar)

    def test_one_bar_per_row_of_a_table(self):
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name) as app:
                first, second = probes["table_row"](app)
            assert first >= 2.0, (name, first)   # the bar against the fill
            assert second < 1.2, (name, second)  # no bar in the second cell


class TestTheActiveTab:
    def test_its_mark_in_the_sheets(self):
        """RF-4: 3:1 or more against the next tab, and the padding gives
        back the pixel the border takes."""
        from ogr_ui.themes import THEMES
        contrast = _probes()["contrast"]
        for name, qss in THEMES.items():
            line = _rule(qss, "QTabBar::tab:selected", "border-top")
            colour = line.split()[-1]
            assert line.startswith("2px solid"), (name, line)
            assert _rule(qss, "QTabBar::tab:selected", "padding-top") == \
                "4px", name
            assert "padding: 5px 14px" in re.search(
                r"QTabBar::tab\s*\{([^}]*)\}", qss).group(1), name
            nxt = _rule(qss, "QTabBar::tab", "background")
            assert contrast(colour, nxt) >= 3.0, (name, colour, nxt)

    def test_drawn_and_as_high_as_the_next(self):
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name, styled=False) as app:
                h1, h2, top, top2, back2, ratio = probes["tab"](app)
            assert h1 == h2, (name, h1, h2)
            assert ratio >= 3.0, (name, top, back2, ratio)
            assert top != top2, name


class TestAnIndicatorThatIsOff:
    def test_it_reads_at_4_5_to_1_on_the_bar(self):
        """RF-5: ``toggle_off`` against the bar of each theme."""
        from ogr_ui.themes import THEMES, theme_color
        contrast = _probes()["contrast"]
        for name, qss in THEMES.items():
            bar = _rule(qss, "QStatusBar", "background-color")
            off = theme_color("toggle_off", name)
            assert contrast(off, bar) >= 4.5, (name, off, bar)

    def test_with_a_border_and_as_large_as_one_that_is_on(self):
        from ogr_ui.themes import theme_color
        from ogr_ui.widgets.status_bar import _ToggleLabel
        for name in ("light", "dark"):
            with _theme(name, styled=False):
                off = _ToggleLabel("ORTHO", False)
                on = _ToggleLabel("ORTHO", True)
                try:
                    colour = theme_color("toggle_off")
                    assert f"color: {colour};" in off.styleSheet()
                    assert f"border: 1px solid {colour};" in \
                        off.styleSheet()
                    assert "border: 1px solid #b9d7f7;" in on.styleSheet()
                    # the same frame, said by the sheet of each (a label's
                    # size hint before it is shown does not follow its
                    # sheet, and after it depends on the fonts loaded):
                    # what differs is only the text, medium weight when on
                    for label in (off, on):
                        sheet = label.styleSheet()
                        assert "padding: 1px 7px;" in sheet, (name, sheet)
                        assert sheet.count("border: 1px solid") == 1, sheet
                    # not the look of a disabled entry
                    assert colour != theme_color("disabled")
                finally:
                    off.deleteLater()
                    on.deleteLater()


# ======================================================================
#: The probes in a process of their own with the Windows platform, for each
#: style it has of the four, in both themes, with the style of the suite and
#: without (the control).
_MEASURE = _PROBES + r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from PySide6.QtWidgets import QApplication, QStyleFactory
app = QApplication([])
from ogr_ui import themes
out = {}
keys = {k.lower(): k for k in QStyleFactory.keys()}
for wanted in ("windows11", "windowsvista", "windows", "fusion"):
    if wanted not in keys:
        continue
    app.setStyle(QStyleFactory.create(keys[wanted]))
    for name in ("light", "dark"):
        for styled in (False, True):
            themes.apply_theme(app, name)
            if styled:
                themes.install_style(app)
            out[f"{wanted} {name} {'suite' if styled else 'plain'}"] = {
                "arrows": arrows(app), "max": arrows(app, value=10),
                "row": row(app), "tab": tab(app)}
            themes.remove_style(app)
    app.setStyleSheet("")
print(json.dumps(out))
"""


class TestOnWindows:
    """RF-1, RF-3, RF-4 where InfraBlock measured: the Windows platform and
    its styles. Elsewhere there is nothing more to measure."""

    @staticmethod
    def _measure() -> dict | None:
        if sys.platform != "win32":
            print("    (not Windows: measured off screen with Fusion only)")
            return None
        env = dict(os.environ, QT_QPA_PLATFORM="windows")
        with tempfile.TemporaryDirectory() as tmp:
            env["OGR_SETTINGS_DIR"] = tmp
            done = subprocess.run(
                [sys.executable, "-c", _MEASURE, str(_ROOT)],
                capture_output=True, text=True, env=env, timeout=240,
                cwd=str(_ROOT))
        if done.returncode != 0 and "platform plugin" in done.stderr:
            print("    (the windows platform does not start here)")
            return None
        assert done.returncode == 0, done.stderr[-2000:]
        return json.loads(done.stdout.strip().splitlines()[-1])

    def test_every_style_in_both_themes(self):
        from ogr_ui.themes import theme_color
        out = self._measure()
        if out is None:
            return
        styles = sorted({key.split()[0] for key in out})
        print(f"    (styles measured: {', '.join(styles)})")
        for key, got in out.items():
            style, name, kind = key.split()
            h1, h2, _top, _top2, _back2, tab_ratio = got["tab"]
            assert h1 == h2 and tab_ratio >= 3.0, (key, got["tab"])
            if kind == "plain":
                continue
            for count, _far, ratio, _text in got["arrows"]:
                assert count >= 8 and ratio >= 3.0, (key, got["arrows"])
            up, down = got["max"]
            assert up[1] == theme_color("disabled", name), (key, up)
            assert got["row"][3] >= 3.0, (key, got["row"])
        # the control: windows11 paints the chosen row in its own grey
        if "windows11" in styles:
            for name in ("light", "dark"):
                assert out[f"windows11 {name} plain"]["row"][3] < 3.0, name
