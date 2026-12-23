# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.10 (spec 018): the border of a button and of a field is seen.

It was at 1.95:1 (light) and 1.90:1 (dark) with the window, and WCAG 2.1
(1.4.11) asks 3:1 of a control. Now it is that of a button of text (spec
017); the default button and the field with the focus have theirs in colours
that can still be told from it.

Everything is measured on the picture of the control, on a window and inside
the page of a tab, whose background is another. Off screen the style is
``Fusion``; on Windows, a process of its own measures ``windows11``,
``windowsvista``, ``Windows`` and ``Fusion``. The sheet, the palette and the
scheme are put back (rule 5).

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication

_ROOT = Path(__file__).resolve().parent.parent

#: What is measured, the same here and in the process with the Windows
#: platform.
_PROBES = r"""
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QComboBox, QDialog, QDoubleSpinBox, QLineEdit,
                               QPlainTextEdit, QPushButton, QSpinBox,
                               QTabWidget, QTextEdit, QVBoxLayout, QWidget)

FIELDS = (QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QPlainTextEdit,
          QTextEdit)


def contrast(one, other):
    def channel(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    def lum(c):
        return (0.2126 * channel(c.red()) + 0.7152 * channel(c.green())
                + 0.0722 * channel(c.blue()))
    hi, lo = sorted((lum(QColor(one)), lum(QColor(other))), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def controls():
    out = {}
    for name in ("button", "button disabled", "button under the mouse",
                 "button pressed", "button by default"):
        out[name] = QPushButton("Apply")
        out[name].setAutoDefault(False)
    out["button disabled"].setEnabled(False)
    out["button under the mouse"].setAttribute(
        Qt.WidgetAttribute.WA_UnderMouse)
    out["button pressed"].setDown(True)
    out["button by default"].setDefault(True)
    for kind in FIELDS:
        for state in ("", " disabled"):
            field = kind()
            if kind in (QPlainTextEdit, QTextEdit):
                field.setFixedHeight(40)
            if kind in (QSpinBox, QDoubleSpinBox):
                # no figure: «windowsvista» writes it where the fill is read
                field.setSpecialValueText(" ")
            field.setEnabled(not state)
            out[kind.__name__ + state] = field
    return out


def shown(app, make, in_a_tab=False):
    dialog = QDialog()
    if app.platformName() == "windows":
        dialog.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    where = dialog
    if in_a_tab:
        tabs, where = QTabWidget(), QWidget()
        tabs.addTab(where, "Page")
        QVBoxLayout(dialog).addWidget(tabs)
    lay = QVBoxLayout(where)
    widgets = make()
    for widget in widgets.values():
        lay.addWidget(widget)
    dialog.show()
    app.processEvents()
    return dialog, widgets


def done(app, dialog):
    dialog.close()
    dialog.deleteLater()
    app.processEvents()


def border(widget):
    # the colour of the border at its left, half way down; its contrast with
    # what is just outside and with the fill just inside
    image = widget.window().grab().toImage()
    k = image.devicePixelRatio()
    at = widget.mapTo(widget.window(), QPoint(0, 0))
    y = int((at.y() + widget.height() / 2) * k)
    out = image.pixelColor(int((at.x() - 2) * k), y)
    line = image.pixelColor(int(at.x() * k + k / 2), y)
    fill = image.pixelColor(int((at.x() + 3) * k), y)
    return [line.name(), round(contrast(line, out), 2),
            round(contrast(line, fill), 2)]


def measured(app, in_a_tab=False):
    dialog, widgets = shown(app, controls, in_a_tab)
    out = {name: border(w) for name, w in widgets.items()}
    done(app, dialog)
    return out
"""


def _probes() -> dict:
    space: dict = {}
    exec(_PROBES, space)  # noqa: S102 -- this file's own code
    return space


@contextlib.contextmanager
def _theme(name):
    from ogr_ui.resources import icons
    from ogr_ui.themes import apply_theme, forget_color_scheme
    app = QApplication.instance() or QApplication([])
    sheet, palette = app.styleSheet(), QPalette(app.palette())
    try:
        apply_theme(app, name)
        yield app
    finally:
        forget_color_scheme(app)
        app.setStyleSheet(sheet)
        app.setPalette(palette)
        icons.reset_cache()


#: The states whose fill changes to say the state: their border is measured
#: against the background only (RF-1).
_FILLED = ("button under the mouse", "button pressed")


def _low(out: dict) -> dict:
    return {k: v for k, v in out.items()
            if v[1] < 3.0 or (k not in _FILLED and v[2] < 3.0)}


#: The colours of 0.2.9, over the sheet of now.
_BEFORE = {
    "light": "QPushButton, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox,"
             "QPlainTextEdit, QTextEdit { border-color: #b0b0b0; }"
             "QPushButton:default, QLineEdit:focus, QSpinBox:focus,"
             "QDoubleSpinBox:focus, QComboBox:focus"
             "{ border-color: #4a90d9; }",
    "dark": "QPushButton, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox,"
            "QPlainTextEdit, QTextEdit { border-color: #555; }"
            "QPushButton:default, QLineEdit:focus, QSpinBox:focus,"
            "QDoubleSpinBox:focus, QComboBox:focus"
            "{ border-color: #6a85b0; }",
}


