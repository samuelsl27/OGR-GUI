# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
0.2.4 (spec 011) — the last folder of the program, the folder of a
project the program names, and where the window of a new project opens.

Asked for by OGR SupraBlock (R01-15 of its review 01, «windows that open
small and dialogs that forget the folder»), with a copy to OGR InfraBlock.
What the request found, and this file holds to:

* a window whose project is not ``project.file_path`` never started in the
  folder of its project: a project saved in a temporary folder opened
  «Open» in Documents (``file_folders.attach(project_path=…)``);
* the last folder lived in its window and died with it: a new window, or
  the program on another day, went back to Documents (the preference
  ``last_folder``);
* the next window of a maximized one came out small, and on a 4K screen
  the first took a third of it (``window_places``).

Every test gives ``OGR_SETTINGS_DIR`` a folder of its own and puts back
the one it had (rule 5); the windows are freed.
"""
from __future__ import annotations

import contextlib
import os
import tempfile
import types

from PySide6.QtWidgets import QApplication


def _app():
    return QApplication.instance() or QApplication([])


def _norm(path):
    return os.path.normcase(os.path.abspath(path))


def _documents():
    from PySide6.QtCore import QStandardPaths
    return (QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
            or os.path.expanduser("~"))


@contextlib.contextmanager
def _settings():
    """The program's preferences in an empty folder of this test."""
    from ogr_ui.user_prefs import Preferences
    before = os.environ.get("OGR_SETTINGS_DIR")
    with tempfile.TemporaryDirectory() as folder:
        os.environ["OGR_SETTINGS_DIR"] = folder
        try:
            yield Preferences("OGR Test Program", "ogr-test-program")
        finally:
            if before is None:
                os.environ.pop("OGR_SETTINGS_DIR", None)
            else:
                os.environ["OGR_SETTINGS_DIR"] = before


# ======================================================================
class TestTheProgramsLastFolder:
    """RF-1 to RF-9."""

    def test_the_four_steps_in_order(self):
        from ogr_ui import file_folders
        from ogr_ui.file_folders import start_folder
        _app()
        with _settings() as prefs, tempfile.TemporaryDirectory() as own, \
                tempfile.TemporaryDirectory() as project, \
                tempfile.TemporaryDirectory() as program:
            w = types.SimpleNamespace()
            file_folders.attach(w, preferences=prefs,
                                project_path=lambda win: win.path)
            w.path = None
            # nothing: Documents
            assert start_folder(w) == _documents()
            # the program's
            other = types.SimpleNamespace()
            file_folders.attach(other, preferences=prefs)
            file_folders.remember_folder(other,
                                         os.path.join(program, "a.csv"))
            assert _norm(start_folder(w)) == _norm(program)
            # the project's before it
            w.path = os.path.join(project, "talud.ogrsb")
            assert _norm(start_folder(w)) == _norm(project)
            # the window's before all
            w._last_folder = own
            assert _norm(start_folder(w)) == _norm(own)

    def test_the_hook_before_project_file_path(self):
        from pathlib import Path
        from ogr_ui import file_folders
        from ogr_ui.file_folders import start_folder
        _app()
        with tempfile.TemporaryDirectory() as hooked, \
                tempfile.TemporaryDirectory() as old:
            w = types.SimpleNamespace(project=types.SimpleNamespace(
                file_path=os.path.join(old, "x.ogr")))
            w.document = types.SimpleNamespace(path=Path(hooked) / "p.sb")
            file_folders.attach(w, project_path=lambda win: win.document.path)
            assert _norm(start_folder(w)) == _norm(hooked)
            # a hook with no project saved yet: not project.file_path
            w.document.path = None
            assert start_folder(w) == _documents()

    def test_the_program_folder_outlives_the_window(self):
        from ogr_ui import file_folders
        from ogr_ui.file_folders import LAST_FOLDER_KEY, start_folder
        _app()
        with _settings() as prefs, tempfile.TemporaryDirectory() as tmp:
            first = types.SimpleNamespace()
            file_folders.attach(first, preferences=prefs)
            file_folders.remember_folder(first, os.path.join(tmp, "p.sb"))
            assert _norm(first._last_folder) == _norm(tmp)
            assert _norm(prefs.settings().value(LAST_FOLDER_KEY)) == \
                _norm(tmp)
            del first
            # a new window, the next day: the same preferences
            later = types.SimpleNamespace()
            file_folders.attach(later, preferences=prefs)
            assert _norm(start_folder(later)) == _norm(tmp)

    def test_the_dialogs_remember_it_for_the_program(self):
        from PySide6.QtWidgets import QFileDialog
        from ogr_ui import file_folders
        from ogr_ui.file_folders import LAST_FOLDER_KEY
        _app()
        with _settings() as prefs, tempfile.TemporaryDirectory() as tmp:
            w = types.SimpleNamespace()
            file_folders.attach(w, preferences=prefs)
            picked = os.path.join(tmp, "juntas.csv")
            # the raw entry of the class put back, not what reading it gives
            raw = QFileDialog.__dict__["getOpenFileName"]
            QFileDialog.getOpenFileName = staticmethod(
                lambda *a, **k: (picked, "*"))
            try:
                file_folders.get_open_file_name(w, "t", "*")
            finally:
                QFileDialog.getOpenFileName = raw
            assert _norm(prefs.settings().value(LAST_FOLDER_KEY)) == \
                _norm(tmp)

    def test_a_folder_that_is_gone_is_passed_over_and_kept(self):
        from ogr_ui import file_folders
        from ogr_ui.file_folders import LAST_FOLDER_KEY, start_folder
        _app()
        with _settings() as prefs:
            tmp = tempfile.mkdtemp()
            w = types.SimpleNamespace()
            file_folders.attach(w, preferences=prefs)
            file_folders.remember_folder(w, os.path.join(tmp, "p.sb"))
            del w._last_folder
            os.rmdir(tmp)
            assert start_folder(w) == _documents()
            assert _norm(prefs.settings().value(LAST_FOLDER_KEY)) == \
                _norm(tmp)

    def test_without_preferences_as_in_0_2_3(self):
        from ogr_ui import file_folders
        from ogr_ui.file_folders import LAST_FOLDER_KEY, start_folder
        _app()
        with _settings() as prefs, tempfile.TemporaryDirectory() as tmp:
            prefs.settings().setValue(LAST_FOLDER_KEY, tmp)
            plain = types.SimpleNamespace()
            assert start_folder(plain) == _documents()
            file_folders.remember_folder(plain, os.path.join(tmp, "a.dxf"))
            hooked = types.SimpleNamespace()
            file_folders.attach(hooked)
            assert start_folder(hooked) == _documents()
            # attached with no preferences: nothing is written
            other = tempfile.mkdtemp()
            try:
                file_folders.remember_folder(hooked,
                                             os.path.join(other, "b.dxf"))
                assert _norm(prefs.settings().value(LAST_FOLDER_KEY)) == \
                    _norm(tmp)
            finally:
                os.rmdir(other)

    def test_attached_again_replaces_what_it_had(self):
        from ogr_ui import file_folders
        from ogr_ui.file_folders import start_folder
        _app()
        with tempfile.TemporaryDirectory() as a, \
                tempfile.TemporaryDirectory() as b:
            w = types.SimpleNamespace()
            file_folders.attach(w, project_path=lambda win: a + "/p.sb")
            file_folders.attach(w, project_path=lambda win: b + "/p.sb")
            assert _norm(start_folder(w)) == _norm(b)


