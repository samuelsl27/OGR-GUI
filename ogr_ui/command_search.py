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

0.2.4 (spec 010). A program may give an action words to find it by, in
English, which the search looks for after the names and never shows
(:data:`SEARCH_WORDS`; R01-19 of OGR SupraBlock: «CSV» did not find
«Import Joints...»). And the magnifier of the search's action is made
again when the theme changes live (OGR InfraBlock, I-001 T33): it kept
the colour of the theme it was made in, black on the dark bar.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable

from PySide6.QtCore import QEvent, QPoint, QRect, QSize, Qt, QTimer
from PySide6.QtGui import (QAction, QColor, QGuiApplication, QKeySequence,
                           QPalette)
from PySide6.QtWidgets import (QApplication, QFrame, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QStyle,
                               QStyledItemDelegate, QStyleOptionViewItem,
                               QVBoxLayout)
from shiboken6 import isValid

from ogr_ui.i18n import english_keys, tr
from ogr_ui.resources.icons import icon
from ogr_ui.themes import theme_color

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
    #: Spec 010: the words to find it by (:data:`SEARCH_WORDS`), in
    #: English and in the active language; never shown, nor in ``names``.
    words: tuple = ()

    @property
    def names(self) -> tuple:
        """Every name it is found by: the shown one, then the English."""
        return (self.name,) + tuple(n for n in self.english if n != self.name)

    @property
    def where(self) -> str:
        """The path written out: «File › Open Recent»."""
        return PATH_SEPARATOR.join(self.path)


#: The property a program may give an action with its English ``tr()``
#: key (spec 007, RF-28, asked for by OGR InfraBlock).
TR_KEY = "tr_key"


#: The property a program may give an action with words to find it by
#: after its name (spec 010, asked for by OGR SupraBlock, R01-19): one
#: English text, or a list of them, each translated by ``tr()`` too.
SEARCH_WORDS = "search_words"


def _search_words(act) -> tuple:
    """The words of ``act`` (:data:`SEARCH_WORDS`): each text in English
    and in the active language, plain, once each. What is not a text or a
    list of texts is no words (RF-9)."""
    own = act.property(SEARCH_WORDS)
    if isinstance(own, str):
        own = [own]
    if not isinstance(own, (list, tuple)):
        return ()
    found = []
    for text in own:
        if not isinstance(text, str) or not plain(text):
            continue
        found += [plain(text), plain(tr(text))]
    return tuple(dict.fromkeys(found))


def _english(act, back: dict) -> tuple:
    """The English names of ``act``: its :data:`TR_KEY` if it has one,
    else the keys whose translation is its text (RF-9)."""
    own = act.property(TR_KEY)
    if isinstance(own, str) and own.strip():
        return (plain(own),)
    raw = act.text()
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
                english=_english(act, back), path=path,
                shortcut=act.shortcut().toString(
                    QKeySequence.SequenceFormat.NativeText),
                enabled=enabled, reason=reason,
                checkable=act.isCheckable(), checked=act.isChecked(),
                words=_search_words(act)))

    for act in window.menuBar().actions():
        sub = act.menu()
        if sub is None or not act.isVisible():
            continue
        walk(sub, (plain(sub.title() or act.text()),),
             not act.isEnabled(),
             act.statusTip() if not act.isEnabled() else "")
    return found


