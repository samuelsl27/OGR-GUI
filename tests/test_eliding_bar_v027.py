# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.7 — the message of the status bar is cut where the widgets on
its right begin, named or not, and cut again when they change (spec 014,
RF-6 to RF-8).

OGR InfraBlock's R01-09. ``ElidingStatusBar.message_room`` looked for the
indicators with ``findChildren(QWidget, "", Qt.FindDirectChildrenOnly)``,
and in PySide6 an empty name filters by an empty name: only the children
with no ``objectName`` were seen. InfraBlock names its permanent labels,
and the message ran on under them, cut by Qt with no «…». And the message
was cut only when it was shown and when the bar changed size: a label that
grew, moved, showed or hid left it cut to the room it had.

The invariants:

* the room ends at the first widget on the right, with a name or without
  (RF-6);
* a widget of the bar that grows, shows, hides or is added after the bar
  was built cuts the message again, with the time it has left (RF-7);
* nothing happens when the cut would not change, when there is no message
  or when the bar is not shown (RF-8).

Every test deletes its window (rule 5).

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import contextlib

from PySide6.QtWidgets import QApplication, QStatusBar

LONG = ("The Water Pressure Grid is read only with a grid groundwater method "
        "(Project Settings > Groundwater > Method), which also says what its "
        "values are.")


def _app():
    return QApplication.instance() or QApplication([])


@contextlib.contextmanager
def _window(width=900, named=True):
    """A main window shown at ``width`` with a bare ``ElidingStatusBar`` and
    one permanent label, named (as InfraBlock's) or not."""
    from PySide6.QtWidgets import QLabel, QMainWindow
    from ogr_ui.widgets.status_bar import ElidingStatusBar
    app = _app()
    w = QMainWindow()
    bar = ElidingStatusBar(w)
    w.setStatusBar(bar)
    label = QLabel("Enter a vertex [u=undo]")
    if named:
        label.setObjectName("slot_command")
    bar.addPermanentWidget(label)
    try:
        w.resize(width, 400)
        w.show()
        app.processEvents()
        yield w, bar, label
    finally:
        w.hide()
        w.deleteLater()
        app.processEvents()


def _shown(bar):
    return QStatusBar.currentMessage(bar)


def _fits(bar, label):
    """The message drawn ends in «…» and fits left of ``label``."""
    shown = _shown(bar)
    width = bar.fontMetrics().horizontalAdvance(shown)
    return shown.endswith("…") and width <= label.x() - bar.GAP_PX


class TestTheRoomSeesEveryWidget:
    def test_a_named_label_ends_the_room(self):
        with _window() as (w, bar, label):
            assert label.objectName() == "slot_command"
            assert bar.message_room() == label.x() - bar.GAP_PX
            bar.showMessage(LONG, 10000)
            assert _fits(bar, label), _shown(bar)
            assert bar.currentMessage() == LONG

    def test_and_one_with_no_name_as_before(self):
        with _window(named=False) as (w, bar, label):
            assert bar.message_room() == label.x() - bar.GAP_PX


class TestTheMessageIsCutAgain:
    def test_when_a_label_grows(self):
        with _window() as (w, bar, label):
            bar.showMessage(LONG, 10000)
            before = _shown(bar)
            until = bar._until
            label.setText("Enter a vertex [u=undo, c=close, Enter=end, "
                          "@dx,dy=relative]")
            _app().processEvents()
            assert len(_shown(bar)) < len(before), (before, _shown(bar))
            assert _fits(bar, label), _shown(bar)
            # with the time it had left, not a new one
            assert bar._until == until
            assert bar.currentMessage() == LONG

    def test_when_a_label_is_hidden_and_shown(self):
        from PySide6.QtWidgets import QLabel
        with _window() as (w, bar, label):
            extra = QLabel("ANALYSIS NOTES " * 3)
            extra.setObjectName("analysis_notes")
            bar.addPermanentWidget(extra, 0)
            _app().processEvents()
            bar.showMessage(LONG)
            narrow = _shown(bar)
            extra.hide()
            _app().processEvents()
            wide = _shown(bar)
            assert len(wide) > len(narrow), (narrow, wide)
            extra.show()
            _app().processEvents()
            assert _shown(bar) == narrow
            assert _fits(bar, extra) or _fits(bar, label)

    def test_when_a_label_is_added_after(self):
        from PySide6.QtWidgets import QLabel
        with _window() as (w, bar, label):
            bar.showMessage(LONG)
            before = _shown(bar)
            later = QLabel("A LABEL ADDED LATER " * 2)
            later.setObjectName("later")
            bar.addPermanentWidget(later, 0)
            _app().processEvents()
            assert len(_shown(bar)) < len(before)
            first = min(label.x(), later.x())
            assert bar.fontMetrics().horizontalAdvance(_shown(bar)) <= \
                first - bar.GAP_PX


class TestNothingWhenNothingChanges:
    def test_a_message_that_fits_is_not_put_again(self):
        with _window(1600) as (w, bar, label):
            bar.showMessage("Ready.")
            put = []
            bar.messageChanged.connect(put.append)
            label.setText("Enter a vertex [u=undo, c=close]")
            _app().processEvents()
            assert put == [] and _shown(bar) == "Ready."

    def test_no_message(self):
        with _window() as (w, bar, label):
            put = []
            bar.messageChanged.connect(put.append)
            label.setText("Enter a vertex [u=undo, c=close, Enter=end]")
            _app().processEvents()
            assert put == [] and _shown(bar) == ""

    def test_a_message_whose_time_ran_out_does_not_come_back(self):
        import time
        with _window() as (w, bar, label):
            bar.showMessage(LONG, 30)
            deadline = time.monotonic() + 3.0
            while _shown(bar) and time.monotonic() < deadline:
                _app().processEvents()
                time.sleep(0.01)
            assert _shown(bar) == ""
            label.setText("Enter a vertex [u=undo, c=close, Enter=end]")
            _app().processEvents()
            assert _shown(bar) == ""

    def test_a_bar_never_shown_keeps_the_whole_message(self):
        from PySide6.QtWidgets import QLabel, QMainWindow
        from ogr_ui.widgets.status_bar import ElidingStatusBar
        app = _app()
        w = QMainWindow()
        try:
            bar = ElidingStatusBar(w)
            w.setStatusBar(bar)
            label = QLabel("x")
            label.setObjectName("named")
            bar.addPermanentWidget(label)
            bar.showMessage(LONG)
            label.setText("Enter a vertex [u=undo, c=close, Enter=end]")
            app.processEvents()
            assert _shown(bar) == LONG
        finally:
            w.deleteLater()
            app.processEvents()
