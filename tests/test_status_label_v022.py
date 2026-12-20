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
        _app()      # a widget before the application is a fatal error of Qt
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
        _app()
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


# ======================================================================
@contextlib.contextmanager
def _label(text="", width=200):
    """A StatusLabel of the test, alone, ``width`` pixels wide."""
    from ogr_ui.widgets import StatusLabel
    _app()      # a widget before the application is a fatal error of Qt
    lab = StatusLabel(text)
    lab.resize(width, lab.minimumSizeHint().height())
    try:
        yield lab
    finally:
        lab.deleteLater()
        _app().processEvents()


@contextlib.contextmanager
def _theme(name):
    from ogr_ui.resources import icons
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
        icons.reset_cache()


def _room(lab):
    return lab.contentsRect().width() - 2 * lab.margin()


def _has_colour(image, colour, tol=40):
    """Whether some pixel of ``image`` is within ``tol`` of ``colour`` in
    each channel: the core of a stroke of large text is drawn in the pen's
    colour, its edges blended with the background."""
    for y in range(image.height()):
        for x in range(image.width()):
            c = image.pixelColor(x, y)
            if (abs(c.red() - colour.red()) <= tol
                    and abs(c.green() - colour.green()) <= tol
                    and abs(c.blue() - colour.blue()) <= tol):
                return True
    return False