#: RF-27: a typed word this long or longer is also looked for without its
#: last letter («calculo» finds «Calcular»).
LOOSE_FROM = 5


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
    those with a word that does, then the rest, then those found only
    with a word of :data:`LOOSE_FROM` letters or more cut by its last
    letter (RF-27), and last those whose words are each in one of its names
    or in its :data:`SEARCH_WORDS`, never cut (spec 010); each group in
    the order of ``found``. With nothing typed, all of them as they
    are."""
    query = fold(text)
    found = list(found)
    if not query:
        return found
    words = query.split()
    ranked = []
    for entry in found:
        best = None
        extra = " | ".join(fold(w) for w in entry.words)
        for name in entry.names:
            name = fold(name)
            if all(w in name for w in words):
                r = _rank(name, query)
            elif all(w in name or (len(w) >= LOOSE_FROM and w[:-1] in name)
                     for w in words):
                r = 3                                   # RF-27: after all
            elif extra and all(w in name or w in extra for w in words):
                r = 4                                   # spec 010: after RF-27
            else:
                continue
            best = r if best is None else min(best, r)
        if best is not None:
            ranked.append((best, entry))
    ranked.sort(key=lambda pair: pair[0])   # stable: menu order kept
    return [entry for _, entry in ranked]


# ======================================================================
# The search on the screen
# ======================================================================
#: At most this wide, and as many rows before the list scrolls.
WIDTH = 640
ROWS = 12
#: From the edges of the window, and inside the frame (the 4 px ramp, D-3).
MARGIN = 16
PADDING = 8


class RowDelegate(QStyledItemDelegate):
    """Paints one entry: its check mark, its name, the menus that lead
    to it, its shortcut at the right and, under it when it is
    disabled, why; each part cut with «…» to the room it has."""

    MARK = "✓"

    def __init__(self, search):
        # Its search is found through Qt (the list's parent), not kept in
        # an attribute: the two would hold each other in a cycle only the
        # collector frees, perhaps on another thread (see gc_guard).
        super().__init__(search.results)

    def entry(self, index):
        search = self.parent().parentWidget() if self.parent() else None
        shown = search.shown() if search is not None else []
        row = index.row()
        return shown[row] if 0 <= row < len(shown) else None

    @staticmethod
    def reason(entry) -> str:
        """Why it cannot run: its own reason, or RF-13's."""
        if entry.enabled:
            return ""
        return entry.reason or tr("Not available now.")

    def texts(self, entry, width, metrics) -> dict:
        """What the row writes in ``width`` pixels: ``mark``,
        ``name``, ``path``, ``shortcut`` and ``reason``, each cut to
        the room left (the name first, then the path)."""
        elide = Qt.TextElideMode.ElideRight
        gap = metrics.horizontalAdvance("  ")
        mark_w = metrics.horizontalAdvance(self.MARK) + gap
        room = max(0, width - mark_w)
        shortcut = entry.shortcut
        if shortcut:
            room = max(0, room - metrics.horizontalAdvance(shortcut) - gap)
        name = metrics.elidedText(entry.name, elide, room)
        room -= metrics.horizontalAdvance(name) + gap
        path = metrics.elidedText(entry.where, elide, room) \
            if room > 0 else ""
        reason = metrics.elidedText(self.reason(entry), elide,
                                    max(0, width - mark_w))
        return {"mark": self.MARK if entry.checked else "",
                "name": name, "path": path, "shortcut": shortcut,
                "reason": reason}

    def colours(self, entry, selected, palette) -> dict:
        """The colour of the name and of the rest (the path, the
        shortcut, the reason). Selected, the highlight's text; else
        the name is ``disabled`` when it cannot run, and the rest
        ``muted`` (both theme roles)."""
        if selected:
            ink = palette.color(QPalette.ColorRole.HighlightedText)
            return {"name": ink, "rest": ink}
        name = (palette.color(QPalette.ColorRole.Text)
                if entry.enabled else QColor(theme_color("disabled")))
        return {"name": name, "rest": QColor(theme_color("muted"))}

    def sizeHint(self, option, index):  # noqa: N802 (Qt API)
        entry = self.entry(index)
        lines = 2 if entry is not None and not entry.enabled else 1
        height = option.fontMetrics.height() * lines + 2 * 4
        return QSize(option.rect.width(), height)

    def paint(self, painter, option, index):
        entry = self.entry(index)
        if entry is None:
            return
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        style = opt.widget.style() if opt.widget else \
            QApplication.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem,
                          opt, painter, opt.widget)
        metrics = opt.fontMetrics
        rect = opt.rect.adjusted(PADDING, 4, -PADDING, -4)
        selected = bool(opt.state & QStyle.StateFlag.State_Selected)
        parts = self.texts(entry, rect.width(), metrics)
        ink = self.colours(entry, selected, opt.palette)
        gap = metrics.horizontalAdvance("  ")
        mark_w = metrics.horizontalAdvance(self.MARK) + gap
        line = QRect(rect.left(), rect.top(), rect.width(),
                            metrics.height())
        left = Qt.AlignmentFlag.AlignLeft | \
            Qt.AlignmentFlag.AlignVCenter
        painter.save()
        painter.setPen(ink["name"])
        painter.drawText(line, left, parts["mark"])
        x = line.left() + mark_w
        painter.drawText(line.adjusted(mark_w, 0, 0, 0), left, parts["name"])
        x += metrics.horizontalAdvance(parts["name"]) + gap
        painter.setPen(ink["rest"])
        if parts["path"]:
            painter.drawText(QRect(x, line.top(),
                                          max(0, line.right() - x),
                                          line.height()),
                             left, parts["path"])
        if parts["shortcut"]:
            painter.drawText(line, Qt.AlignmentFlag.AlignRight |
                             Qt.AlignmentFlag.AlignVCenter,
                             parts["shortcut"])
        if parts["reason"]:
            painter.drawText(line.translated(0, metrics.height())
                             .adjusted(mark_w, 0, 0, 0),
                             left, parts["reason"])
        painter.restore()