# ======================================================================
class TestTheBorder:
    def test_it_is_seen_on_a_window_and_in_a_tab(self):
        """RF-1, RF-2, RF-3."""
        probes = _probes()
        for name in ("light", "dark"):
            for in_a_tab in (False, True):
                with _theme(name) as app:
                    out = probes["measured"](app, in_a_tab)
                assert len(out) == 17
                assert _low(out) == {}, (name, in_a_tab, _low(out))

    def test_the_colours_are_roles_of_the_theme(self):
        """RF-6; and the button of text of spec 017 has the same border as
        any other (RF-1)."""
        from ogr_ui.themes import theme_color
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name) as app:
                out = probes["measured"](app)
            for what, (colour, _outside, _inside) in out.items():
                role = ("selection_mark" if what == "button by default" else
                        "button_border" if what.startswith("button") else
                        "field_border")
                assert colour == theme_color(role, name), (name, what)

    def test_the_default_button_is_not_as_the_others(self):
        """RF-3: another colour, and twice as wide."""
        from ogr_ui.themes import THEMES, theme_color
        for name, qss in THEMES.items():
            mark = theme_color("selection_mark", name)
            assert mark != theme_color("button_border", name)
            assert ("QPushButton:default { border: 2px solid %s; }" % mark
                    in qss), name

    def test_the_control(self):
        """With the colours of 0.2.9 the same measure is below 3:1."""
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name) as app:
                app.setStyleSheet(app.styleSheet() + _BEFORE[name])
                out = probes["measured"](app)
            assert out["button"][1] < 2.0 and out["QLineEdit"][1] < 2.0, out


class TestTheFocus:
    def test_a_field_with_the_focus(self):
        """RF-4: 3:1 or more, and as far from the plain border as before."""
        from PySide6.QtWidgets import (QComboBox, QDoubleSpinBox, QLineEdit,
                                       QSpinBox)
        from ogr_ui.themes import theme_color
        probes = _probes()
        before = {"light": probes["contrast"]("#b0b0b0", "#4a90d9"),
                  "dark": probes["contrast"]("#555555", "#6a85b0")}
        for name in ("light", "dark"):
            with _theme(name) as app:
                for kind in (QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox):
                    dialog, widgets = probes["shown"](
                        app, lambda k=kind: {"one": k(), "two": k()})
                    dialog.activateWindow()
                    widgets["two"].setFocus()
                    app.processEvents()
                    assert widgets["two"].hasFocus(), kind.__name__
                    plain = probes["border"](widgets["one"])
                    focus = probes["border"](widgets["two"])
                    probes["done"](app, dialog)
                    assert focus[0] == theme_color("focus_border", name)
                    assert min(focus[1:]) >= 3.0, (name, focus)
                    told = probes["contrast"](plain[0], focus[0])
                    assert told >= before[name], (name, told, before[name])


class TestNothingMoves:
    def test_every_size_is_the_same(self):
        """RF-5; and the control: the pictures do change."""
        probes = _probes()

        def pictures(app):
            dialog, widgets = probes["shown"](app, probes["controls"])
            out = {k: (w.size(), w.sizeHint(), w.grab().toImage())
                   for k, w in widgets.items()}
            probes["done"](app, dialog)
            return out

        for name in ("light", "dark"):
            with _theme(name) as app:
                new = pictures(app)
                app.setStyleSheet(app.styleSheet() + _BEFORE[name])
                old = pictures(app)
            for what, (size, hint, picture) in new.items():
                assert size == old[what][0], (name, what)
                assert hint == old[what][1], (name, what)
                assert picture != old[what][2], (name, what)


# ======================================================================
_CHILD = r"""
import json, sys
from PySide6.QtWidgets import QApplication, QStyleFactory
from ogr_ui.themes import apply_theme
%s
app = QApplication([])
out = {}
have = {k.lower(): k for k in QStyleFactory.keys()}
for wanted in ("windows11", "windowsvista", "windows", "fusion"):
    if wanted not in have:
        continue
    app.setStyleSheet("")
    app.setStyle(have[wanted])
    for theme in ("light", "dark"):
        apply_theme(app, theme)
        out[wanted + " " + theme] = measured(app)
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(out, f)
"""


class TestOnWindows:
    def test_every_style_of_windows(self):
        """RF-1, RF-2, RF-3, with the platform the programs run on."""
        if sys.platform != "win32":
            return
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "probe_borders.py"
            script.write_text(_CHILD % _PROBES, encoding="utf-8")
            result = Path(folder) / "out.json"
            env = dict(os.environ, QT_QPA_PLATFORM="windows",
                       PYTHONPATH=os.pathsep.join(
                           [str(_ROOT), os.environ.get("PYTHONPATH", "")]))
            run = subprocess.run([sys.executable, str(script), str(result)],
                                 env=env, capture_output=True, text=True,
                                 timeout=120, stdin=subprocess.DEVNULL)
            assert run.returncode == 0, run.stderr[-2000:]
            out = json.loads(result.read_text(encoding="utf-8"))
        assert "fusion light" in out and "fusion dark" in out, sorted(out)
        low = {style: _low(got) for style, got in out.items() if _low(got)}
        assert low == {}, low