class TestWhatDoesNotFitIsCut:
    """RF-6, RF-7: all that fits from the start, ending in «…»; cut again
    when the text, the width or the font change."""

    SPANISH = ("El bloque número 3 vuelca según la muestra 17; "
               "el bloque número 7 desliza según la muestra 18")

    def test_a_long_text_starts_as_the_whole_and_ends_in_an_ellipsis(self):
        with _label(HUGE, 300) as lab:
            shown = lab.shown_text()
            assert shown.endswith("…"), shown
            assert HUGE.startswith(shown[:-1]), shown
            assert lab.fontMetrics().horizontalAdvance(shown) <= _room(lab)
            assert len(shown) > 10, shown

    def test_a_wider_label_shows_more_and_then_all(self):
        with _label(self.SPANISH, 150) as lab:
            narrow = lab.shown_text()
            lab.resize(300, lab.height())
            wider = lab.shown_text()
            assert len(wider) > len(narrow), (narrow, wider)
            whole = lab.fontMetrics().horizontalAdvance(self.SPANISH)
            lab.resize(whole + 2 * lab.margin() + 4, lab.height())
            assert lab.shown_text() == self.SPANISH

    def test_a_new_text_or_a_larger_font_is_cut_again(self):
        with _label(self.SPANISH, 250) as lab:
            before = lab.shown_text()
            f = lab.font()
            f.setPointSizeF(f.pointSizeF() * 2)
            lab.setFont(f)
            larger = lab.shown_text()
            assert len(larger) < len(before), (before, larger)
            lab.setText("FS = 1.25")
            assert lab.shown_text() == "FS = 1.25"

    def test_spanish_letters_are_never_split(self):
        text = "\n".join(self.SPANISH for _ in range(20))
        with _label(text) as lab:
            for width in range(30, 400, 7):
                lab.resize(width, lab.height())
                shown = lab.shown_text()
                if shown != "…":
                    assert shown.endswith("…"), shown
                    assert lab._one_line().startswith(shown[:-1]), shown

    def test_less_room_than_six_characters(self):
        with _label(self.SPANISH) as lab:
            lab.resize(lab.minimumSizeHint().width() // 2, lab.height())
            shown = lab.shown_text()
            assert shown.endswith("…") and len(shown) <= 4, shown
            lab.resize(1, lab.height())
            assert lab.shown_text() == "…"

    def test_an_empty_text_shows_nothing(self):
        with _label("", 1) as lab:
            assert lab.shown_text() == ""


class TestItIsPaintedLikeALabel:
    """RF-13: the colour and the font of the theme and of its sheet."""

    def test_the_warning_colour_of_each_theme(self):
        from PySide6.QtGui import QColor, QPalette
        from ogr_ui.themes import theme_color
        for theme in ("light", "dark"):
            with _theme(theme), _label("WWWW", 200) as lab:
                colour = QColor(theme_color("warning"))
                lab.setStyleSheet("color: %s; font-size: 28px; "
                                  "font-weight: bold;" % colour.name())
                lab.resize(lab.sizeHint())
                lab.ensurePolished()
                assert lab.palette().color(QPalette.WindowText) == colour, theme
                image = lab.grab().toImage()
                assert _has_colour(image, colour), theme

    def test_a_disabled_label_paints_with_the_disabled_colours(self):
        from PySide6.QtGui import QColor, QPalette
        with _label("WWWW", 200) as lab:
            f = lab.font()
            f.setPixelSize(28)
            f.setBold(True)
            lab.setFont(f)
            p = QPalette(lab.palette())
            red, blue = QColor("#ff0000"), QColor("#0000ff")
            p.setColor(QPalette.Active, QPalette.WindowText, red)
            p.setColor(QPalette.Inactive, QPalette.WindowText, red)
            p.setColor(QPalette.Disabled, QPalette.WindowText, blue)
            lab.setPalette(p)
            lab.resize(lab.sizeHint())
            assert _has_colour(lab.grab().toImage(), red, 10)
            lab.setEnabled(False)
            image = lab.grab().toImage()
            assert _has_colour(image, blue, 10)
            assert not _has_colour(image, red, 10)

    def test_the_bar_still_cuts_its_message_where_the_label_begins(self):
        with _window(width=800) as (w, bar, lab):
            lab.setText(HUGE)
            _app().processEvents()
            bar.showMessage("A message long enough to reach the label " * 5)
            assert 0 < bar.message_room() <= lab.x(), (bar.message_room(), lab.x())
            assert bar.currentMessage() != super(type(bar), bar).currentMessage()
            assert super(type(bar), bar).currentMessage().endswith("…")


class TestAMillionCharacters:
    """NF: given and painted in less than 400 ms (D-5, Doherty)."""

    def test_given_and_painted_within_the_threshold(self):
        import time
        with _label("", 300) as lab:
            lab.grab()
            t0 = time.perf_counter()
            lab.setText(HUGE)
            lab.sizeHint()
            lab.grab()
            took = time.perf_counter() - t0
            assert took < 0.4, took


class TestTheText:
    """RF-10, RF-11, RF-12, RF-14: what it gives back, its breaks and its
    marks."""

    def test_the_text_is_what_was_given_cut_or_not(self):
        for text in ("<b>FS 1.05</b>", "Block 3\nBlock 7\n", HUGE):
            with _label(text, 60) as lab:
                assert lab.text() == text
                lab.resize(5000, lab.height())
                assert lab.text() == text

    def test_runs_of_breaks_are_one_dot_and_none_at_the_ends(self):
        cases = {"a\n\nb\n": "a · b",
                 "\na\r\nb": "a · b",
                 "a\u2028b\u2029c": "a · b · c",
                 "a \n  b": "a · b",
                 "  spaced  ": "  spaced  "}
        for text, want in cases.items():
            with _label(text, 2000) as lab:
                assert lab.shown_text() == want, (text, lab.shown_text())

    def test_marks_are_taken_out(self):
        cases = {"<b>FS 1.05</b>": "FS 1.05",
                 "FS 1.2 <i>(note)</i>": "FS 1.2 (note)",
                 "<p>Block 3</p><p>Block 7</p>": "Block 3 · Block 7",
                 "a < b": "a < b",
                 "<b></b>": ""}
        for text, want in cases.items():
            with _label(text, 2000) as lab:
                assert lab.shown_text() == want, (text, lab.shown_text())

    def test_the_format_of_the_label_decides_as_in_a_plain_one(self):
        from PySide6.QtCore import Qt
        with _label("<b>FS</b>", 2000) as lab:
            lab.setTextFormat(Qt.PlainText)
            assert lab.shown_text() == "<b>FS</b>"
            # with RichText, HTML: an entity is its character, as in a
            # plain label (where «a < b» is not whole either)
            lab.setTextFormat(Qt.RichText)
            lab.setText("x &lt; y")
            assert lab.shown_text() == "x < y"
            lab.setTextFormat(Qt.MarkdownText)
            lab.setText("**FS** 1.05")
            assert lab.shown_text() == "FS 1.05"

    def test_the_sizes_are_those_of_the_text_without_marks(self):
        with _label("<b>Filter: blocks with FS below 1.5</b>") as lab:
            plain = "Filter: blocks with FS below 1.5"
            assert lab.sizeHint().width() == \
                lab.fontMetrics().horizontalAdvance(plain) + _hmargins(lab)

    def test_a_screen_reader_reads_the_whole_text_without_marks(self):
        from PySide6.QtGui import QAccessible
        with _label("<b>FS 1.05</b> " + "Block 3 overturns; " * 50, 60) as lab:
            lab.show()
            name = QAccessible.queryAccessibleInterface(lab).text(QAccessible.Name)
            assert name.startswith("FS 1.05 Block 3"), name[:40]
            assert len(name) > 900 and "<b>" not in name
            lab.setAccessibleName("Overturning blocks")
            name = QAccessible.queryAccessibleInterface(lab).text(QAccessible.Name)
            assert name == "Overturning blocks"


def _plain(html):
    from PySide6.QtGui import QTextDocumentFragment
    return QTextDocumentFragment.fromHtml(html).toPlainText()


class TestTheTooltip:
    """RF-8, RF-9, RF-15: the whole text while it is cut, and the program's
    own tooltip under it."""

    NOTES = "Block 3 overturns\nBlock 7 overturns\nBlock 9 slides"
    OWN = "Blocks that overturn"

    def test_cut_and_no_tooltip_of_its_own(self):
        with _label(self.NOTES, 60) as lab:
            assert lab.shown_text().endswith("…")
            assert _plain(lab.shown_tool_tip()) == self.NOTES
            assert lab.toolTip() == ""

    def test_cut_and_a_tooltip_of_its_own_under_it(self):
        with _label(self.NOTES, 60) as lab:
            lab.setToolTip(self.OWN)
            assert _plain(lab.shown_tool_tip()) == self.NOTES + "\n" + self.OWN
            assert lab.toolTip() == self.OWN
            lab.setToolTip("Notes of the last run")
            assert _plain(lab.shown_tool_tip()).endswith("\nNotes of the last run")

    def test_whole_it_is_the_programs_or_none(self):
        with _label(self.NOTES, 2000) as lab:
            assert not lab.shown_text().endswith("…")
            assert lab.shown_tool_tip() == ""
            lab.setToolTip(self.OWN)
            assert lab.shown_tool_tip() == self.OWN

    def test_marks_of_the_program_stay_and_the_text_is_escaped(self):
        with _label("a < b and " * 20, 60) as lab:
            lab.setToolTip("<b>Note</b>")
            tip = lab.shown_tool_tip()
            assert "a &lt; b" in tip and "<b>Note</b>" in tip, tip
            assert _plain(tip).endswith("\nNote")
        with _label("<b>FS 1.05</b> " + "Block 3; " * 20, 60) as lab:
            assert _plain(lab.shown_tool_tip()).startswith("FS 1.05 Block 3")

    def test_twenty_lines_and_then_an_ellipsis(self):
        lines = ["Block %d overturns" % i for i in range(1, 22)]
        with _label("\n".join(lines), 60) as lab:
            lab.setToolTip(self.OWN)
            got = _plain(lab.shown_tool_tip()).split("\n")
            assert got == lines[:20] + ["…", self.OWN], got
        with _label("\n".join(lines[:20]), 60) as lab:
            got = _plain(lab.shown_tool_tip()).split("\n")
            assert got == lines[:20], got

    def test_a_line_wider_than_the_screen_is_cut(self):
        from PySide6.QtGui import QFontMetrics
        from PySide6.QtWidgets import QToolTip
        with _label(HUGE, 60) as lab:
            lab.setToolTip(self.OWN + " " + "x" * 50)
            got = _plain(lab.shown_tool_tip()).split("\n")
            assert len(got) == 2, len(got)
            assert got[0].endswith("…") and HUGE.startswith(got[0][:-1])
            room = lab.screen().availableGeometry().width() - 32
            assert QFontMetrics(QToolTip.font()).horizontalAdvance(got[0]) <= room
            assert len(got[0]) > 20
            assert got[1] == self.OWN + " " + "x" * 50

    def test_a_real_tooltip_event_shows_it_and_whole_the_programs(self):
        from PySide6.QtCore import QEvent, QPoint
        from PySide6.QtGui import QHelpEvent
        from PySide6.QtWidgets import QToolTip
        with _label(self.NOTES, 60) as lab:
            lab.show()
            _app().processEvents()
            try:
                ev = QHelpEvent(QEvent.ToolTip, QPoint(5, 5), lab.mapToGlobal(QPoint(5, 5)))
                QApplication.sendEvent(lab, ev)
                assert QToolTip.isVisible()
                assert _plain(QToolTip.text()) == self.NOTES
                # whole, the event is a QLabel's: the program's tooltip
                lab.resize(2000, lab.height())
                lab.setToolTip(self.OWN)
                ev = QHelpEvent(QEvent.ToolTip, QPoint(5, 5), lab.mapToGlobal(QPoint(5, 5)))
                QApplication.sendEvent(lab, ev)
                assert QToolTip.isVisible()
                assert QToolTip.text() == self.OWN
            finally:
                QToolTip.hideText()
                _app().processEvents()
