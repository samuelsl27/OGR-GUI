# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Where the window of a new project opens, and how big (0.2.4, spec 011).

Asked for by OGR SupraBlock (R01-15 of its review 01), which had it in
``ogr_suprablock/gui/window_places.py``, with a copy to OGR InfraBlock:
each program wrote its own ``resize(…)`` and remembered nothing, so the next
project of a maximized window came out small, and on a 4K screen the first
took a third of it.

Now the program places a project window before showing it::

    from ogr_ui import window_places
    window_places.place_project_window(window, used=last_used,
                                       preferences=prefs)
    window.show()
    ...
    window_places.remember_project_window(window, prefs)   # on closing

* with another project window open, ``used`` (the one used last, which
  the program knows: the piece keeps no order of activation), the new one
  takes its normal size and its state, maximized or full screen, and opens
  :data:`CASCADE` px down and right of it, or at the corner of the screen's
  available area if it would come out of it;
* with none open, the geometry and the state of the last one closed, in
  this session or an earlier one (``restoreGeometry``, which brings it back
  to a screen that exists);
* the first time of all, :data:`SCREEN_SHARE` of the available area,
  centred, when that is larger than ``base`` both ways; ``base`` otherwise.

The geometry is a preference of the program (``ogr_ui.user_prefs``), in
the folder the tests isolate (``OGR_SETTINGS_DIR``, rule 5); the key is
the one OGR SupraBlock used, so nothing its users saved is lost. Only
project windows: a program places its other windows itself.
"""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QPoint, QRect, QSize, Qt
from PySide6.QtGui import QCursor, QGuiApplication

#: The preference with the geometry of the last project window closed.
GEOMETRY_KEY = "main_window_geometry"
#: The size of a first window when the program gives none.
BASE_SIZE = QSize(1280, 800)
#: The part of the available area a first window takes on a large screen.
SCREEN_SHARE = 0.85
#: How far down and right a new window opens from the one used last.
CASCADE = 32


def _screen_of(widget):
    if widget is not None and widget.screen() is not None:
        return widget.screen()
    return (QGuiApplication.screenAt(QCursor.pos())
            or QGuiApplication.primaryScreen())


def cascaded(frame: QRect, available: QRect) -> QPoint:
    """Where the frame of a new window goes: :data:`CASCADE` down and right
    of ``frame``, the frame of the window it follows, if that stays inside
    ``available``; the top left corner of ``available`` otherwise."""
    moved = frame.translated(CASCADE, CASCADE)
    if available.contains(moved):
        return moved.topLeft()
    return available.topLeft()


def first_size(available: QSize, base: QSize = BASE_SIZE) -> QSize:
    """The size of the first window of all on a screen whose available
    area is ``available``: :data:`SCREEN_SHARE` of it when that is larger
    than ``base`` both ways, ``base`` otherwise."""
    share = QSize(int(available.width() * SCREEN_SHARE),
                  int(available.height() * SCREEN_SHARE))
    if share.width() > base.width() and share.height() > base.height():
        return share
    return QSize(base)


def place_project_window(window, used=None, preferences=None,
                         base: QSize = BASE_SIZE,
                         key: str = GEOMETRY_KEY) -> str:
    """Put ``window``, not shown yet, where spec 011 says, and return what
    it followed: ``"used"``, ``"saved"`` or ``"first"``.

    ``used`` is the program's project window used last that is still open,
    or None; ``preferences`` its :class:`ogr_ui.user_prefs.Preferences`, or
    None to remember nothing; ``base`` the least a first window opens at;
    ``key`` the preference, if the program keeps more than one kind."""
    if used is not None:
        normal = used.normalGeometry()
        if normal.isEmpty():
            normal = used.geometry()
        window.resize(normal.size())
        # move() places the frame: the normal geometry with the margins of
        # the frame the window has now
        inner, outer = used.geometry(), used.frameGeometry()
        frame = normal.adjusted(outer.left() - inner.left(),
                                outer.top() - inner.top(),
                                outer.right() - inner.right(),
                                outer.bottom() - inner.bottom())
        screen = _screen_of(used)
        window.move(cascaded(frame, screen.availableGeometry())
                    if screen is not None else frame.topLeft())
        # maximized or full screen as it is; minimized, not
        window.setWindowState(used.windowState() & (
            Qt.WindowState.WindowMaximized |
            Qt.WindowState.WindowFullScreen))
        return "used"
    saved = None
    if preferences is not None:
        value = preferences.settings().value(key)
        if isinstance(value, QByteArray) and not value.isEmpty():
            saved = value
    if saved is not None and window.restoreGeometry(saved):
        return "saved"
    screen = _screen_of(None)
    size = first_size(screen.availableGeometry().size(), base) \
        if screen is not None else QSize(base)
    window.resize(size)
    if screen is not None and size != base:
        centre = screen.availableGeometry().center()
        window.move(centre - QPoint(size.width() // 2, size.height() // 2))
    return "first"


def remember_project_window(window, preferences,
                            key: str = GEOMETRY_KEY) -> None:
    """Keep the geometry and the state of ``window``, a project window
    being closed, for the next one opened with none open."""
    settings = preferences.settings()
    settings.setValue(key, window.saveGeometry())
    settings.sync()
