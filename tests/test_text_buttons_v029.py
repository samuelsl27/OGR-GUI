# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.9 (spec 017): a button of text looks like a button.

OGR InfraBlock's R01-11: the sheets of the themes gave every ``QToolButton``
a transparent border, right for a tool bar; out of one, «Copy» or «Assign
property to selected rows:» read as labels (1.0:1 with their background).
Now a button with text out of a tool bar has a border at 3:1 or more (WCAG
2.1, 1.4.11), and the others stay as they were.

Everything is measured on the picture of the button. Off screen the style is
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
from PySide6.QtGui import QAction, QColor, QIcon, QPixmap
from PySide6.QtWidgets import (QCalendarWidget, QDialog, QLineEdit,
                               QTabWidget, QToolBar, QToolButton, QVBoxLayout,
                               QWidget)

TEXT_ONLY = Qt.ToolButtonStyle.ToolButtonTextOnly
BESIDE = Qt.ToolButtonStyle.ToolButtonTextBesideIcon


def contrast(one, other):
    def channel(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    def lum(c):
        return (0.2126 * channel(c.red()) + 0.7152 * channel(c.green())
                + 0.0722 * channel(c.blue()))
    hi, lo = sorted((lum(QColor(one)), lum(QColor(other))), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def an_icon():
    pixmap = QPixmap(16, 16)
    pixmap.fill(QColor("#cc3311"))
    return QIcon(pixmap)


def a_button(text=None, style=None, icon=False, action=False):
    button = QToolButton()
    if action:
        button.setDefaultAction(QAction(text, button))
    elif text is not None:
        button.setText(text)
    if icon:
        button.setIcon(an_icon())
    if style is not None:
        button.setToolButtonStyle(style)
    return button


def the_framed():
    # name -> a button of text out of a tool bar, in every state
    out = {"text only": a_button("Copy", TEXT_ONLY),
           "of an action": a_button("Paste", TEXT_ONLY, action=True),
           # Qt makes it «icon only», and with no icon it shows its text
           "no style said": a_button("Defaults"),
           "beside an icon": a_button("Next", BESIDE, icon=True),
           "disabled": a_button("Delete", TEXT_ONLY),
           "under the mouse": a_button("Assign", TEXT_ONLY),
           "pressed": a_button("Append", TEXT_ONLY),
           "checked": a_button("Bars", TEXT_ONLY)}
    out["disabled"].setEnabled(False)
    out["under the mouse"].setAttribute(Qt.WidgetAttribute.WA_UnderMouse)
    out["pressed"].setDown(True)
    out["checked"].setCheckable(True)
    out["checked"].setChecked(True)
    return out


def the_plain(parent):
    # name -> what has to stay as it was, laid out in ``parent``
    lay = parent.layout()
    bar = QToolBar()
    lay.addWidget(bar)
    action = bar.addAction(an_icon(), "Zoom")
    inside = a_button("In the bar", TEXT_ONLY)
    bar.addWidget(inside)
    over = a_button("Over", TEXT_ONLY)
    over.setAttribute(Qt.WidgetAttribute.WA_UnderMouse)
    bar.addWidget(over)
    on = a_button("On", TEXT_ONLY)
    on.setCheckable(True)
    on.setChecked(True)
    bar.addWidget(on)
    raised = a_button("Fold", TEXT_ONLY)
    raised.setAutoRaise(True)
    raised_over = a_button("Unfold", TEXT_ONLY)
    raised_over.setAutoRaise(True)
    raised_over.setAttribute(Qt.WidgetAttribute.WA_UnderMouse)
    out = {"action of a bar": bar.widgetForAction(action),
           "text in a bar": inside, "in a bar, under the mouse": over,
           "in a bar, checked": on,
           "autoRaise": raised, "autoRaise, under the mouse": raised_over,
           "icon, no text": a_button(icon=True),
           "icon, empty text": a_button("", icon=True)}
    for name in ("autoRaise", "autoRaise, under the mouse", "icon, no text",
                 "icon, empty text"):
        lay.addWidget(out[name])
    field = QLineEdit("12.5")
    field.setClearButtonEnabled(True)
    field.addAction(QAction(an_icon(), "Look", field),
                    QLineEdit.ActionPosition.TrailingPosition)
    tabs = QTabWidget()
    for i in range(12):
        tabs.addTab(QWidget(), "A long tab %d" % i)
    tabs.setFixedWidth(240)
    out["a field"], out["tabs"] = field, tabs
    out["a calendar"] = QCalendarWidget()
    for name in ("a field", "tabs", "a calendar"):
        lay.addWidget(out[name])
    return out


def shown(app, make):
    dialog = QDialog()
    dialog.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    lay = QVBoxLayout(dialog)
    widgets = make(dialog) if make is the_plain else make()
    for widget in widgets.values():
        if make is the_framed:
            lay.addWidget(widget)
    dialog.show()
    app.processEvents()
    return dialog, widgets


def done(app, dialog):
    dialog.close()
    dialog.deleteLater()
    app.processEvents()


def border(button):
    # the contrast of the border at its left, half way down, with what is
    # just outside the button, and its colour
    image = button.window().grab().toImage()
    k = image.devicePixelRatio()
    at = button.mapTo(button.window(), QPoint(0, 0))
    y = int((at.y() + button.height() / 2) * k)
    out = image.pixelColor(int((at.x() - 2) * k), y)
    # inside the margin of 1 px of the sheet
    line = [image.pixelColor(x, y)
            for x in range(int(at.x() * k), int((at.x() + 2) * k) + 1)]
    best = max(line, key=lambda c: contrast(c, out))
    return round(contrast(best, out), 2), best.name()


def framed(app):
    dialog, buttons = shown(app, the_framed)
    out = {name: border(b) for name, b in buttons.items()}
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


#: The states whose border is the mark of the theme, not its plain border.
_MARKED = ("under the mouse", "pressed", "checked")


# ======================================================================
class TestAButtonOfText:
    def test_its_border_is_seen_in_every_state(self):
        """RF-1, RF-3: 3:1 or more, in both themes; also where the button
        does not say its style, and disabled."""
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name) as app:
                out = probes["framed"](app)
            assert len(out) == 8
            low = {k: v for k, v in out.items() if v[0] < 3.0}
            assert low == {}, (name, low)

    def test_the_colours_are_roles_of_the_theme(self):
        """RF-3, RF-6."""
        from ogr_ui.themes import theme_color
        probes = _probes()
        for name in ("light", "dark"):
            with _theme(name) as app:
                out = probes["framed"](app)
            for state, (_ratio, colour) in out.items():
                role = "selection_mark" if state in _MARKED else \
                    "button_border"
                assert colour == theme_color(role, name), (name, state)

    def test_it_follows_the_theme(self):
        """RF-4: the same button, shown, when the theme changes."""
        from ogr_ui.themes import apply_theme, theme_color
        probes = _probes()
        with _theme("light") as app:
            dialog, buttons = probes["shown"](app, probes["the_framed"])
            for name in ("light", "dark", "light"):
                apply_theme(app, name)
                app.processEvents()
                assert (probes["border"](buttons["text only"])[1]
                        == theme_color("button_border", name))
            probes["done"](app, dialog)

    def test_a_text_that_comes_later_needs_a_polish(self):
        """The limit the spec says: Qt reads the text when it polishes the
        button; and what to call."""
        probes = _probes()
        with _theme("light") as app:
            dialog, buttons = probes["shown"](
                app, lambda: {"late": probes["a_button"]("")})
            late = buttons["late"]
            dialog.layout().addWidget(late)
            late.show()
            app.processEvents()
            late.setText("Late")
            late.style().polish(late)
            app.processEvents()
            assert probes["border"](late)[0] >= 3.0
            probes["done"](app, dialog)


class TestWhatDoesNotChange:
    def _pictures(self, app, probes, make):
        dialog, widgets = probes["shown"](app, make)
        app.processEvents()
        out = {k: (w.size(), w.sizeHint(), w.grab().toImage())
               for k, w in widgets.items()}
        probes["done"](app, dialog)
        return out

    def test_the_other_buttons_pixel_for_pixel(self):
        """RF-2: a tool bar, ``autoRaise``, no text, and those Qt puts in a
        field, in tabs and in a calendar, as with the sheet of 0.2.8."""
        from ogr_ui import themes
        probes = _probes()
        for name, before in (("light", themes._LIGHT),
                             ("dark", themes._DARK)):
            with _theme(name) as app:
                new = self._pictures(app, probes, probes["the_plain"])
                app.setStyleSheet(before)
                old = self._pictures(app, probes, probes["the_plain"])
            assert len(new) == 11
            for what, (size, hint, picture) in new.items():
                assert size == old[what][0], (name, what)
                assert hint == old[what][1], (name, what)
                assert picture == old[what][2], (name, what)

    def test_no_button_changes_its_size(self):
        """RF-5; and the control: their pictures do change."""
        from ogr_ui import themes
        probes = _probes()
        for name, before in (("light", themes._LIGHT),
                             ("dark", themes._DARK)):
            with _theme(name) as app:
                new = self._pictures(app, probes, probes["the_framed"])
                app.setStyleSheet(before)
                old = self._pictures(app, probes, probes["the_framed"])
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
        out[wanted + " " + theme] = framed(app)
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(out, f)
"""


class TestOnWindows:
    def test_every_style_of_windows(self):
        """RF-1, RF-3, with the platform the programs run on."""
        if sys.platform != "win32":
            return
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "probe_buttons.py"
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
        low = {(style, state): v for style, states in out.items()
               for state, v in states.items() if v[0] < 3.0}
        assert low == {}, low