class CommandSearch(QFrame):
    """The search of one main window: a text box and the list of what
    it finds, in a pop-up over the top of the window.

    A pop-up has the keyboard while it is open, so no shortcut of the
    window fires and its Escape reaches nothing else (RF-18), Qt closes
    it on a click outside (RF-19), and it is not modal (RF-25).
    ``action`` is «Find Command...» with Ctrl+K, added to the window
    so that it answers wherever the focus is (RF-2, RF-3); the program
    puts it in a menu too (rule 3).
    """

    def __init__(self, window):
        super().__init__(window, Qt.WindowType.Popup)
        self.setObjectName("command_search")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFrameShadow(QFrame.Shadow.Raised)
        self._window = window
        self._entries: list = []
        self._shown: list = []
        self._before = None
        self._running = False

        self.text_box = QLineEdit(self)
        self.text_box.setObjectName("command_search_text")
        self.text_box.setClearButtonEnabled(True)
        self.results = QListWidget(self)
        self.results.setObjectName("command_search_results")
        self.results.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.results.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.results.setUniformItemSizes(False)
        self.results.setItemDelegate(RowDelegate(self))
        self.empty = QLabel(self)
        self.empty.setObjectName("command_search_empty")
        self.empty.setWordWrap(True)
        self.empty.hide()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(PADDING, PADDING, PADDING, PADDING)
        layout.setSpacing(4)
        layout.addWidget(self.text_box)
        layout.addWidget(self.results)
        layout.addWidget(self.empty)

        self.action = QAction(icon("find_command"),
                                    tr("Find Command..."), window)
        self.action.setObjectName("find_command")
        self.action.setProperty(TR_KEY, "Find Command...")
        self.action.setShortcut(QKeySequence(
            Qt.Modifier.CTRL | Qt.Key.Key_K))
        self.action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        self.action.setToolTip(tr("Find a menu command by its name and run it."))
        self.action.triggered.connect(self.open)
        window.addAction(self.action)

        # spec 010, RF-11: the magnifier made again after a theme changes,
        # once the sheet AND the palette are the new ones
        self._theme_timer = QTimer(self)
        self._theme_timer.setSingleShot(True)
        self._theme_timer.setInterval(0)
        self._theme_timer.timeout.connect(self._follow_theme)

        self.text_box.textChanged.connect(self._refresh)
        self.text_box.installEventFilter(self)
        self.results.itemClicked.connect(self._clicked)
        app = QApplication.instance()
        app.applicationStateChanged.connect(self._application_state)

    # -------------------------------------------------- the theme
    def changeEvent(self, event):  # noqa: N802 (Qt API)
        """Spec 010, RF-11. ``apply_theme`` sets the palette and then the
        sheet, and the colour of an icon follows the sheet: made again in
        the event itself, it might take the theme that is going. So the
        events of one change are gathered and the icon made once after
        them, shown or not."""
        if event.type() in (QEvent.Type.StyleChange,
                            QEvent.Type.PaletteChange):
            self._theme_timer.start()
        super().changeEvent(event)

    def _follow_theme(self) -> None:
        self.action.setIcon(icon("find_command"))

    # -------------------------------------------------- what it shows
    def shown(self) -> list:
        """The entries the list has now, in its order."""
        return list(self._shown)

    def current(self):
        """The selected entry, or None."""
        row = self.results.currentRow()
        return self._shown[row] if 0 <= row < len(self._shown) else None

    def delegate(self):
        return self.results.itemDelegate()

    # -------------------------------------------------- open and close
    def open(self) -> None:
        """Read the menus and show the search with the cursor in its
        text box; open already, select what is typed (RF-21)."""
        if self.isVisible():
            self.text_box.setFocus(Qt.FocusReason.ShortcutFocusReason)
            self.text_box.selectAll()
            return
        self._before = QApplication.focusWidget()
        self._running = False
        self._entries = entries(self._window, exclude=[self.action])
        self.text_box.setPlaceholderText(tr("Type the name of a command"))
        self.text_box.setAccessibleName(tr("Find Command..."))
        self.results.setAccessibleName(tr("Commands"))
        self.empty.setText(tr("No command matches. Try fewer letters."))
        self.empty.setStyleSheet("color: %s;" % theme_color("muted"))
        self.text_box.blockSignals(True)
        self.text_box.clear()
        self.text_box.blockSignals(False)
        self._refresh("")
        self.show()
        self.raise_()
        self.text_box.setFocus(Qt.FocusReason.PopupFocusReason)

    def hideEvent(self, event):  # noqa: N802 (Qt API)
        super().hideEvent(event)
        if not self._running:
            QTimer.singleShot(0, self._give_focus_back)

    def _give_focus_back(self) -> None:
        """RF-20: to the widget that had it, or to the window.

        The window is made the active one again first, if the search left
        nothing else active: a closed pop-up may leave no window active on
        some platforms (the one without a screen does), and a widget of an
        inactive window does not get the keyboard. Not when the
        application itself went to the background, nor over a modal
        dialog."""
        before = self._before
        self._before = None
        if not self._window_back():
            return
        if before is not None and isValid(before) and before.isVisible() \
                and before.window() is self._window:
            before.setFocus(Qt.FocusReason.PopupFocusReason)
        else:
            self._window.setFocus(Qt.FocusReason.PopupFocusReason)

    def _window_back(self) -> bool:
        """Make the window the active one again, if the search left
        nothing else active; False when the window is gone or hidden."""
        if not isValid(self._window) or not self._window.isVisible():
            return False
        active = QApplication.activeWindow()
        if QApplication.applicationState() == \
                Qt.ApplicationState.ApplicationActive \
                and QApplication.activeModalWidget() is None \
                and (active is None or active is self
                     or active is self._window):
            self._window.activateWindow()
        return True

    def _application_state(self, state) -> None:
        if state != Qt.ApplicationState.ApplicationActive and \
                self.isVisible():
            self.close()

    # -------------------------------------------------- the list
    def _refresh(self, text: str) -> None:
        self._shown = matching(self._entries, text)
        self.results.clear()
        reason = RowDelegate.reason
        for entry in self._shown:
            item = QListWidgetItem(entry.name)
            item.setToolTip("\n".join(part for part in (
                entry.name, entry.where, entry.shortcut, reason(entry))
                if part))
            self.results.addItem(item)
        some = bool(self._shown)
        self.results.setVisible(some)
        self.empty.setVisible(not some)
        if some:
            self.results.setCurrentRow(0)       # RF-11
        self._place()

    def _place(self) -> None:
        """Over the top of the window, under its menu bar, centred,
        inside the window and its screen (RF-24)."""
        win = self._window
        width = min(WIDTH, max(160, win.width() - 2 * MARGIN))
        bar = win.menuBar()
        top = bar.height() if bar is not None and bar.isVisible() else 0
        origin = win.mapToGlobal(QPoint(0, 0))
        room = max(120, win.height() - top - 2 * MARGIN)
        chrome = 2 * PADDING + self.text_box.sizeHint().height() + 4 + \
            2 * self.frameWidth()
        if self._shown:
            rows = 0
            height = 2 * self.results.frameWidth()
            for row in range(len(self._shown)):
                step = self.results.sizeHintForRow(row)
                if rows == ROWS or chrome + height + step > room:
                    break
                height += step
                rows += 1
            self.results.setFixedHeight(max(height, 1))
            body = height
        else:
            self.empty.setFixedWidth(width - 2 * PADDING -
                                     2 * self.frameWidth())
            body = self.empty.heightForWidth(self.empty.width()) \
                if self.empty.hasHeightForWidth() \
                else self.empty.sizeHint().height()
        height = min(room, chrome + body)
        x = origin.x() + (win.width() - width) // 2
        y = origin.y() + top + MARGIN // 2
        screen = (win.screen() or QGuiApplication.primaryScreen())
        if screen is not None:
            area = screen.availableGeometry()
            width = min(width, area.width())
            height = min(height, area.height())
            x = max(area.left(), min(x, area.right() + 1 - width))
            y = max(area.top(), min(y, area.bottom() + 1 - height))
        self.setFixedSize(width, height)
        # the geometry of the pop-up itself: move() places its frame, which
        # some platforms draw round a pop-up too
        self.setGeometry(x, y, width, height)

    # -------------------------------------------------- the keyboard
    def eventFilter(self, obj, event):  # noqa: N802 (Qt API)
        if obj is self.text_box and \
                event.type() == QEvent.Type.KeyPress:
            key = event.key()
            if key == Qt.Key.Key_Escape:
                self.close()                            # RF-18
                return True
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.run_current()                      # RF-15, RF-16
                return True
            if key in (Qt.Key.Key_Up, Qt.Key.Key_Down,
                       Qt.Key.Key_PageUp, Qt.Key.Key_PageDown):
                QApplication.sendEvent(self.results, event)
                return True                             # RF-17
            pressed = QKeySequence(event.keyCombination())
            if pressed.matches(self.action.shortcut()) == \
                    QKeySequence.SequenceMatch.ExactMatch:
                self.open()                             # RF-21
                return True
        return super().eventFilter(obj, event)

    # -------------------------------------------------- running
    def _clicked(self, item) -> None:
        self.results.setCurrentItem(item)
        self.run_current()

    def run_current(self) -> bool:
        """Run the selected entry, after closing the search, as from
        its menu (RF-15). A disabled one is not run and the search
        stays as it is (RF-16). True when something will run."""
        entry = self.current()
        if entry is None or not entry.enabled:
            return False
        action = entry.action
        self._running = True
        self.close()
        QTimer.singleShot(0, lambda: self._trigger(action))
        return True

    def _trigger(self, action) -> None:
        """The action, if it is still there and can still run (a menu that
        fills itself again may have deleted it), from the window active
        again, as from its menu."""
        if isValid(self):
            self._window_back()
        if isValid(action) and action.isEnabled():
            action.trigger()


def install(window):
    """Put the command search in ``window``, a main window with a menu bar,
    and return it; its ``action`` («Find Command...», Ctrl+K) goes in the
    menu the program chooses. Called again on the same window, it returns
    the search already there."""
    there = window.findChild(CommandSearch, "command_search")
    return there if there is not None else CommandSearch(window)
