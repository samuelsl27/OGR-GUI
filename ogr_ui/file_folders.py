# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Where the file dialogs of a window start (v0.1.418, D355).

Every ``QFileDialog`` of the main window and of Interpret was given ``""``
as its folder, so each one opened in the program's working folder, and
*Generate Report* proposed a bare file name, resolved against it too.

Now a dialog starts in the folder last used in that window during this
session; before any, in the folder of the project if it has been saved, and
otherwise in the user's Documents. The folder is remembered in the window
and not in the saved preferences, on purpose: every test that picks a file
would otherwise leave the settings file changed.

0.2.4 (spec 011), asked for by OGR SupraBlock (R01-15). The project's
folder came from ``window.project.file_path``, a hook nobody had written
down, so a window that keeps its project elsewhere never started there; and
the last folder died with its window. A program may now :func:`attach` to
a window its preferences and a function that gives the path of its
project. The order is then: the last folder of the window, the folder of
its project, the last folder of the program (the preference
:data:`LAST_FOLDER_KEY`) and Documents; each only if it exists. The
reason above no longer holds: the test runner gives the preferences a
folder of its own (``OGR_SETTINGS_DIR``, rule 5). Without :func:`attach`,
all is as in 0.2.3.

A program calls :func:`remember_folder` too when it opens or saves a
project by itself, so the next dialog of any window starts there::

    from ogr_ui import file_folders
    file_folders.attach(window, preferences=prefs,
                        project_path=lambda w: w.document.path)
    file_folders.remember_folder(window, path)   # a project opened or saved
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Callable, Optional

from PySide6.QtCore import QStandardPaths
from PySide6.QtWidgets import QFileDialog


#: The preference with the last folder used in the program (spec 011).
LAST_FOLDER_KEY = "last_folder"
#: Where :func:`attach` keeps what the program gives, in the window.
_ATTACHED = "_file_folders"


@dataclass(frozen=True)
class _Attached:
    preferences: object = None
    project_path: Optional[Callable] = None


def attach(window, preferences=None, project_path=None) -> None:
    """Give the file dialogs of ``window`` the program's ``preferences``
    (a :class:`ogr_ui.user_prefs.Preferences`), where its last folder is
    kept, and ``project_path``, a function of the window that returns the
    path of its project, or None while it has not been saved. A function
    of the window and not a method bound to it: what the window keeps
    then does not hold the window itself (no cycle). Called again, it
    replaces what it had."""
    setattr(window, _ATTACHED, _Attached(preferences, project_path))


def _attached(window) -> _Attached:
    got = getattr(window, _ATTACHED, None)
    return got if isinstance(got, _Attached) else _Attached()


def _folder_of(path) -> Optional[str]:
    if not path:
        return None
    try:
        return os.path.dirname(os.path.abspath(os.fspath(path)))
    except TypeError:
        return None


def _project_path(window, attached: _Attached):
    if attached.project_path is not None:
        return attached.project_path(window)
    return getattr(getattr(window, "project", None), "file_path", None)


def _program_folder(attached: _Attached) -> Optional[str]:
    if attached.preferences is None:
        return None
    value = attached.preferences.settings().value(LAST_FOLDER_KEY)
    return value if isinstance(value, str) and value else None


def start_folder(window) -> str:
    """The folder a file dialog of ``window`` starts in: the first that
    exists of its last folder, the folder of its project, the program's
    last folder and Documents."""
    attached = _attached(window)
    for folder in (getattr(window, "_last_folder", None),
                   _folder_of(_project_path(window, attached)),
                   _program_folder(attached)):
        if folder and os.path.isdir(folder):
            return folder
    return (QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
            or os.path.expanduser("~"))


def remember_folder(window, path) -> None:
    """The folder of ``path``, a file the user picked or a project the
    program opened or saved, for the next dialog of the window and, with
    preferences attached, of the program."""
    folder = _folder_of(path)
    if not folder:
        return
    window._last_folder = folder
    prefs = _attached(window).preferences
    if prefs is not None:
        settings = prefs.settings()
        settings.setValue(LAST_FOLDER_KEY, folder)
        settings.sync()


def get_open_file_name(window, title: str, filters: str, parent=None):
    """``QFileDialog.getOpenFileName`` started in :func:`start_folder`;
    ``parent`` is the dialog's owner when it is not the window itself."""
    path, chosen = QFileDialog.getOpenFileName(
        parent or window, title, start_folder(window), filters)
    remember_folder(window, path)
    return path, chosen


def get_save_file_name(window, title: str, filters: str, name: str = "",
                       parent=None):
    """``QFileDialog.getSaveFileName`` started in :func:`start_folder`, with
    ``name`` proposed inside it; ``parent`` as in
    :func:`get_open_file_name`."""
    folder = start_folder(window)
    path, chosen = QFileDialog.getSaveFileName(
        parent or window, title,
        os.path.join(folder, name) if name else folder, filters)
    remember_folder(window, path)
    return path, chosen
