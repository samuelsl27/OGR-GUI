# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
The command search: Ctrl+K, type part of a command's name, Enter runs it.

0.2.1 (spec 007), asked for by OGR SupraBlock (S-001, RF-28) and OGR
InfraBlock (I-001, RF-3): no program of the suite had one, and to reach a
command one had to know its menu. It finds, by its name in the active
language or in English, with no regard to case, accents or the ``&`` of an
access key, every action of the window's REAL menu bar, submenus and
dynamic entries included; a disabled one is listed with its reason
(:func:`ogr_ui.disabled_reasons.gate`) and is not run.

A program puts it in its main window with one call, and the action it gets
back in the menu it chooses (rule 3)::

    from ogr_ui import command_search
    search = command_search.install(window)
    view_menu.addAction(search.action)      # «Find Command...», Ctrl+K

The piece knows nothing of the program: it reads the menu bar. What it
reads is :func:`entries`, and what it finds :func:`matching`; a program's
tests can call both without opening anything.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable

from ogr_ui.i18n import english_keys

#: Between the titles of the menus that lead to an action.
PATH_SEPARATOR = " › "


def plain(text: str) -> str:
    """The text of an action or a menu as it reads: what comes before a
    tab (Qt's ``"Open\\tCtrl+O"``), without the ``&`` of its access key,
    and ``&&`` as one ``&``."""
    text = (text or "").split("\t", 1)[0]
    return re.sub(r"&(.)", r"\1", text).rstrip("&").strip()


def fold(text: str) -> str:
    """``text`` as the search compares it: :func:`plain`, without accents
    (NFKD without its combining marks: «Cálculo» is «calculo», and «ñ» is
    «n»), case folded, its runs of spaces one space."""
    text = unicodedata.normalize("NFKD", plain(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.casefold().split())


@dataclass(frozen=True, eq=False)
class CommandEntry:
    """One action the search offers, as it was when it was read.

    ``name`` is its text in the active language, plain; ``english`` the
    English names that give it (none in English, or for a name with no key,
    a recent file); ``path`` the titles of the menus that lead to it;
    ``shortcut`` its key sequence in the platform's text, or ``""``;
    ``reason`` why it is disabled, or ``""`` while it is enabled.
    """

    action: object
    name: str
    english: tuple = ()
    path: tuple = ()
    shortcut: str = ""
    enabled: bool = True
    reason: str = ""
    checkable: bool = False
    checked: bool = False

    @property
    def names(self) -> tuple:
        """Every name it is found by: the shown one, then the English."""
        return (self.name,) + tuple(n for n in self.english if n != self.name)

    @property
    def where(self) -> str:
        """The path written out: «File › Open Recent»."""
        return PATH_SEPARATOR.join(self.path)


def _english(raw: str, back: dict) -> tuple:
    keys = back.get(raw) or back.get(plain(raw)) or ()
    return tuple(dict.fromkeys(plain(k) for k in keys))


def entries(window, exclude: Iterable = ()) -> list:
    """What the search offers in ``window``: a :class:`CommandEntry` for
    each action of its menu bar, in menu order.

    Every menu is asked to fill itself first, as when it drops down
    (``aboutToShow``): the recent files of a program exist only then. Its
    submenus are walked after it, since filling may create them. Left out:
    separators and the entries that open a submenu (as
    :func:`ogr_ui.testing.menus.menu_actions`), actions with no text, the
    invisible ones and those of an invisible menu, those in ``exclude``,
    and the second place of an action that is in two. An action in a
    disabled menu cannot be reached: it is listed disabled, with the
    menu's reason when it has none of its own.
    """
    from PySide6.QtGui import QKeySequence
    back = english_keys()
    skip = {id(a) for a in exclude}
    seen: set = set()
    found: list = []

    def walk(menu, path, blocked, blocked_reason):
        menu.aboutToShow.emit()
        for act in menu.actions():
            if act.isSeparator() or not act.isVisible():
                continue
            sub = act.menu()
            if sub is not None:
                off = blocked or not act.isEnabled()
                why = blocked_reason or (act.statusTip()
                                         if not act.isEnabled() else "")
                walk(sub, path + (plain(sub.title() or act.text()),),
                     off, why)
                continue
            if not act.text() or id(act) in skip or id(act) in seen:
                continue
            seen.add(id(act))
            enabled = act.isEnabled() and not blocked
            reason = ""
            if not enabled:
                own = act.statusTip() if not act.isEnabled() else ""
                reason = own or blocked_reason
            found.append(CommandEntry(
                action=act, name=plain(act.text()),
                english=_english(act.text(), back), path=path,
                shortcut=act.shortcut().toString(
                    QKeySequence.SequenceFormat.NativeText),
                enabled=enabled, reason=reason,
                checkable=act.isCheckable(), checked=act.isChecked()))

    for act in window.menuBar().actions():
        sub = act.menu()
        if sub is None or not act.isVisible():
            continue
        walk(sub, (plain(sub.title() or act.text()),),
             not act.isEnabled(),
             act.statusTip() if not act.isEnabled() else "")
    return found


def _rank(name: str, query: str) -> int:
    """0: the name starts with what was typed; 1: a word of it does; 2:
    it is somewhere else."""
    if name.startswith(query):
        return 0
    at = name.find(query)
    while at > 0:
        if not name[at - 1].isalnum():
            return 1
        at = name.find(query, at + 1)
    return 2


def matching(found: Iterable, text: str) -> list:
    """The entries of ``found`` whose shown name or one of whose English
    names holds every word of ``text``, in any order, folded
    (:func:`fold`). First those whose name starts with ``text``, then
    those with a word that does, then the rest; each group in the order of
    ``found``. With nothing typed, all of them as they are."""
    query = fold(text)
    found = list(found)
    if not query:
        return found
    words = query.split()
    ranked = []
    for entry in found:
        best = None
        for name in entry.names:
            name = fold(name)
            if all(w in name for w in words):
                r = _rank(name, query)
                best = r if best is None else min(best, r)
        if best is not None:
            ranked.append((best, entry))
    ranked.sort(key=lambda pair: pair[0])   # stable: menu order kept
    return [entry for _, entry in ranked]
