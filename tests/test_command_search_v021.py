# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
0.2.1 (spec 007) — the command search: Ctrl+K finds every action of the
window's real menu bar by its name, in the active language and in English,
with no regard to case or accents, and runs it; a disabled one is listed
with its reason and is not run; Escape closes only the search.

Asked for by OGR SupraBlock (S-001, RF-28 and RF-29, decision 36) on
2026-12-07, and by OGR InfraBlock (I-001, RF-3). No program of the suite
had one. What the request and the reading of the programs found, and what
this file holds to:

* a program's recent files are put in their menu only when it drops down
  (``aboutToShow``, in FEM2D, SupraBlock and InfraBlock): the search asks
  every menu to fill itself before reading it (RF-5);
* an action keeps only its translated text; its English name is the
  ``tr()`` key whose translation it is (``ogr_ui.i18n.english_keys``, RF-9);
* the entries are those of ``ogr_ui.testing.menus.menu_actions`` less what
  cannot be seen (RF-6), so the search and rule 3 read the same tree.

The window is the test's: File (New, Open, Open Recent ▸ filled when it
drops down, Export ▸ DXF, Save && Close, Print with its shortcut after a
tab, Exit), Analysis (Run Calculation, disabled with its reason; Options),
View (Show Toolbar, checkable; Zoom All; Zoom Extents; Text Size; Settings;
a hidden action), Tools (Zoom All again; Advanced ▸, a disabled menu with
its reason, holding Mesh Quality) and a hidden Debug menu. Every test puts
back the language, the dictionaries and the theme, and frees its window
(rule 5); nothing is run with ``exec()``.
"""
from __future__ import annotations

import contextlib

from PySide6.QtWidgets import QApplication

#: The test's own Spanish, added for a test and taken away after it.
SPANISH = {
    "&File": "&Archivo",
    "&New": "&Nuevo",
    "&Open...": "&Abrir...",
    "Open &Recent": "Abrir &reciente",
    "&Export": "&Exportar",
    "Export &DXF...": "Exportar &DXF...",
    "Save && Close": "Guardar && cerrar",
    "&Print\tCtrl+P": "&Imprimir\tCtrl+P",
    "E&xit": "&Salir",
    "&Analysis": "&Análisis",
    "Run &Calculation": "Ejecutar &cálculo",
    "&Options...": "&Opciones...",
    "&View": "&Ver",
    "Show &Toolbar": "Mostrar la barra de &herramientas",
    "&Zoom All": "&Ver todo",
    "Zoom &Extents": "Zoom a la &extensión",
    "&Text Size": "&Tamaño del texto",
    "&Settings...": "&Opciones...",
    "&Tools": "&Herramientas",
    "&Advanced": "A&vanzado",
    "Mesh &Quality": "&Calidad de la malla",
    "Define a model first.": "Define antes un modelo.",
    "Requires a mesh.": "Necesita una malla.",
    # spec 010: an action with words to find it by, and one of the words
    "Import Joints...": "Importar juntas...",
    "stereonet": "estereográfica",
}

#: The names the search shows in English, in menu order.
NAMES_EN = ["New", "Open...", "one.ogrsb", "two.ogrsb", "Export DXF...",
            "Save & Close", "Print", "Exit",
            "Run Calculation", "Options...",
            "Show Toolbar", "Zoom All", "Zoom Extents", "Text Size",
            "Settings...",
            "Mesh Quality"]


def _app():
    return QApplication.instance() or QApplication([])


@contextlib.contextmanager
def _language(code):
    from ogr_ui.i18n import current_language, set_language
    before = current_language()
    set_language(code)
    try:
        yield
    finally:
        set_language(before)


@contextlib.contextmanager
def _spanish():
    """The test's Spanish added to the dictionary and the language set to
    Spanish; both put back on the way out."""
    import ogr_ui.i18n as i18n
    saved = {lang: dict(table) for lang, table in i18n._DICTS.items()}
    i18n.add_translations("es", SPANISH)
    try:
        with _language("es"):
            yield
    finally:
        for lang in list(i18n._DICTS):
            if lang not in saved:
                del i18n._DICTS[lang]
        for lang, table in saved.items():
            i18n._DICTS[lang].clear()
            i18n._DICTS[lang].update(table)


@contextlib.contextmanager
def _theme(name):
    from ogr_ui.themes import apply_theme
    app = _app()
    sheet, palette = app.styleSheet(), app.palette()
    apply_theme(app, name)
    try:
        yield
    finally:
        app.setStyleSheet(sheet)
        from ogr_ui.themes import forget_color_scheme
        forget_color_scheme(app)  # 0.2.6 (spec 013)
        app.setPalette(palette)
        from ogr_ui.resources import icons
        icons.reset_cache()


class _Window:
    """The test's main window, built in the active language."""

    def __init__(self):
        from PySide6.QtGui import QAction, QKeySequence
        from PySide6.QtWidgets import QLineEdit, QMainWindow
        from ogr_ui.disabled_reasons import gate
        from ogr_ui.i18n import tr
        self.app = _app()
        w = self.window = QMainWindow()
        w.resize(1000, 700)
        self.field = QLineEdit()
        w.setCentralWidget(self.field)
        self.acts = {}
        self.ran = []
        self.recent = ["one.ogrsb", "two.ogrsb"]
        self.fills = 0
        bar = w.menuBar()

        def act(key, text, menu, shortcut=None):
            a = QAction(tr(text), w)
            if shortcut:
                a.setShortcut(QKeySequence(shortcut))
            a.triggered.connect(lambda _=False, k=key: self.ran.append(k))
            menu.addAction(a)
            self.acts[key] = a
            return a

        self.m_file = bar.addMenu(tr("&File"))
        act("new", "&New", self.m_file, "Ctrl+N")
        act("open", "&Open...", self.m_file, "Ctrl+O")
        self.m_recent = self.m_file.addMenu(tr("Open &Recent"))
        self.m_recent.aboutToShow.connect(self._fill_recent)
        self.m_file.addSeparator()
        m_export = self.m_file.addMenu(tr("&Export"))
        act("dxf", "Export &DXF...", m_export)
        act("save_close", "Save && Close", self.m_file)
        act("print", "&Print\tCtrl+P", self.m_file)
        act("exit", "E&xit", self.m_file)

        m_analysis = bar.addMenu(tr("&Analysis"))
        act("compute", "Run &Calculation", m_analysis, "F5")
        gate(self.acts["compute"], False, tr("Define a model first."))
        act("options", "&Options...", m_analysis)

        m_view = bar.addMenu(tr("&View"))
        self.m_view = m_view
        act("toolbar", "Show &Toolbar", m_view)
        self.acts["toolbar"].setCheckable(True)
        self.acts["toolbar"].setChecked(True)
        act("zoom_all", "&Zoom All", m_view)
        act("zoom_extents", "Zoom &Extents", m_view)
        act("text_size", "&Text Size", m_view)
        act("settings", "&Settings...", m_view)
        act("hidden", "Hidden Thing", m_view)
        self.acts["hidden"].setVisible(False)

        m_tools = bar.addMenu(tr("&Tools"))
        m_tools.addAction(self.acts["zoom_all"])      # the same action again
        m_advanced = m_tools.addMenu(tr("&Advanced"))
        act("quality", "Mesh &Quality", m_advanced)
        gate(m_advanced.menuAction(), False, tr("Requires a mesh."))

        m_debug = bar.addMenu("Debug")
        act("dump", "Dump State", m_debug)
        m_debug.menuAction().setVisible(False)

    def _fill_recent(self):
        from PySide6.QtGui import QAction
        self.fills += 1
        self.m_recent.clear()
        for i, name in enumerate(self.recent):
            a = QAction(name, self.m_recent)
            a.triggered.connect(lambda _=False, n=name: self.ran.append(n))
            self.m_recent.addAction(a)

    def close(self):
        """The window freed, and the cycles of this test (the lambdas of
        its actions hold it) collected here, on the main thread: left for a
        later collection, they could be freed on a worker thread, which is
        what test_gc_guard_v010's control measures (rule 5)."""
        import gc
        from PySide6.QtCore import QCoreApplication, QEvent
        self.window.hide()
        self.window.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.app.processEvents()
        self.window = self.field = self.m_recent = self.m_file = None
        self.m_view = None
        self.acts.clear()
        gc.collect()


