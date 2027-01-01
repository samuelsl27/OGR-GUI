# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
OGR GUI 0.2.12 — a table of numbers accepted with nothing touched changes
none (spec 022).

OGR Slip2D's D559. A table shows its numbers cut and was read back from that
text: in OGR FEM2D's Edit Coordinates an elevation of 4171234.5 came back as
4171230. ``number_cell`` and ``cell_number`` are for a cell what
``keep_value`` and ``kept_value`` are for a box.

The invariants, compared with ``==`` against the number put in, never with a
tolerance: untouched, a cell gives its number back, also one kept in another
unit than the one shown; what the user writes is the user's, also when it is
the text that was shown; a cell opens with its whole number, and left alone it
does not change; a cell with no number says so.

Author: Samuel Sáez López
"""
from __future__ import annotations

import contextlib

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (QApplication, QLineEdit, QStyleOptionViewItem,
                               QTableWidget, QTableWidgetItem)

THIRD = 1.0 / 3.0


@contextlib.contextmanager
def _table(*items):
    import shiboken6
    from ogr_ui.widgets import number_columns
    app = QApplication.instance() or QApplication([])
    t = QTableWidget(len(items), 1)
    number_columns(t, 0)
    for row, item in enumerate(items):
        t.setItem(row, 0, item)
    try:
        yield t
    finally:
        shiboken6.delete(t)
        app.processEvents()


def _cell(value=THIRD, text="0.3333", **kw):
    from ogr_ui.widgets import number_cell
    return number_cell(value, text, **kw)


def _number(t, row=0, **kw):
    from ogr_ui.widgets import cell_number
    return cell_number(t.item(row, 0), **kw)


def _edit(t, text=None, row=0) -> str:
    """Open the cell as the view does, type ``text`` over it if given, and
    accept: what the editor opened with."""
    delegate = t.itemDelegateForColumn(0)
    index = t.model().index(row, 0)
    ed = delegate.createEditor(t.viewport(), QStyleOptionViewItem(), index)
    delegate.setEditorData(ed, index)
    opened = ed.text()
    if text is not None:
        ed.selectAll()
        QTest.keyClick(ed, Qt.Key.Key_Delete)
        QTest.keyClicks(ed, text)
    delegate.setModelData(ed, t.model(), index)
    ed.deleteLater()
    return opened


def _refused(call) -> bool:
    try:
        call()
    except ValueError:
        return True
    return False


class TestTheCell:
    def test_untouched_it_gives_its_number_back(self):
        for value, text in ((THIRD, "0.333333"), (4171234.5, "4.17123e+06"),
                            (-1.5e-300, "0"), (7, "7")):
            with _table(_cell(value, text)) as t:
                assert t.item(0, 0).text() == text
                assert _number(t) == value

    def test_what_the_user_writes_is_the_users(self):
        for text, value in (("0.3333", 0.3333), ("7", 7.0), ("-2e3", -2000.0)):
            with _table(_cell()) as t:
                _edit(t, text)
                assert t.item(0, 0).text() == text
                assert _number(t) == value

    def test_a_text_the_program_sets_counts(self):
        with _table(_cell()) as t:
            t.item(0, 0).setText("2.5")
            assert _number(t) == 2.5

    def test_it_opens_with_its_whole_number_and_left_alone_it_stays(self):
        with _table(_cell(4171234.5, "4.17123e+06")) as t:
            assert _edit(t) == "4171234.5"
            assert t.item(0, 0).text() == "4.17123e+06"
            assert _number(t) == 4171234.5

    def test_writing_in_one_changes_that_one(self):
        with _table(_cell(), _cell(2 * THIRD, "0.6667")) as t:
            _edit(t, "5", row=1)
            assert (_number(t, 0), _number(t, 1)) == (THIRD, 5.0)

    def test_moved_to_another_row_it_keeps_its_number(self):
        with _table(_cell(), _cell(5.0, "5")) as t:
            t.setItem(1, 0, t.takeItem(0, 0))
            assert _number(t, 1) == THIRD

    def test_in_a_real_view(self):
        """The order of the view: open, type, Enter."""
        with _table(_cell()) as t:
            t.show()
            for typed, value in ((None, THIRD), ("0.3333", 0.3333),
                                 ("7", 7.0)):
                t.editItem(t.item(0, 0))
                ed = t.viewport().findChild(QLineEdit)
                if typed:
                    ed.selectAll()
                    QTest.keyClicks(ed, typed)
                QTest.keyClick(ed, Qt.Key.Key_Return)
                QApplication.processEvents()
                ed.setParent(None)
                assert _number(t) == value, typed


class TestAnotherUnit:
    """Kept in metres, shown in feet."""

    FOOT = 0.3048

    def _stored(self):
        # one that the trip through the unit does change
        return next(v for v in (k / 7 for k in range(1, 500))
                    if v / self.FOOT * self.FOOT != v)

    def test_untouched_it_is_not_converted(self):
        v = self._stored()
        shown = v / self.FOOT
        with _table(_cell(v, f"{shown:.3f}", shown=shown)) as t:
            assert float(_edit(t)) == shown
            assert _number(t, convert=lambda x: x * self.FOOT) == v

    def test_written_it_is_converted(self):
        with _table(_cell(1.0, "3.281", shown=1 / self.FOOT)) as t:
            _edit(t, "10")
            assert _number(t, convert=lambda x: x * self.FOOT) == 10 * self.FOOT


class TestWithoutANumber:
    def test_it_is_said(self):
        from ogr_ui.widgets import cell_number
        assert _refused(lambda: cell_number(None))
        for text in ("", "abc", "2,5", "nan"):
            with _table(QTableWidgetItem(text)) as t:
                assert _refused(lambda: _number(t)), text
        with _table(_cell()) as t:
            _edit(t, "")
            assert _refused(lambda: _number(t))

    def test_what_is_not_finite_is_not_kept(self):
        for bad in (float("nan"), float("inf"), -float("inf")):
            assert _refused(lambda: _cell(bad, "x")), bad
            assert _refused(lambda: _cell(1.0, "x", shown=bad)), bad


class TestWhatDoesNotChange:
    def test_a_cell_of_text_is_opened_and_read_as_it_was(self):
        with _table(QTableWidgetItem("0.3333")) as t:
            assert _edit(t) == "0.3333"
            assert _number(t) == 0.3333
            _edit(t, "4")
            assert t.item(0, 0).text() == "4" and _number(t) == 4.0

    def test_the_data_a_program_keeps_in_the_cell_is_its_own(self):
        role = Qt.ItemDataRole.UserRole
        item = _cell()
        for k in range(8):
            assert item.data(role + k) is None
            item.setData(role + k, f"mine {k}")
        with _table(item) as t:
            assert _number(t) == THIRD
            _edit(t, "4")
            assert [item.data(role + k) for k in range(8)] == [
                f"mine {k}" for k in range(8)]
