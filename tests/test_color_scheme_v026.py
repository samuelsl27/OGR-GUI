# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
v0.2.6 (spec 013) — the theme tells Qt its colour scheme.

WHAT INVARIANT THIS PROTECTS. The Windows 11 style of Qt (``windows11``)
draws the box of a check box and of an option button by the colour scheme
Qt believes the system has, not by the palette. ``apply_theme`` put the
palette and the sheet of the theme and left the scheme to the system: with
Windows light and the dark theme, the box of an unticked check box had a
contrast of 1.33 with its background (OGR SupraBlock's R01-23; WCAG 2.1,
1.4.11, asks 3 of a control). Now the theme tells the scheme first, before
the light palette is kept, so that palette is the light one also on a dark
Windows.

Off screen there is no scheme (Qt keeps ``Unknown``) and no ``windows11``
style: what the theme tells is checked with a stand-in, and the contrast is
measured on Windows in a process of its own with the ``windows`` platform.
The scheme, the sheet and the palette are put back (rule 5).
"""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication

_ROOT = Path(__file__).resolve().parent.parent


def _app():
    return QApplication.instance() or QApplication([])


@contextlib.contextmanager
def _put_back():
    from ogr_ui.resources import icons
    from ogr_ui.themes import forget_color_scheme
    app = _app()
    sheet, palette = app.styleSheet(), QPalette(app.palette())
    try:
        yield app
    finally:
        forget_color_scheme(app)
        app.setStyleSheet(sheet)
        app.setPalette(palette)
        icons.reset_cache()


class _Hints:
    """Stands in for ``app.styleHints()`` and keeps what it was told."""

    def __init__(self, told: list, with_scheme: bool = True):
        self.told = told
        if with_scheme:
            self.setColorScheme = lambda scheme: told.append(scheme)
            self.unsetColorScheme = lambda: told.append("unset")


class _App:
    def __init__(self, hints):
        self.hints = hints

    def styleHints(self):  # noqa: N802
        return self.hints


# ======================================================================
class TestTheSchemeOfTheTheme:

    def test_each_theme_tells_its_scheme(self):
        """RF-1: dark for the dark theme, light for any other name."""
        from ogr_ui.themes import _tell_scheme
        told = []
        app = _App(_Hints(told))
        for name in ("dark", "light", "sepia", "dark"):
            _tell_scheme(app, name)
        assert told == [Qt.ColorScheme.Dark, Qt.ColorScheme.Light,
                        Qt.ColorScheme.Light, Qt.ColorScheme.Dark]

    def test_it_is_told_before_the_light_palette_is_kept(self):
        """RF-1, RF-2: the scheme first, then the palette kept and set."""
        from ogr_ui import themes
        order = []
        real_tell, real_kept = themes._tell_scheme, themes._ORIGINAL_PALETTE

        def tell(app, name):
            order.append(("scheme", name,
                          themes._ORIGINAL_PALETTE is None))
            real_tell(app, name)

        with _put_back() as app:
            try:
                themes._tell_scheme = tell
                themes._ORIGINAL_PALETTE = None
                themes.apply_theme(app, "dark")
                themes.apply_theme(app, "nonsense")
            finally:
                themes._tell_scheme = real_tell
                themes._ORIGINAL_PALETTE = real_kept
        # before the first palette was kept, and with the name normalised
        assert order == [("scheme", "dark", True),
                         ("scheme", "light", False)]

    def test_a_qt_without_schemes_applies_the_theme_as_before(self):
        """RF-5, RF-6: no ``setColorScheme`` (Qt before 6.8), or a platform
        that ignores it (off screen): no failure."""
        from ogr_ui.themes import (THEMES, _tell_scheme, apply_theme,
                                   forget_color_scheme)
        told = []
        bare = _App(_Hints(told, with_scheme=False))
        _tell_scheme(bare, "dark")
        forget_color_scheme(bare)
        assert told == []
        with _put_back() as app:
            apply_theme(app, "dark")
            assert app.styleSheet() == THEMES["dark"]
            if app.platformName() == "offscreen":
                assert app.styleHints().colorScheme() == \
                    Qt.ColorScheme.Unknown

    def test_the_scheme_goes_back_to_the_system(self):
        """RF-7."""
        from ogr_ui.themes import forget_color_scheme
        told = []
        forget_color_scheme(_App(_Hints(told)))
        assert told == ["unset"]
        forget_color_scheme(None)  # no application: nothing
        with _put_back() as app:
            forget_color_scheme()  # the running one
            assert app is QApplication.instance()

    def test_the_palette_and_the_sheet_of_each_theme_are_as_they_were(self):
        """RF-4 (also ``test_themes_icons_v010``)."""
        from ogr_ui import themes
        with _put_back() as app:
            themes.apply_theme(app, "dark")
            assert app.styleSheet() == themes.THEMES["dark"]
            assert app.palette().color(QPalette.Window).name() == "#2b2b2b"
            themes.apply_theme(app, "light")
            assert app.styleSheet() == themes.THEMES["light"]
            kept = themes._ORIGINAL_PALETTE
            assert app.palette().color(QPalette.Window) == \
                kept.color(QPalette.Window)


#: Measured in a process of its own with the Windows platform: the box of
#: an unticked check box and option button against the background of the
#: control, in each theme, with the system light and with a dark system
#: (the scheme Dark told before any theme, as Windows in dark mode does);
#: the palette kept for the light theme; and the control, the dark palette
#: and sheet with the scheme of the system.
_MEASURE = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QApplication, QCheckBox, QRadioButton,
                               QVBoxLayout, QWidget)
app = QApplication([])
from ogr_ui import themes

def contrast(one, other):
    def channel(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    def lum(c):
        return (0.2126 * channel(c.red()) + 0.7152 * channel(c.green())
                + 0.0722 * channel(c.blue()))
    hi, lo = sorted((lum(one), lum(other)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

def box(kind):
    holder = QWidget()
    holder.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    widget = kind("Reverse colours")
    QVBoxLayout(holder).addWidget(widget)
    holder.show()
    app.processEvents()
    image = widget.grab().toImage()
    back = image.pixelColor(image.width() - 1, image.height() // 2)
    best = max(contrast(image.pixelColor(x, y), back)
               for x in range(min(20, image.width()))
               for y in range(image.height()))
    holder.close()
    return round(best, 2)

def both():
    return [box(QCheckBox), box(QRadioButton)]

out = {"style": app.style().name()}
system = sys.argv[2]
if system == "dark":
    app.styleHints().setColorScheme(Qt.ColorScheme.Dark)
themes.apply_theme(app, "light")
out["kept_light"] = themes._ORIGINAL_PALETTE.window().color().lightness()
out["light"] = both()
themes.apply_theme(app, "dark")
out["dark"] = both()
themes.apply_theme(app, "light")
out["light_again"] = both()
# the control: the dark palette and sheet over the scheme of a light system
themes.forget_color_scheme(app)
app.styleHints().setColorScheme(Qt.ColorScheme.Light)
app.setPalette(themes._dark_palette())
app.setStyleSheet(themes.THEMES["dark"])
out["control_dark"] = both()
print(json.dumps(out))
"""