@contextlib.contextmanager
def _window():
    w = _Window()
    try:
        yield w
    finally:
        w.close()


def _names(found):
    return [e.name for e in found]


# ======================================================================
class TestTheEnglishOfATranslation:
    """``ogr_ui.i18n.english_keys``: the dictionary read backwards."""

    def test_in_english_there_is_nothing_to_read_back(self):
        from ogr_ui.i18n import english_keys
        with _spanish():
            assert english_keys("en") == {}
            with _language("en"):
                assert english_keys() == {}

    def test_in_spanish_each_translation_gives_its_keys(self):
        from ogr_ui.i18n import english_keys
        with _spanish():
            back = english_keys()
            assert back["Ejecutar &cálculo"] == ["Run &Calculation"]
            assert back["Cancelar"] == ["Cancel"]      # the package's own
            # two keys with the same translation: both, in their order
            assert back["&Opciones..."] == ["&Options...", "&Settings..."]


class TestFold:
    def test_case_accents_and_the_access_key(self):
        from ogr_ui.command_search import fold
        assert fold("Ejecutar &cálculo") == "ejecutar calculo"
        assert fold("CÁLCULO") == "calculo"
        assert fold("Año") == "ano"                    # ñ is searched as n
        assert fold("Save && Close") == "save & close"
        assert fold("&Print\tCtrl+P") == "print"
        assert fold("  Zoom   All ") == "zoom all"


