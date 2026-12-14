# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
v0.2.2 (spec 008) — a label of the status bar that does not widen the
window.

WHAT INVARIANT THIS PROTECTS. A plain ``QLabel`` asks for its whole text as
its minimum width, and the permanent widgets of a status bar add up to the
minimum width of the window. OGR SupraBlock joined in one such label the
overturning notes of a probabilistic run: with 10 000 samples the window
asked for 2 247 240 px, Windows could not create its surface and the
program aborted, losing the work (its R01-36, 2026-12-14). Here, with
100 000 characters, a plain label asked for 1 200 158 px. A
:class:`ogr_ui.widgets.StatusLabel` keeps a fixed minimum (6 average
characters of its font), a preferred width of at most 60, and one line of
height, whatever its text; it shows what fits with «…» and gives the whole
text in its tooltip.

Each class checks the requirements it names, on the test's own main window
with an ``ElidingStatusBar``. Each check that the window does not grow has
its control: the same with a plain ``QLabel``, which does grow.

The theme, the sheet and the palette are put back (rule 5); windows and
labels are the test's own and are deleted.
"""
from __future__ import annotations

import contextlib

from PySide6.QtWidgets import QApplication

#: A text of about 1 000 000 characters, as SupraBlock's notes were.
HUGE = "Block 1234 overturns in sample 5678; " * 27028


def _app():
    return QApplication.instance() or QApplication([])


@contextlib.contextmanager
def _window(label=None, width=None):
    """The test's main window with an ElidingStatusBar and ``label`` as a
    permanent widget (a StatusLabel if none); shown at ``width`` when
    given."""
    from PySide6.QtWidgets import QMainWindow
    from ogr_ui.widgets import ElidingStatusBar, StatusLabel
    app = _app()
    w = QMainWindow()
    bar = ElidingStatusBar(w)
    w.setStatusBar(bar)
    lab = label if label is not None else StatusLabel()
    bar.addPermanentWidget(lab)
    try:
        if width is not None:
            w.resize(width, 400)
            w.show()
            app.processEvents()
        yield w, bar, lab
    finally:
        w.hide()
        w.deleteLater()
        app.processEvents()


def _avg(lab):
    return lab.fontMetrics().averageCharWidth()


def _hmargins(lab):
    m = lab.contentsMargins()
    return m.left() + m.right() + 2 * lab.margin()


def _vmargins(lab):
    m = lab.contentsMargins()
    return m.top() + m.bottom() + 2 * lab.margin()


# ======================================================================
class TestTheWindowDoesNotGrow:
    """RF-2, RF-3, RF-5: whatever the text, the window keeps its size."""

    def _hints(self, lab, w, text):
        """The window's minimum and preferred widths; a window never shown
        has not laid out its bar and answers the same whatever is in it."""
        lab.setText(text)
        _app().processEvents()
        return w.minimumSizeHint().width(), w.sizeHint().width()

    def test_ten_characters_or_a_million_give_the_same_minimum(self):
        with _window(width=800) as (w, bar, lab):
            short = self._hints(lab, w, "FS = 1.25")
            capped = self._hints(lab, w, "x" * 200)
            huge = self._hints(lab, w, HUGE)
            # the minimum does not move; the preference stops at the cap
            assert short[0] == capped[0] == huge[0], (short, capped, huge)
            assert capped[1] == huge[1] < 2000, (capped, huge)

    def test_the_control_a_plain_label_does_grow(self):
        from PySide6.QtWidgets import QLabel
        with _window(QLabel(), width=800) as (w, bar, lab):
            short = self._hints(lab, w, "FS = 1.25")
            huge = self._hints(lab, w, HUGE)
            assert huge[0] > 100 * short[0], (short, huge)

    def test_a_window_fitted_to_its_content_stops_at_the_cap(self):
        with _window(width=600) as (w, bar, lab):
            lab.setText("x" * 200)
            _app().processEvents()
            w.adjustSize()
            capped = w.width()
            lab.setText(HUGE)
            _app().processEvents()
            w.adjustSize()
            assert w.width() == capped, (w.width(), capped)
            assert capped < 2000, capped

    def test_a_shown_window_keeps_its_width_when_the_text_changes(self):
        with _window(width=800) as (w, bar, lab):
            before = w.width()
            for change in (lambda: lab.setText(HUGE),
                           lambda: lab.setText("a\n" * 50000),
                           lab.clear,
                           lambda: lab.setNum(3.25)):
                change()
                _app().processEvents()
                assert w.width() == before, (w.width(), before)
                assert w.minimumSizeHint().width() < 800


class TestTheSizesOfTheLabel:
    """RF-1–RF-4: a QLabel with a fixed minimum, a capped preference and
    one line of height."""

    def test_it_is_a_label(self):
        from PySide6.QtWidgets import QLabel
        from ogr_ui.widgets import StatusLabel
        lab = StatusLabel("FS = 1.25")
        try:
            assert isinstance(lab, QLabel)
            assert lab.text() == "FS = 1.25"
        finally:
            lab.deleteLater()

    def test_the_minimum_is_six_average_characters_and_one_line(self):
        with _window() as (w, bar, lab):
            for text in ("", "FS", HUGE, "a\nb\nc\nd"):
                lab.setText(text)
                hint = lab.minimumSizeHint()
                assert hint.width() == 6 * _avg(lab) + _hmargins(lab), text[:20]
                assert hint.height() == \
                    lab.fontMetrics().height() + _vmargins(lab), text[:20]

    def test_the_preferred_width_is_the_text_up_to_sixty(self):
        with _window() as (w, bar, lab):
            text = "Filter: blocks with FS below 1.5"
            lab.setText(text)
            want = lab.fontMetrics().horizontalAdvance(text) + _hmargins(lab)
            assert 6 * _avg(lab) < want < 60 * _avg(lab)
            assert lab.sizeHint().width() == want
            lab.setText(HUGE)
            assert lab.sizeHint().width() == 60 * _avg(lab) + _hmargins(lab)
            assert lab.sizeHint().height() == lab.minimumSizeHint().height()

    def test_a_short_text_prefers_the_minimum(self):
        with _window() as (w, bar, lab):
            for text in ("", "FS"):
                lab.setText(text)
                assert lab.sizeHint().width() == lab.minimumSizeHint().width()

    def test_line_breaks_are_measured_on_one_line(self):
        with _window() as (w, bar, lab):
            lab.setText("Block 3\nBlock 7")
            one = lab.fontMetrics().horizontalAdvance("Block 3 · Block 7")
            assert lab.sizeHint().width() == one + _hmargins(lab)
            assert lab.sizeHint().height() == lab.minimumSizeHint().height()

    def test_a_larger_font_widens_both_with_it(self):
        """D-10: the sizes are in characters of its font."""
        with _window() as (w, bar, lab):
            lab.setText(HUGE)
            small_min = lab.minimumSizeHint().width()
            small_pref = lab.sizeHint().width()
            f = lab.font()
            f.setPointSizeF(f.pointSizeF() * 2)
            lab.setFont(f)
            assert lab.minimumSizeHint().width() == 6 * _avg(lab) + _hmargins(lab)
            assert lab.sizeHint().width() == 60 * _avg(lab) + _hmargins(lab)
            assert lab.minimumSizeHint().width() > 1.5 * small_min
            assert lab.sizeHint().width() > 1.5 * small_pref

    def test_a_change_not_made_through_python_is_seen(self):
        """``clear`` and ``setNum`` are C++ calls a Python ``setText`` would
        never hear of."""
        with _window() as (w, bar, lab):
            lab.setText("Filter: blocks with FS below 1.5")
            wide = lab.sizeHint().width()
            lab.clear()
            assert lab.sizeHint().width() == lab.minimumSizeHint().width() < wide
            lab.setText(HUGE)
            lab.setNum(3)
            assert lab.sizeHint().width() == lab.minimumSizeHint().width()

    def test_the_text_cannot_be_selected_or_clicked(self):
        """Plan: with marks in a huge text, the mouse over a label with text
        interaction would make Qt lay out the whole document."""
        from PySide6.QtCore import Qt
        with _window() as (w, bar, lab):
            assert lab.textInteractionFlags() == Qt.NoTextInteraction
