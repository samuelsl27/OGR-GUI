# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
The command search (:mod:`ogr_ui.command_search`) as a program's tests
drive it: with the keyboard, without a mouse and without a screen.

0.2.1 (spec 007, RF-29), asked for by OGR InfraBlock for its T31 and used
the same by OGR SupraBlock: find «calculo», see that a recent file is
there, that a disabled command says why and does not run, that Escape
closes only the search, and that Ctrl+K answers after a dialog. A
program's test reads, for example::

    from ogr_ui.testing import commands
    assert commands.names(commands.find(window, "calculo")) == ["Calcular"]
    shown = commands.type_in(window, "calculo")     # the search, open
    assert commands.choose(window, "Calcular")      # Enter: it runs
    commands.escape(window)                         # closes only it

Every function takes the program's main window, where
:func:`ogr_ui.command_search.install` put the search (it is installed
here if it was not). Each turns the event loop as much as the search needs
(the command it runs, the focus it gives back), so a test reads the result
right after.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

from ogr_ui import command_search


def _settle() -> None:
    from PySide6.QtWidgets import QApplication
    for _ in range(3):
        QApplication.processEvents()


def _key(widget, key, modifier=None) -> None:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    QTest.keyClick(widget, key, modifier or Qt.KeyboardModifier.NoModifier)
    _settle()


def search_of(window):
    """The search of ``window`` (installed now if it was not)."""
    return command_search.install(window)


def find(window, text: str) -> list:
    """What the search finds for ``text`` in ``window``, read from its menu
    bar as it is now, without opening anything: a list of
    :class:`~ogr_ui.command_search.CommandEntry` (``name``, ``enabled``,
    ``reason``, ``path``, ``action``...)."""
    return command_search.matching(
        command_search.entries(window, exclude=[search_of(window).action]),
        text)


def names(found) -> list:
    """The names of a list of entries, as the search shows them."""
    return [entry.name for entry in found]


def press_ctrl_k(widget) -> None:
    """Ctrl+K on ``widget`` (a widget of the window, or the window), as
    the user presses it."""
    from PySide6.QtCore import Qt
    _key(widget, Qt.Key.Key_K, Qt.KeyboardModifier.ControlModifier)


def open_search(window):
    """Open the search of ``window`` as its menu entry does, and return it."""
    search = search_of(window)
    search.action.trigger()
    _settle()
    return search


def type_in(window, text: str) -> list:
    """Open the search if it is closed, replace what is typed with ``text``
    with the keyboard, and return what it shows, in its order."""
    from PySide6.QtTest import QTest
    search = search_of(window)
    if not search.isVisible():
        open_search(window)
    search.text_box.clear()
    QTest.keyClicks(search.text_box, text)
    _settle()
    return search.shown()


def shown(window) -> list:
    """What the open search shows now (empty when it is closed)."""
    search = search_of(window)
    return search.shown() if search.isVisible() else []


def choose(window, name: str) -> bool:
    """Select the first entry shown called ``name`` and press Enter in the
    search. True when it ran (the search closed to run it); False when
    the entry is disabled (the search stays open) or not shown."""
    from PySide6.QtCore import Qt
    search = search_of(window)
    rows = [i for i, e in enumerate(search.shown()) if e.name == name]
    if not search.isVisible() or not rows:
        return False
    search.results.setCurrentRow(rows[0])
    _key(search.text_box, Qt.Key.Key_Return)
    return not search.isVisible()


def escape(window) -> None:
    """Escape in the open search."""
    from PySide6.QtCore import Qt
    search = search_of(window)
    if search.isVisible():
        _key(search.text_box, Qt.Key.Key_Escape)