class TestOnWindows:
    """RF-2, RF-3, where the defect is: the Windows platform and its
    ``windows11`` style. Elsewhere there is nothing to measure."""

    def _measure(self, system: str) -> dict | None:
        if sys.platform != "win32":
            print("    (not Windows: no windows11 style to measure)")
            return None
        env = dict(os.environ, QT_QPA_PLATFORM="windows")
        with tempfile.TemporaryDirectory() as tmp:
            env["OGR_SETTINGS_DIR"] = tmp
            done = subprocess.run(
                [sys.executable, "-c", _MEASURE, str(_ROOT), system],
                capture_output=True, text=True, env=env, timeout=120,
                cwd=str(_ROOT))
        if done.returncode != 0 and "platform plugin" in done.stderr:
            # a machine with no desktop (a service): the platform does not
            # start, and there is nothing to measure; said, not hidden
            print("    (the windows platform does not start here)")
            return None
        assert done.returncode == 0, done.stderr[-2000:]
        out = json.loads(done.stdout.strip().splitlines()[-1])
        if out["style"] != "windows11":
            print(f"    (style {out['style']}: it draws by the palette)")
            return None
        return out

    def test_a_check_box_reads_in_both_themes_on_a_light_system(self):
        out = self._measure("light")
        if out is None:
            return
        for theme in ("light", "dark", "light_again"):
            assert min(out[theme]) >= 3.0, out  # WCAG 2.1, 1.4.11
        assert max(out["control_dark"]) < 3.0, out  # the defect, without

    def test_and_on_a_dark_system_the_light_theme_is_light(self):
        out = self._measure("dark")
        if out is None:
            return
        assert out["kept_light"] > 200, out  # the light palette was kept
        for theme in ("light", "dark", "light_again"):
            assert min(out[theme]) >= 3.0, out