class TestWhatTheSearchReads:
    """RF-5, RF-6, RF-7 and RF-26: ``entries`` without opening anything."""

    def test_the_menu_walk_less_what_cannot_be_seen(self):
        from ogr_ui.command_search import entries
        from ogr_ui.testing.menus import menu_actions
        with _language("en"), _window() as w:
            found = entries(w.window)
            assert _names(found) == NAMES_EN
            # the same tree as rule 3 (filled, as entries left it), less
            # the hidden action, the hidden menu and the second Zoom All
            walked = [a for a in menu_actions(w.window)
                      if a is not w.acts["hidden"] and a is not w.acts["dump"]]
            assert [e.action for e in found] == list(dict.fromkeys(walked))

    def test_the_recent_files_without_dropping_the_menu_down(self):
        from ogr_ui.command_search import entries
        with _language("en"), _window() as w:
            assert w.fills == 0
            names = _names(entries(w.window))
            assert w.fills == 1
            assert "one.ogrsb" in names and "two.ogrsb" in names
            w.recent = ["three.ogrsb"]
            names = _names(entries(w.window))
            assert "three.ogrsb" in names and "one.ogrsb" not in names
            # and the recent file runs as from its menu
            [entry] = [e for e in entries(w.window)
                       if e.name == "three.ogrsb"]
            entry.action.trigger()
            assert w.ran == ["three.ogrsb"]

    def test_name_path_and_shortcut(self):
        from PySide6.QtGui import QKeySequence
        from ogr_ui.command_search import entries
        native = QKeySequence.SequenceFormat.NativeText
        with _language("en"), _window() as w:
            by = {e.name: e for e in entries(w.window)}
            assert by["Open..."].path == ("File",)
            assert by["Open..."].shortcut == \
                QKeySequence("Ctrl+O").toString(native)
            assert by["one.ogrsb"].where == "File › Open Recent"
            assert by["Export DXF..."].path == ("File", "Export")
            assert by["Export DXF..."].shortcut == ""
            assert by["Mesh Quality"].path == ("Tools", "Advanced")
            assert "Save & Close" in by and "Print" in by
            # an action in two menus: once, where it is first
            assert by["Zoom All"].path == ("View",)

    def test_disabled_with_its_reason_and_the_reason_of_its_menu(self):
        from ogr_ui.command_search import entries
        with _language("en"), _window() as w:
            by = {e.name: e for e in entries(w.window)}
            assert not by["Run Calculation"].enabled
            assert by["Run Calculation"].reason == "Define a model first."
            # enabled itself, but in a disabled menu: it cannot be reached
            assert not by["Mesh Quality"].enabled
            assert by["Mesh Quality"].reason == "Requires a mesh."
            assert by["Open..."].enabled and by["Open..."].reason == ""

    def test_checkable_and_checked(self):
        from ogr_ui.command_search import entries
        with _language("en"), _window() as w:
            by = {e.name: e for e in entries(w.window)}
            assert by["Show Toolbar"].checkable and by["Show Toolbar"].checked
            w.acts["toolbar"].setChecked(False)
            by = {e.name: e for e in entries(w.window)}
            assert not by["Show Toolbar"].checked
            assert not by["Open..."].checkable

    def test_an_excluded_action_is_left_out(self):
        from ogr_ui.command_search import entries
        with _language("en"), _window() as w:
            names = _names(entries(w.window, exclude=[w.acts["exit"]]))
            assert "Exit" not in names and "New" in names

    def test_in_spanish_with_its_english_names(self):
        from ogr_ui.command_search import entries
        with _spanish(), _window() as w:
            by = {e.action: e for e in entries(w.window)}
            compute = by[w.acts["compute"]]
            assert compute.name == "Ejecutar cálculo"
            assert compute.english == ("Run Calculation",)
            assert compute.path == ("Análisis",)
            assert compute.reason == "Define antes un modelo."
            # a recent file has no key: it is found as it reads
            assert by[[a for a in by if by[a].name == "one.ogrsb"][0]
                      ].english == ()
            # two keys, one translation
            assert by[w.acts["settings"]].english == ("Options...",
                                                      "Settings...")


class TestWhatItFinds:
    """RF-8, RF-9 and RF-10: ``matching``."""

    def test_in_spanish_without_accents_or_case_and_in_english(self):
        from ogr_ui.command_search import entries, matching
        with _spanish(), _window() as w:
            found = entries(w.window)
            for typed in ("calculo", "CÁLCULO", "Cálculo", "calculation",
                          "RUN CALC", "calc run", "cálculo ejecutar"):
                hits = matching(found, typed)
                assert [e.action for e in hits] == [w.acts["compute"]], \
                    (typed, _names(hits))

    def test_a_word_must_be_in_one_name_not_spread_over_two(self):
        """«ejecutar calculation» is not a name in either language."""
        from ogr_ui.command_search import entries, matching
        with _spanish(), _window() as w:
            assert matching(entries(w.window), "ejecutar calculation") == []

    def test_nothing_typed_is_everything_in_menu_order(self):
        from ogr_ui.command_search import entries, matching
        with _language("en"), _window() as w:
            found = entries(w.window)
            assert matching(found, "") == found
            assert matching(found, "   ") == found

    def test_the_order_start_then_a_word_then_the_rest(self):
        from ogr_ui.command_search import entries, matching
        with _language("en"), _window() as w:
            hits = matching(entries(w.window), "ex")
            # Export DXF... and Exit start with it (menu order), Zoom
            # Extents has a word that does, Text Size has it inside
            assert _names(hits) == ["Export DXF...", "Exit", "Zoom Extents",
                                    "Text Size"]

    def test_the_access_key_does_not_get_in_the_way(self):
        from ogr_ui.command_search import entries, matching
        with _language("en"), _window() as w:
            assert _names(matching(entries(w.window), "exit")) == ["Exit"]
            assert _names(matching(entries(w.window), "save & cl")) == \
                ["Save & Close"]

    def test_by_an_english_key_with_the_same_translation(self):
        from ogr_ui.command_search import entries, matching
        with _spanish(), _window() as w:
            # «&Opciones...» is the Spanish of both keys, so both actions
            # are found by both English names, in menu order
            hits = matching(entries(w.window), "settings")
            assert [e.action for e in hits] == [w.acts["options"],
                                                w.acts["settings"]]

    def test_nothing_matches(self):
        from ogr_ui.command_search import entries, matching
        with _language("en"), _window() as w:
            assert matching(entries(w.window), "qwerty") == []


# ======================================================================
# The search on the screen
# ======================================================================
@contextlib.contextmanager
def _search(language="en"):
    """``(window, search)``: the test's window shown and active, with the
    search installed and its action in View."""
    from PySide6.QtTest import QTest
    from ogr_ui import command_search
    ctx = _spanish() if language == "es" else _language("en")
    with ctx, _window() as w:
        search = command_search.install(w.window)
        w.m_view.addAction(search.action)
        w.window.show()
        w.window.activateWindow()
        QTest.qWaitForWindowActive(w.window, 2000)
        w.field.setFocus()
        w.app.processEvents()
        try:
            yield w, search
        finally:
            search.close()
            w.app.processEvents()


