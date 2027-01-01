# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
OGR GUI 0.2.12 — the reason of a grey menu entry is read whole at any width
of the window (spec 021).

OGR Slip2D's D519. The filter writes the reason on the status bar, which cuts
it with «…» on a narrow window, and the message goes away when the pointer
leaves the menu to read the bar's own tooltip.

The invariants: the pointer resting on a grey entry shows its whole reason
beside it, letter by letter and free to break its lines, in a submenu too; an
enabled entry, or one with no reason, shows nothing it did not show; and the
bar goes on saying it.

Author: Samuel Sáez López
"""
from __future__ import annotations

import contextlib
from html import unescape

from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QHelpEvent, QMouseEvent
from PySide6.QtWidgets import (QApplication, QMainWindow, QMenu, QStatusBar,
                               QToolTip)

LONG = ("It needs the rapid drawdown method (Project Settings > Groundwater "
        "> Method), a water table & a second line for the lowered level, "
        "both inside the model, and at least one material that follows them.")


@contextlib.contextmanager
def _window(width=500):
    from ogr_ui import disabled_reasons
    from ogr_ui.widgets.status_bar import ElidingStatusBar
    app = QApplication.instance() or QApplication([])
    w = QMainWindow()
    w.setStatusBar(ElidingStatusBar(w))
    menu = w.menuBar().addMenu("Menu")
    sub = menu.addMenu("More")
    w.acts = {"grey": menu.addAction("Grey"), "on": menu.addAction("On"),
              "mute": menu.addAction("Mute"), "deep": sub.addAction("Deep")}
    w.menu_of = {"grey": menu, "on": menu, "mute": menu, "deep": sub}
    for key in ("grey", "deep"):
        disabled_reasons.gate(w.acts[key], False, LONG)
    w.acts["on"].setToolTip("What it does")
    w.acts["mute"].setEnabled(False)
    disabled_reasons.install(w)
    try:
        w.resize(width, 300)
        w.show()
        app.processEvents()
        yield w
    finally:
        QToolTip.hideText()
        w.hide()
        w.deleteLater()
        app.processEvents()


def _rest_on(w, key) -> str:
    """The tooltip there is with the pointer resting on the entry."""
    menu: QMenu = w.menu_of[key]
    menu.popup(w.mapToGlobal(QPoint(5, 30)))
    QApplication.processEvents()
    QToolTip.hideText()
    try:
        pos = menu.actionGeometry(w.acts[key]).center()
        QApplication.sendEvent(menu, QHelpEvent(
            QEvent.Type.ToolTip, pos, menu.mapToGlobal(pos)))
        return QToolTip.text()
    finally:
        QToolTip.hideText()
        menu.hide()


def _point_at(w, key) -> None:
    menu = w.menu_of[key]
    menu.popup(w.mapToGlobal(QPoint(5, 30)))
    QApplication.processEvents()
    pos = QPointF(menu.actionGeometry(w.acts[key]).center())
    none = Qt.MouseButton.NoButton
    QApplication.sendEvent(menu, QMouseEvent(
        QEvent.Type.MouseMove, pos, QPointF(menu.mapToGlobal(pos)), none, none,
        Qt.KeyboardModifier.NoModifier))


class TestTheWholeReason:
    def test_it_is_beside_the_entry_where_the_bar_cuts_it(self):
        for width in (500, 1366):
            with _window(width) as w:
                w.statusBar().showMessage(LONG)
                if width == 500:
                    cut = QStatusBar.currentMessage(w.statusBar())
                    assert cut != LONG, "the premise: the bar cuts it"
                for key in ("grey", "deep"):
                    shown = _rest_on(w, key)
                    assert shown.startswith("<qt>"), (width, key, shown)
                    assert unescape(shown[4:-5]) == LONG, (width, key)

    def test_its_signs_are_not_read_as_markup(self):
        with _window() as w:
            shown = _rest_on(w, "grey")
            assert "&gt;" in shown and "&amp;" in shown, shown

    def test_other_entries_show_nothing_new(self):
        with _window() as w:
            assert _rest_on(w, "on") == ""
            assert _rest_on(w, "mute") == ""
            # and what a program asked for is still there
            w.menu_of["on"].setToolTipsVisible(True)
            assert _rest_on(w, "on") == "What it does"

    def test_the_bar_goes_on_saying_it(self):
        with _window() as w:
            _point_at(w, "grey")
            assert w.statusBar().currentMessage() == LONG