# ======================================================================
@contextlib.contextmanager
def _windows(count=2):
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QMainWindow
    app = _app()
    made = [QMainWindow() for _ in range(count)]
    try:
        yield made
    finally:
        for w in made:
            w.hide()
            w.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        app.processEvents()


def _available(window):
    from PySide6.QtGui import QGuiApplication
    screen = window.screen() or QGuiApplication.primaryScreen()
    return screen.availableGeometry()


class TestTheWindowOfANewProject:
    """RF-10 to RF-16."""

    def test_like_the_one_used_last_moved_down_and_right(self):
        from PySide6.QtCore import QRect
        from ogr_ui.window_places import CASCADE, place_project_window
        with _windows() as (used, new):
            area = _available(used)
            used.setGeometry(QRect(area.left() + 40, area.top() + 60,
                                   500, 360))
            used.show()
            _app().processEvents()
            assert place_project_window(new, used=used) == "used"
            assert new.size() == used.size()
            frame = used.frameGeometry()
            assert new.pos() == frame.topLeft() + \
                type(frame.topLeft())(CASCADE, CASCADE)
            assert not new.isMaximized()

    def test_maximized_like_it_with_its_normal_size(self):
        from PySide6.QtCore import QRect, Qt
        from ogr_ui.window_places import place_project_window
        with _windows() as (used, new):
            area = _available(used)
            used.setGeometry(QRect(area.left() + 10, area.top() + 30,
                                   420, 300))
            used.showMaximized()
            _app().processEvents()
            assert place_project_window(new, used=used) == "used"
            assert new.windowState() & Qt.WindowState.WindowMaximized
            new.show()
            _app().processEvents()
            new.showNormal()
            _app().processEvents()
            assert new.size() == used.normalGeometry().size()

    def test_a_minimized_one_gives_its_size_not_its_state(self):
        from PySide6.QtCore import QRect, Qt
        from ogr_ui.window_places import place_project_window
        with _windows() as (used, new):
            area = _available(used)
            used.setGeometry(QRect(area.left() + 10, area.top() + 30,
                                   420, 300))
            used.show()
            used.setWindowState(Qt.WindowState.WindowMinimized)
            _app().processEvents()
            assert place_project_window(new, used=used) == "used"
            assert not new.windowState() & Qt.WindowState.WindowMinimized
            assert new.size().width() == 420

    def test_cascaded_inside_the_area_or_at_its_corner(self):
        from PySide6.QtCore import QPoint, QRect
        from ogr_ui.window_places import CASCADE, cascaded
        area = QRect(0, 0, 1920, 1040)
        assert cascaded(QRect(100, 80, 800, 600), area) == \
            QPoint(100 + CASCADE, 80 + CASCADE)
        # it would come out at the bottom right: the corner
        assert cascaded(QRect(1100, 400, 800, 600), area) == QPoint(0, 0)
        assert cascaded(QRect(0, 0, 1920, 1040), area) == QPoint(0, 0)
        offset = QRect(1920, 0, 1920, 1040)                 # a second screen
        assert cascaded(QRect(2000, 50, 900, 700), offset) == \
            QPoint(2000 + CASCADE, 50 + CASCADE)
        assert cascaded(QRect(2900, 50, 1000, 700), offset) == \
            QPoint(1920, 0)

    def test_with_none_open_the_last_one_closed(self):
        from PySide6.QtCore import QRect
        from ogr_ui.window_places import (GEOMETRY_KEY, place_project_window,
                                          remember_project_window)
        with _settings() as prefs, _windows() as (closed, new):
            area = _available(closed)
            closed.setGeometry(QRect(area.left() + 30, area.top() + 50,
                                     450, 320))
            closed.show()
            _app().processEvents()
            remember_project_window(closed, prefs)
            assert prefs.settings().value(GEOMETRY_KEY) is not None
            closed.hide()
            assert place_project_window(new, preferences=prefs) == "saved"
            assert new.size() == closed.size()
            assert new.geometry() == closed.geometry()

    def test_one_closed_off_every_screen_comes_back_to_one(self):
        from PySide6.QtCore import QRect
        from ogr_ui.window_places import (place_project_window,
                                          remember_project_window)
        with _settings() as prefs, _windows() as (closed, new):
            # as on a screen no longer connected
            closed.setGeometry(QRect(5000, 4000, 450, 320))
            closed.show()
            _app().processEvents()
            remember_project_window(closed, prefs)
            closed.hide()
            assert place_project_window(new, preferences=prefs) == "saved"
            assert _available(new).contains(new.geometry())
            assert new.size() == closed.size()

    def test_a_saved_geometry_that_does_not_read_is_the_first_time(self):
        from PySide6.QtCore import QByteArray
        from ogr_ui.window_places import GEOMETRY_KEY, place_project_window
        with _settings() as prefs, _windows(1) as (new,):
            prefs.settings().setValue(GEOMETRY_KEY, QByteArray(b"nonsense"))
            assert place_project_window(new, preferences=prefs) == "first"
            prefs.settings().setValue(GEOMETRY_KEY, "text, not bytes")
            assert place_project_window(new, preferences=prefs) == "first"

    def test_the_first_on_a_large_screen_and_on_a_small_one(self):
        from PySide6.QtCore import QSize
        from ogr_ui.window_places import SCREEN_SHARE, first_size
        base = QSize(1280, 800)
        assert first_size(QSize(3840, 2100), base) == \
            QSize(int(3840 * SCREEN_SHARE), int(2100 * SCREEN_SHARE))
        assert first_size(QSize(1366, 728), base) == base
        assert first_size(QSize(1500, 940), base) == base    # 85 % < base
        assert first_size(QSize(800, 600), QSize(640, 400)) == \
            QSize(680, 510)

    def test_the_first_in_the_screen_of_the_tests(self):
        from PySide6.QtCore import QSize
        from ogr_ui.window_places import first_size, place_project_window
        with _settings() as prefs, _windows(1) as (new,):
            base = QSize(400, 300)
            assert place_project_window(new, preferences=prefs,
                                        base=base) == "first"
            expected = first_size(_available(new).size(), base)
            assert new.size() == expected
            if expected != base:                          # centred
                centre = _available(new).center()
                got = new.geometry().center()
                assert abs(got.x() - centre.x()) <= 1
                assert abs(got.y() - centre.y()) <= 1

    def test_nothing_is_written_without_preferences(self):
        from ogr_ui.window_places import place_project_window
        with _windows(1) as (new,):
            assert place_project_window(new) == "first"
