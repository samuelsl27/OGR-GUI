# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
OGR GUI 0.2.7 — in the X,Y entry a space separates x and y too, and a text
refused is left chosen whole (spec 014, RF-1 to RF-5).

The owner's decision of 2026-12-21, on OGR InfraBlock's R01-09: the
tutorials of its reference program give the vertices in columns «X Y»
(«264.5 303»). Two numbers with blanks between them and no comma are the
point; with a comma, the rule of 0.2.0; the decimal mark is always the
point, so «264,5 303» (the comma separates «264» from «5 303») and a
semicolon are still refused. A compatible change: everything read before
gives the same point.

The invariants, of the reader (:func:`ogr_ui.point_entry.read_point`):

* two numbers separated by one or more spaces or a tab, absolute or after
  «@», are the point (RF-1); with a comma, as in 0.2.0 (RF-2);
* a decimal comma, a semicolon, one or three numbers are refused (RF-3);
* the reason and the help say both ways, in English and in Spanish (RF-4);

and of the entry in a status bar: a point with a space is handed over, and
a text refused stays chosen whole with the focus, so the next key replaces
it (RF-5). Every test puts back the language and deletes its window
(rule 5).

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import contextlib

from ogr_ui.point_entry import (NEEDS_A_FIRST, WRITE_A_POINT, WRITE_A_POLAR,
                                PointEntryError, read_point)

#: The two texts of 0.2.7, written out.
REASON = ("Write a point as x, y or x y with a decimal point "
          "(1.5, 2.5 or 1.5 2.5), @dx, dy or @distance<angle.")
HELP = ("Type a point and press Enter: x, y or x y with a decimal point, "
        "@dx, dy from the last point, or @distance<angle in degrees.")
#: The two of 0.2.0, which said only the comma.
OLD_REASON = ("Write a point as x, y with a decimal point (1.5, 2.5), "
              "@dx, dy or @distance<angle.")
OLD_HELP = ("Type a point and press Enter: x, y with a decimal point, "
            "@dx, dy from the last point, or @distance<angle in degrees.")


def _refused(text, reference=(0.0, 0.0)):
    try:
        got = read_point(text, reference)
    except PointEntryError as exc:
        return str(exc)
    raise AssertionError(f"{text!r} was read as {got!r}")


class TestWhatIsRead:
    def test_two_numbers_with_blanks_between(self):
        for text in ("264.5 303", "  264.5    303 ", "264.5\t303",
                     "264.5 \t 303"):
            assert read_point(text, None) == (264.5, 303.0), repr(text)

    def test_the_numbers_as_the_boxes_read_them(self):
        assert read_point("1.5 -2.5", None) == (1.5, -2.5)
        assert read_point("-1.5e3 +2", None) == (-1500.0, 2.0)
        assert read_point(".5 5.", None) == (0.5, 5.0)
        assert read_point("3 4", None) == (3.0, 4.0)

    def test_a_relative_point(self):
        assert read_point("@13 0", (1.0, 1.0)) == (14.0, 1.0)
        assert read_point("@ -1.5  2.5", (10.0, 5.0)) == (8.5, 7.5)

    def test_with_a_comma_as_in_0_2_0(self):
        for text in ("264.5, 303", "264.5,303", " 264.5 , 303 "):
            assert read_point(text, None) == (264.5, 303.0), text
        assert read_point("1,5", None) == (1.0, 5.0)
        assert read_point("@2, 0", (10.0, 5.0)) == (12.0, 5.0)

    def test_the_space_and_the_comma_give_the_same_point_to_the_bit(self):
        ref = (10.0, 5.0)
        for a, b in (("12.5 3.2", "12.5, 3.2"), ("-1.25 -2.5", "-1.25,-2.5"),
                     ("@2 0", "@2, 0"), ("1e-3 7", "1e-3,7")):
            assert read_point(a, ref) == read_point(b, ref), (a, b)


class TestWhatIsStillRefused:
    def test_a_decimal_comma(self):
        for text in ("264,5 303", "264,5, 303", "1,5 2,5", "1,5; 2,5",
                     "264.5 303,5"):
            assert _refused(text) == WRITE_A_POINT, text
        assert _refused("@1,5<30") == WRITE_A_POLAR

    def test_a_semicolon(self):
        for text in ("1.5;2.5", "1.5; 2.5", "1.5 ;2.5", "@1;2"):
            assert _refused(text) == WRITE_A_POINT, text

    def test_one_or_three_numbers(self):
        for text in ("1.5", "1.5 2.5 3.5", "1.5 - 2.5", "@1.5", "@1 2 3",
                     "264.5   "):
            assert _refused(text) == WRITE_A_POINT, text

    def test_what_was_refused_still_is(self):
        for text in ("abc", "x y", "", "   ", "@", "1..5 2", "nan 1",
                     "inf 2", "1e999 1", "1 -1e400", "1 2@", "1<2"):
            assert _refused(text) == WRITE_A_POINT, text
        for text in ("@1<", "@1 2<3", "@1<2<3"):
            assert _refused(text) == WRITE_A_POLAR, text
        assert _refused("@1 2", None) == NEEDS_A_FIRST