def _key(widget, key, modifier=None):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    QTest.keyClick(widget, key, modifier or Qt.KeyboardModifier.NoModifier)
    QApplication.processEvents()


def _settle():
    """What the search leaves for the next turn of the event loop (the
    action it runs, the focus it gives back)."""
    for _ in range(3):
        QApplication.processEvents()


class TestTheAction:
    """RF-1 and RF-4."""

    def test_its_text_shortcut_icon_and_tip(self):
        from PySide6.QtGui import QKeySequence
        from ogr_ui import command_search
        with _language("en"), _window() as w:
            search = command_search.install(w.window)
            act = search.action
            assert act.text() == "Find Command..."
            assert act.shortcut() == QKeySequence("Ctrl+K")
            assert not act.icon().isNull()
            assert act.toolTip() == "Find a menu command by its name and run it."
            # on the window itself, so it answers wherever the focus is
            assert act in w.window.actions()
            # once per window
            assert command_search.install(w.window) is search

    def test_in_spanish(self):
        from ogr_ui import command_search
        with _spanish(), _window() as w:
            act = command_search.install(w.window).action
            assert act.text() == "Buscar orden..."
            assert act.toolTip() == \
                "Busca una orden de los menús por su nombre y la ejecuta."

    def test_chosen_from_its_menu_it_opens(self):
        with _search() as (w, search):
            assert not search.isVisible()
            search.action.trigger()
            assert search.isVisible()
            assert QApplication.focusWidget() is search.text_box

    def test_it_is_not_one_of_the_commands_it_finds(self):
        with _search() as (w, search):
            search.open()
            assert search.action not in [e.action for e in search.shown()]


