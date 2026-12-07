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
        self.window.hide()
        self.window.deleteLater()
        self.app.processEvents()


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