# ======================================================================
# What is said, and the entry in a status bar
# ======================================================================

def _app():
    from PySide6.QtWidgets import QApplication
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
def _bar():
    from PySide6.QtWidgets import QMainWindow
    from ogr_ui.widgets.status_bar import OgrStatusBar
    app = _app()
    w = QMainWindow()
    bar = OgrStatusBar(w)
    w.setStatusBar(bar)
    points = []
    bar.manual_coords_submitted.connect(lambda x, y: points.append((x, y)))
    try:
        yield w, bar, points
    finally:
        w.deleteLater()
        app.processEvents()


def _type(field, text):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    QTest.keyClicks(field, text)
    QTest.keyClick(field, Qt.Key_Return, Qt.NoModifier)


class TestWhatIsSaid:
    def test_the_reason_and_the_help(self):
        assert WRITE_A_POINT == REASON
        with _bar() as (_w, bar, _points):
            assert bar.coord_input.toolTip() == HELP
            # the placeholder stays as it was
            assert bar.coord_input.placeholderText() == \
                "x, y · @dx, dy · @d<a"

    def test_their_spanish(self):
        from ogr_ui.i18n import package_translations
        es = package_translations("es")
        assert es[REASON] == ("Escribe un punto como x, y o x y con punto "
                              "decimal (1.5, 2.5 o 1.5 2.5), @dx, dy o "
                              "@distancia<ángulo.")
        assert es[HELP] == ("Escribe un punto y pulsa Intro: x, y o x y con "
                            "punto decimal, @dx, dy desde el último punto, "
                            "o @distancia<ángulo en grados.")
        assert OLD_REASON not in es and OLD_HELP not in es

    def test_both_are_shown_translated(self):
        from ogr_ui.i18n import tr
        for code in ("en", "es"):
            with _language(code), _bar() as (_w, bar, _points):
                field = bar.coord_input
                _type(field, "1.5;2.5")
                assert bar.currentMessage() == tr(REASON), code
                assert field.toolTip() == tr(HELP), code


class TestTheEntryInTheBar:
    def test_a_point_with_a_space_is_handed_over(self):
        with _bar() as (_w, bar, points):
            for text in ("264.5 303", "264.5, 303"):
                bar.coord_input.clear()
                _type(bar.coord_input, text)
                assert bar.coord_input.text() == "", text
            # a tab pasted from a table (typed, it would move the focus)
            bar.coord_input.setText("  264.5\t303 ")
            _type(bar.coord_input, "")
            assert bar.coord_input.text() == ""
            assert points == [(264.5, 303.0)] * 3

    def test_a_text_refused_is_left_chosen_whole(self):
        with _bar() as (_w, bar, points):
            field = bar.coord_input
            _type(field, "6277.5 306277.5 317")
            assert points == []
            assert field.text() == "6277.5 306277.5 317"
            assert field.hasSelectedText()
            assert field.selectedText() == field.text()

    def test_so_the_next_key_replaces_it(self):
        """InfraBlock's review: «6277.5 306277.5 317a», the next point
        written after the one refused."""
        with _bar() as (_w, bar, points):
            field = bar.coord_input
            _type(field, "6277.5 306277.5 317")
            _type(field, "6277.5 317")
            assert points == [(6277.5, 317.0)]
            assert field.text() == ""

    def test_and_an_arrow_takes_the_choice_away_to_correct_it(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        with _bar() as (_w, bar, points):
            field = bar.coord_input
            _type(field, "264,5 303")
            QTest.keyClick(field, Qt.Key_End)
            assert not field.hasSelectedText()
            assert field.text() == "264,5 303"

    def test_it_keeps_the_focus(self):
        """The focus is asked of the entry (``setFocus``): it is the window's
        focus widget, active or not (offscreen, a window may never be the
        active one)."""
        from PySide6.QtWidgets import QLineEdit
        with _bar() as (w, bar, points):
            other = QLineEdit(w)
            w.setCentralWidget(other)
            w.show()
            _app().processEvents()
            field = bar.coord_input
            field.setText("abc")
            other.setFocus()
            field._submit()
            assert w.focusWidget() is field