class TestCtrlK:
    """RF-2 and RF-3: wherever the focus is, and after a dialog."""

    def test_from_a_field_of_the_window(self):
        from PySide6.QtCore import Qt
        with _search() as (w, search):
            assert QApplication.focusWidget() is w.field
            _key(w.field, Qt.Key.Key_K, Qt.KeyboardModifier.ControlModifier)
            assert search.isVisible()
            assert QApplication.focusWidget() is search.text_box

    def test_after_a_dialog_is_closed(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QDialog, QLineEdit, QVBoxLayout
        with _search() as (w, search):
            for close in ("accept", "reject", "escape"):
                dialog = QDialog(w.window)
                QVBoxLayout(dialog).addWidget(QLineEdit(dialog))
                dialog.show()
                dialog.activateWindow()
                assert QTest.qWaitForWindowActive(dialog, 2000)
                if close == "escape":
                    _key(dialog.focusWidget() or dialog, Qt.Key.Key_Escape)
                else:
                    getattr(dialog, close)()
                _settle()
                assert not dialog.isVisible()
                # The platform gives the activation back to the window when
                # its dialog closes; the one without a screen does not, so
                # the test does what the platform does. What is under test
                # is that the shortcut needs no particular widget of it.
                # (activateWindow() would do nothing: the hidden dialog,
                # a transient of the window, still counts as active.)
                w.window.windowHandle().requestActivate()
                _settle()
                assert QTest.qWaitForWindowActive(w.window, 2000)
                target = QApplication.focusWidget() or w.window
                _key(target, Qt.Key.Key_K, Qt.KeyboardModifier.ControlModifier)
                assert search.isVisible(), close
                search.close()
                _settle()
                dialog.deleteLater()

    def test_again_with_it_open_selects_what_is_typed(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            QTest.keyClicks(search.text_box, "zoom")
            _key(search.text_box, Qt.Key.Key_K,
                 Qt.KeyboardModifier.ControlModifier)
            assert search.isVisible()
            assert search.text_box.selectedText() == "zoom"


class TestTypingAndMoving:
    """RF-11, RF-17, RF-22 and RF-23."""

    def test_the_list_follows_what_is_typed_and_the_first_is_selected(self):
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            assert _names(search.shown()) == NAMES_EN
            assert search.current() is search.shown()[0]
            QTest.keyClicks(search.text_box, "ex")
            assert _names(search.shown()) == ["Export DXF...", "Exit",
                                              "Zoom Extents", "Text Size"]
            assert search.current().name == "Export DXF..."
            assert search.results.count() == 4

    def test_arrows_and_pages_move_the_selection_not_the_cursor(self):
        from PySide6.QtCore import Qt
        with _search() as (w, search):
            search.open()
            _key(search.text_box, Qt.Key.Key_Down)
            _key(search.text_box, Qt.Key.Key_Down)
            assert search.current().name == NAMES_EN[2]
            _key(search.text_box, Qt.Key.Key_Up)
            assert search.current().name == NAMES_EN[1]
            _key(search.text_box, Qt.Key.Key_PageDown)
            down = search.results.currentRow()
            assert down > 2
            _key(search.text_box, Qt.Key.Key_PageUp)
            assert search.results.currentRow() < down
            assert QApplication.focusWidget() is search.text_box

    def test_the_empty_state_and_the_hint_in_both_languages(self):
        from PySide6.QtTest import QTest
        for lang, hint, empty in (
                ("en", "Type the name of a command",
                 "No command matches. Try fewer letters."),
                ("es", "Escribe el nombre de una orden",
                 "Ninguna orden coincide. Prueba con menos letras.")):
            with _search(lang) as (w, search):
                search.open()
                assert search.text_box.placeholderText() == hint
                assert search.empty.isHidden()
                QTest.keyClicks(search.text_box, "qwerty")
                assert search.shown() == []
                assert search.results.isHidden()
                assert not search.empty.isHidden()
                assert search.empty.text() == empty
                # Enter with nothing to run does nothing and closes nothing
                from PySide6.QtCore import Qt
                _key(search.text_box, Qt.Key.Key_Return)
                assert search.isVisible() and w.ran == []

    def test_spanish_and_english_names_in_the_open_search(self):
        from PySide6.QtTest import QTest
        with _search("es") as (w, search):
            search.open()
            QTest.keyClicks(search.text_box, "calculo")
            assert [e.action for e in search.shown()] == [w.acts["compute"]]
            search.text_box.clear()
            QTest.keyClicks(search.text_box, "compute")
            assert search.shown() == []     # not a name in either language
            search.text_box.clear()
            QTest.keyClicks(search.text_box, "calculation")
            assert [e.action for e in search.shown()] == [w.acts["compute"]]


class TestClosing:
    """RF-18, RF-19 and RF-20."""

    def test_escape_closes_only_the_search(self):
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QKeySequence, QShortcut
        with _search() as (w, search):
            heard = []
            esc = QShortcut(QKeySequence(Qt.Key.Key_Escape), w.window)
            esc.activated.connect(lambda: heard.append("escape"))
            w.field.setText("kept")
            search.open()
            _key(search.text_box, Qt.Key.Key_Escape)
            _settle()
            assert not search.isVisible()
            assert heard == [] and w.ran == []
            assert w.field.text() == "kept"
            # the field had the focus, and has it again
            assert QApplication.focusWidget() is w.field

    def test_a_click_outside_closes_it_without_running(self):
        from PySide6.QtCore import QPoint, Qt
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            outside = search.mapFromGlobal(
                w.window.mapToGlobal(QPoint(5, w.window.height() - 5)))
            QTest.mouseClick(search, Qt.MouseButton.LeftButton,
                             Qt.KeyboardModifier.NoModifier, outside)
            _settle()
            assert not search.isVisible() and w.ran == []

    def test_the_application_going_inactive_closes_it(self):
        from PySide6.QtCore import Qt
        with _search() as (w, search):
            search.open()
            w.app.applicationStateChanged.emit(
                Qt.ApplicationState.ApplicationInactive)
            assert not search.isVisible() and w.ran == []

    def test_the_focus_goes_to_the_window_if_its_widget_is_gone(self):
        from PySide6.QtCore import Qt
        with _search() as (w, search):
            search.open()
            w.field.hide()
            _key(search.text_box, Qt.Key.Key_Escape)
            _settle()
            focus = QApplication.focusWidget()
            assert focus is None or focus.window() is w.window
            assert focus is not w.field

    def test_nothing_is_modal(self):
        with _search() as (w, search):
            search.open()
            assert not search.isModal()
            assert QApplication.activeModalWidget() is None


# ======================================================================
# Running, and what each row says (RF-12–RF-16, RF-24)
# ======================================================================
class TestRunning:
    def test_enter_runs_once_after_closing(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            QTest.keyClicks(search.text_box, "zoom all")
            assert search.current().action is w.acts["zoom_all"]
            seen = []
            w.acts["zoom_all"].triggered.connect(
                lambda: seen.append(search.isVisible()))
            _key(search.text_box, Qt.Key.Key_Return)
            _settle()
            assert w.ran == ["zoom_all"]
            assert seen == [False]          # closed before it ran

    def test_a_click_runs_it(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            QTest.keyClicks(search.text_box, "new")
            rect = search.results.visualItemRect(search.results.item(0))
            QTest.mouseClick(search.results.viewport(),
                             Qt.MouseButton.LeftButton,
                             Qt.KeyboardModifier.NoModifier, rect.center())
            _settle()
            assert w.ran == ["new"] and not search.isVisible()

    def test_a_checkable_one_changes_as_from_its_menu(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            QTest.keyClicks(search.text_box, "toolbar")
            _key(search.text_box, Qt.Key.Key_Return)
            _settle()
            assert not w.acts["toolbar"].isChecked()

    def test_a_disabled_one_does_not_run_and_the_search_stays(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            QTest.keyClicks(search.text_box, "calculation")
            assert not search.current().enabled
            _key(search.text_box, Qt.Key.Key_Return)
            _settle()
            assert w.ran == [] and search.isVisible()
            assert search.text_box.text() == "calculation"
            assert search.current().action is w.acts["compute"]
            assert search.run_current() is False

    def test_an_action_gone_before_it_runs_is_not_run(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _search() as (w, search):
            search.open()
            QTest.keyClicks(search.text_box, "one.ogrsb")
            QTest.keyClick(search.text_box, Qt.Key.Key_Return)
            # the menu filled itself again and deleted it, before it ran
            from shiboken6 import delete
            for act in w.m_recent.actions():
                delete(act)
            _settle()
            assert w.ran == []


class TestWhatEachRowSays:
    def _row(self, search, name, width=520):
        from PySide6.QtGui import QFontMetrics
        [entry] = [e for e in search.shown()
                   if e.name == name or e.action is name]
        row = search.shown().index(entry)
        texts = search.delegate().texts(
            entry, width, QFontMetrics(search.results.font()))
        return entry, row, texts

    def test_the_reason_of_a_disabled_one_and_its_tooltip(self):
        with _search("es") as (w, search):
            search.open()
            entry, row, texts = self._row(search, "Ejecutar cálculo")
            assert texts["reason"] == "Define antes un modelo."
            assert texts["name"] == "Ejecutar cálculo"
            assert texts["path"] == "Análisis"
            tip = search.results.item(row).toolTip()
            for part in ("Ejecutar cálculo", "Análisis",
                         "Define antes un modelo.", entry.shortcut):
                assert part in tip
            # two lines: the name, and why under it
            one = search.results.sizeHintForRow(0)
            assert search.results.sizeHintForRow(row) > one

    def test_a_disabled_one_without_a_reason_says_so(self):
        for lang, said in (("en", "Not available now."),
                           ("es", "No disponible ahora.")):
            with _search(lang) as (w, search):
                w.acts["options"].setEnabled(False)       # no status tip
                search.open()
                name = "Options..." if lang == "en" else "Opciones..."
                entry = [e for e in search.shown()
                         if e.action is w.acts["options"]][0]
                _, _, texts = self._row(search, w.acts["options"])
                assert entry.reason == "" and texts["reason"] == said, lang
                assert name == entry.name

    def test_an_enabled_one_says_no_reason_even_with_a_status_tip(self):
        """RF-30: OGR InfraBlock's ``gate`` keeps what an enabled action
        does in its status tip."""
        with _search() as (w, search):
            w.acts["open"].setStatusTip("Open a project from a file.")
            search.open()
            entry, _, texts = self._row(search, "Open...")
            assert entry.enabled and entry.reason == ""
            assert texts["reason"] == ""

    def test_the_check_mark_of_a_checked_one(self):
        with _search() as (w, search):
            search.open()
            assert self._row(search, "Show Toolbar")[2]["mark"] == "✓"
            assert self._row(search, "Zoom All")[2]["mark"] == ""

    def test_what_does_not_fit_is_cut_and_whole_in_the_tooltip(self):
        with _search() as (w, search):
            w.acts["text_size"].setText(
                "A Very Long Name That Will Not Fit In The Narrow Row " * 3)
            search.open()
            entry = [e for e in search.shown()
                     if e.action is w.acts["text_size"]][0]
            _, row, texts = self._row(search, entry.name, width=200)
            assert texts["name"].endswith("…")
            assert entry.name in search.results.item(row).toolTip()

    def test_the_colours_come_from_the_theme_in_both(self):
        from PySide6.QtGui import QColor
        from ogr_ui.themes import theme_color
        for theme in ("light", "dark"):
            with _theme(theme), _search() as (w, search):
                search.open()
                d = search.delegate()
                pal = search.results.palette()
                off = [e for e in search.shown() if not e.enabled][0]
                on = [e for e in search.shown() if e.enabled][0]
                c_off = d.colours(off, False, pal)
                c_on = d.colours(on, False, pal)
                assert c_off["name"] == QColor(theme_color("disabled", theme))
                assert c_off["rest"] == QColor(theme_color("muted", theme))
                assert c_on["name"] != c_off["name"]
                # the empty state reads the muted role too
                assert theme_color("muted", theme) in \
                    search.empty.styleSheet()


class TestTheRoomItTakes:
    """RF-24: inside the window and its screen."""

    def _inside(self, search, window):
        """Inside the window, and inside the screen when the window is
        (the screen without a display is 800 × 800)."""
        from PySide6.QtCore import QRect
        frame = QRect(window.mapToGlobal(window.rect().topLeft()),
                      window.size())
        mine = QRect(search.pos(), search.size())
        assert frame.contains(mine), (frame, mine)
        area = window.screen().availableGeometry()
        assert area.contains(mine) or not area.contains(frame), (area, mine)

    def test_at_1366_by_768_in_spanish(self):
        with _search("es") as (w, search):
            w.window.resize(1366, 768)
            w.window.move(w.window.screen().availableGeometry().topLeft())
            _settle()
            search.open()
            self._inside(search, w.window)
            assert search.width() <= 640
            assert search.results.isVisible()

    def test_in_a_narrow_short_window(self):
        with _search() as (w, search):
            w.window.resize(400, 300)
            _settle()
            search.open()
            self._inside(search, w.window)
            assert search.width() < 400

    def test_inside_the_screen_when_the_window_is_out_of_it(self):
        with _search() as (w, search):
            area = w.window.screen().availableGeometry()
            w.window.resize(600, 400)
            w.window.move(area.right() - 300, area.top() + 10)
            _settle()
            search.open()
            from PySide6.QtCore import QRect
            assert area.contains(QRect(search.pos(), search.size()))


class TestQuickEnough:
    def test_three_hundred_actions_in_under_400_ms(self):
        import time
        from PySide6.QtGui import QAction
        with _search() as (w, search):
            for i in range(30):
                menu = w.window.menuBar().addMenu("Menu %d" % i)
                for j in range(10):
                    menu.addAction(QAction("Command %d.%d" % (i, j), menu))
            start = time.perf_counter()
            search.open()
            _settle()
            took = time.perf_counter() - start
            assert len(search.shown()) >= 300
            assert took < 0.4, took


# ======================================================================
# What OGR InfraBlock added (RF-27–RF-30)
# ======================================================================
class TestALooseLastLetter:
    """RF-27: «calculo» finds «Calcular» (S-001 and I-001, T31)."""

    def test_calculo_finds_calcular_after_the_exact_ones(self):
        from PySide6.QtGui import QAction
        from ogr_ui.command_search import entries, matching
        with _spanish(), _window() as w:
            calcular = QAction("Calcular", w.window)
            w.m_view.addAction(calcular)
            hits = [e.action for e in matching(entries(w.window), "calculo")]
            # «Ejecutar cálculo» holds it whole; «Calcular» only cut
            assert hits == [w.acts["compute"], calcular]

    def test_short_words_are_not_cut(self):
        from ogr_ui.command_search import entries, matching
        with _language("en"), _window() as w:
            assert matching(entries(w.window), "zoox") == []
            assert matching(entries(w.window), "dxfx") == []


class TestTheEnglishKeyOfAnAction:
    """RF-28: ``tr_key`` before the dictionary."""

    def test_the_property_wins(self):
        from ogr_ui.command_search import TR_KEY, entries, matching
        with _spanish(), _window() as w:
            w.acts["compute"].setProperty(TR_KEY, "&Compute")
            [entry] = [e for e in entries(w.window)
                       if e.action is w.acts["compute"]]
            assert entry.english == ("Compute",)
            assert [e.action for e in matching(entries(w.window),
                                               "compute")] == \
                [w.acts["compute"]]

    def test_an_empty_property_is_no_property(self):
        from ogr_ui.command_search import TR_KEY, entries
        with _spanish(), _window() as w:
            w.acts["compute"].setProperty(TR_KEY, "")
            [entry] = [e for e in entries(w.window)
                       if e.action is w.acts["compute"]]
            assert entry.english == ("Run Calculation",)

    def test_the_search_action_has_its_own(self):
        from ogr_ui import command_search
        with _spanish(), _window() as w:
            act = command_search.install(w.window).action
            assert act.property(command_search.TR_KEY) == "Find Command..."


class TestTheHelperForTests:
    """RF-29: ``ogr_ui.testing.commands``, what T31 of S-001 and I-001
    checks, with the keyboard only."""

    def test_the_t31_of_the_block_programs(self):
        from PySide6.QtWidgets import QDialog
        from ogr_ui.testing import commands
        with _search("es") as (w, search):
            # found without opening anything
            assert commands.names(commands.find(w.window, "calculo")) == \
                ["Ejecutar cálculo"]
            assert commands.names(commands.find(w.window, "calculation")) \
                == ["Ejecutar cálculo"]
            # a recent file
            assert "one.ogrsb" in commands.names(commands.find(w.window, ""))
            # typed in the open search
            shown = commands.type_in(w.window, "calculo")
            assert search.isVisible()
            assert [(e.name, e.enabled, e.reason) for e in shown] == \
                [("Ejecutar cálculo", False, "Define antes un modelo.")]
            # disabled: not run, the search stays
            assert commands.choose(w.window, "Ejecutar cálculo") is False
            assert w.ran == [] and search.isVisible()
            # Escape closes only the search
            commands.escape(w.window)
            assert not search.isVisible()
            assert QApplication.focusWidget() is w.field
            # an enabled one runs
            commands.type_in(w.window, "nuevo")
            assert commands.choose(w.window, "Nuevo") is True
            assert w.ran == ["new"]
            # Ctrl+K after a dialog
            dialog = QDialog(w.window)
            dialog.show()
            dialog.reject()
            w.window.windowHandle().requestActivate()
            _settle()
            commands.press_ctrl_k(QApplication.focusWidget() or w.window)
            assert search.isVisible()
            assert commands.shown(w.window) == search.shown()
            commands.escape(w.window)
            assert commands.shown(w.window) == []
            dialog.deleteLater()

    def test_choose_what_is_not_shown(self):
        from ogr_ui.testing import commands
        with _search() as (w, search):
            assert commands.choose(w.window, "New") is False   # closed
            commands.open_search(w.window)
            commands.type_in(w.window, "zoom")
            assert commands.choose(w.window, "New") is False
            assert search.isVisible()


# ======================================================================
# 0.2.4 (spec 010): words to find an action by, and the magnifier that
# follows a theme changed live
# ======================================================================
def _words_window(w):
    """The test's window with «Import Joints...» in File, found by «CSV»
    and «stereonet» (both in the test's Spanish, ``SPANISH``)."""
    from PySide6.QtGui import QAction
    from ogr_ui.command_search import SEARCH_WORDS
    from ogr_ui.i18n import tr
    act = QAction(tr("Import Joints..."), w.window)
    act.setProperty(SEARCH_WORDS, ["CSV", "stereonet"])
    w.m_file.addAction(act)
    return act


class TestSearchWords:
    """Spec 010, RF-1 to RF-10 (R01-19 of OGR SupraBlock)."""

    def test_a_list_found_in_english_and_by_its_translation(self):
        from ogr_ui.command_search import entries, matching
        with _spanish(), _window() as w:
            act = _words_window(w)
            found = entries(w.window)
            for typed in ("csv", "CSV", "stereonet", "estereografica",
                          "Estereográfica"):
                assert [e.action for e in matching(found, typed)] == [act], \
                    typed

    def test_one_text_with_several_words(self):
        from ogr_ui.command_search import SEARCH_WORDS, entries, matching
        with _language("en"), _window() as w:
            act = _words_window(w)
            act.setProperty(SEARCH_WORDS, "CSV stereonet")
            found = entries(w.window)
            assert [e.action for e in matching(found, "stereonet")] == [act]
            assert [e.action for e in matching(found, "csv")] == [act]

    def test_the_name_and_the_words_together(self):
        from ogr_ui.command_search import entries, matching
        with _spanish(), _window() as w:
            act = _words_window(w)
            found = entries(w.window)
            assert [e.action for e in matching(found, "importar csv")] == \
                [act]
            assert [e.action for e in matching(found, "import csv")] == \
                [act]
            # a word in neither: nothing
            assert matching(found, "importar dxf") == []

    def test_after_everything_found_by_the_name(self):
        from PySide6.QtGui import QAction
        from ogr_ui.command_search import SEARCH_WORDS, entries, matching
        with _spanish(), _window() as w:
            act = _words_window(w)
            act.setProperty(SEARCH_WORDS, ["calcula", "Zoom"])
            calcular = QAction("Calcular", w.window)
            w.m_view.addAction(calcular)
            found = entries(w.window)
            hits = [e.action for e in matching(found, "calculo")]
            # the words are not cut by their last letter (RF-6)
            assert act not in hits
            hits = [e.action for e in matching(found, "calcula")]
            # «Calcular» by its name, «Ejecutar cálculo» by its name less a
            # letter (RF-27 of spec 007), and only then by the words
            assert hits == [calcular, w.acts["compute"], act], hits
            hits = [e.action for e in matching(found, "zoom")]
            assert hits[-1] is act
            assert w.acts["zoom_all"] in hits[:-1]

    def test_the_order_of_the_menus_among_them(self):
        from PySide6.QtGui import QAction
        from ogr_ui.command_search import SEARCH_WORDS, entries, matching
        with _language("en"), _window() as w:
            first = QAction("Alpha", w.window)
            first.setProperty(SEARCH_WORDS, "sheet")
            w.m_file.insertAction(w.acts["new"], first)
            second = QAction("Beta", w.window)
            second.setProperty(SEARCH_WORDS, "sheet")
            w.m_view.addAction(second)
            found = entries(w.window)
            assert [e.action for e in matching(found, "sheet")] == \
                [first, second]

    def test_never_shown(self):
        from ogr_ui.command_search import entries, matching
        from ogr_ui.testing import commands
        with _spanish(), _window() as w:
            act = _words_window(w)
            [entry] = [e for e in entries(w.window) if e.action is act]
            assert entry.names == ("Importar juntas...", "Import Joints...")
            assert set(entry.words) >= {"CSV", "stereonet", "estereográfica"}
            assert commands.names(commands.find(w.window, "csv")) == \
                ["Importar juntas..."]
            assert [e.name for e in matching(entries(w.window), "csv")] == \
                ["Importar juntas..."]

    def test_not_in_the_row_or_its_tooltip(self):
        from PySide6.QtGui import QFontMetrics
        with _search("es") as (w, search):
            _words_window(w)
            search.open()
            search.text_box.setText("csv")
            [entry] = search.shown()
            texts = search.delegate().texts(
                entry, 520, QFontMetrics(search.results.font()))
            tip = search.results.item(0).toolTip()
            for shown in list(texts.values()) + [tip]:
                for word in ("CSV", "stereonet", "estereográfica"):
                    assert word not in (shown or ""), (word, shown)

    def test_a_disabled_one_with_its_reason(self):
        from ogr_ui.command_search import entries, matching
        from ogr_ui.disabled_reasons import gate
        with _spanish(), _window() as w:
            act = _words_window(w)
            gate(act, False, "Abre antes un proyecto.")
            [entry] = matching(entries(w.window), "csv")
            assert entry.action is act
            assert not entry.enabled
            assert entry.reason == "Abre antes un proyecto."

    def test_what_is_not_words_is_left_out(self):
        from ogr_ui.command_search import SEARCH_WORDS, entries, matching
        with _language("en"), _window() as w:
            act = _words_window(w)
            for bad in ("", "   ", 3, [], [""], [4, None], {"a": "csv"}):
                act.setProperty(SEARCH_WORDS, bad)
                [entry] = [e for e in entries(w.window) if e.action is act]
                assert entry.words == (), bad
                assert matching(entries(w.window), "csv") == [], bad
                assert [e.action for e in matching(entries(w.window),
                                                   "joints")] == [act]
            # the texts of a list kept, what is not one left out
            act.setProperty(SEARCH_WORDS, ["CSV", 4, ""])
            [entry] = [e for e in entries(w.window) if e.action is act]
            assert entry.words == ("CSV",)

    def test_never_the_status_tip(self):
        from ogr_ui.command_search import SEARCH_WORDS, entries, matching
        with _language("en"), _window() as w:
            act = _words_window(w)
            act.setProperty(SEARCH_WORDS, None)
            act.setStatusTip("Joint orientations from a CSV table.")
            w.acts["compute"].setStatusTip("Needs a CSV table.")
            assert matching(entries(w.window), "csv") == []
            assert matching(entries(w.window), "orientations") == []


def _lightness(qicon):
    """The mean lightness of the opaque pixels of ``qicon`` at 32 × 32."""
    image = qicon.pixmap(32, 32).toImage()
    total = count = 0
    for y in range(image.height()):
        for x in range(image.width()):
            c = image.pixelColor(x, y)
            if c.alpha() > 128:
                total += c.lightness()
                count += 1
    assert count, "an empty icon"
    return total / count


class TestTheIconFollowsTheTheme:
    """Spec 010, RF-11 and RF-12 (OGR InfraBlock, I-001 T33): the
    magnifier is made again when the theme changes live."""

    def _check(self, shown):
        from ogr_ui import command_search
        from ogr_ui.resources.icons import icon
        from ogr_ui.themes import apply_theme
        with _language("en"), _window() as w, _theme("light"):
            search = command_search.install(w.window)
            if shown:
                w.window.show()
            _settle()
            assert _lightness(search.action.icon()) < 128
            apply_theme(w.app, "dark")
            _settle()
            assert _lightness(search.action.icon()) > 128
            assert search.action.icon().pixmap(32, 32).toImage() == \
                icon("find_command").pixmap(32, 32).toImage()
            apply_theme(w.app, "light")
            _settle()
            assert _lightness(search.action.icon()) < 128
            assert search.action.icon().pixmap(32, 32).toImage() == \
                icon("find_command").pixmap(32, 32).toImage()

    def test_with_the_window_shown(self):
        self._check(shown=True)

    def test_with_the_window_not_shown_yet(self):
        self._check(shown=False)
