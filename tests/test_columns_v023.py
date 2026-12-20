# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
v0.2.3 (spec 009) — columns of a table that read whole.

WHAT INVARIANT THIS PROTECTS. Qt's three ways of sizing the columns of a
table cut what the table shows with room to spare (OGR SupraBlock's
R01-14, reproduced here with Qt alone): a number box in a cell measured
by what it asks for and never again, a ``Stretch`` column narrower than
its content, a header on one line three times as wide as its numbers, a
last section that takes the table. :func:`ogr_ui.columns.fit_columns`
gives each column its content and its header, and the detector
:func:`ogr_ui.testing.columns.cuts`, built from Qt's own pieces and not
from the fitting, finds nothing cut. Each defect has its control: the
same table with Qt's mode, which cuts.

Measured with the interface font of Windows off screen
(:func:`ogr_ui.testing.columns.interface_fonts`); on Linux and macOS with
the fonts the platform has. The theme, the sheet, the palette and the
fonts are put back (rule 5); the tables are the test's own and are
deleted.
"""
from __future__ import annotations

import contextlib
import time

from PySide6.QtCore import (QAbstractTableModel, QCoreApplication, QEvent,
                            QModelIndex, QPoint, QSize, Qt)
from PySide6.QtGui import QFont, QHelpEvent, QStandardItemModel
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog,
                               QDoubleSpinBox, QHeaderView, QLabel,
                               QListWidget, QTableView, QTableWidget,
                               QTableWidgetItem, QToolTip, QVBoxLayout,
                               QWidget)

LONG_HEADER = "Force to Prevent Toppling (kN/m)"


def _app():
    return QApplication.instance() or QApplication([])


def _settle(turns: int = 4) -> None:
    for _ in range(turns):
        QTest.qWait(5)


_MADE: list = []


def _delete_made() -> None:
    app = _app()
    while _MADE:
        widget = _MADE.pop()
        with contextlib.suppress(RuntimeError):
            widget.hide()
            widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    app.processEvents()


@contextlib.contextmanager
def _measuring(theme=None):
    """Real fonts, ``theme`` if given; everything put back after."""
    from ogr_ui.resources import icons
    from ogr_ui.testing.columns import interface_fonts
    from ogr_ui.themes import apply_theme
    app = _app()
    sheet, palette = app.styleSheet(), app.palette()
    with interface_fonts():
        try:
            if theme is not None:
                apply_theme(app, theme)
            yield
        finally:
            _delete_made()
            app.setStyleSheet(sheet)
            from ogr_ui.themes import forget_color_scheme
            forget_color_scheme(app)  # 0.2.6 (spec 013)
            app.setPalette(palette)
            icons.reset_cache()


def _table(header, rows, width=400, height=200, fitted=True, show=True, **options):
    from ogr_ui.columns import fit_columns
    table = QTableWidget(len(rows), len(header))
    _MADE.append(table)
    table.setHorizontalHeaderLabels(header)
    for r, cells in enumerate(rows):
        for c, text in enumerate(cells):
            table.setItem(r, c, QTableWidgetItem(text))
    if fitted:
        fit_columns(table, **options)
    table.resize(width, height)
    if show:
        table.show()
        _settle()
    return table


def _kinds(found):
    return {(what, column) for what, _row, column, *_rest in found}


def _number_box():
    box = QDoubleSpinBox()
    box.setRange(-1e9, 1e9)
    return box


# ======================================================================
class TestTheDetector:
    """RF-18, RF-19: what a table or a list does not show whole, measured
    with Qt's pieces."""

    def test_it_finds_what_a_narrow_table_cuts_and_nothing_in_a_roomy_one(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            table = _table(["Dip direction (°)", "Value", "Unit", "Rule"],
                           [["1234567.891", "", "kPa", ""]], width=900, fitted=False)
            box = _number_box()
            box.setValue(123456.5)
            combo = QComboBox()
            combo.addItems(["Joint 4 (45/052) · cohesion (kPa)"])
            table.setCellWidget(0, 1, box)
            table.setCellWidget(0, 3, combo)
            for column in range(4):
                table.setColumnWidth(column, 30)
            _settle()
            found = _kinds(cuts(table))
            assert {("header", 0), ("cell", 0), ("widget", 1), ("widget", 3)} <= found, found
            for column in range(4):
                table.setColumnWidth(column, 700)  # roomy also with no font (boxes of one em)
            _settle()
            assert cuts(table) == []

    def test_a_label_in_a_cell_and_the_height_of_a_header(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            table = _table(["A", "B"], [["", ""]], width=500, fitted=False)
            table.setCellWidget(0, 0, QLabel("a label much wider than its column"))
            table.setColumnWidth(0, 40)
            _settle()
            assert ("widget", 0) in _kinds(cuts(table))

    def test_a_list_with_an_entry_wider_than_it(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            listing = QListWidget()
            _MADE.append(listing)
            listing.addItems(["short", "an entry of a list that is much wider than the list"])
            listing.resize(80, 100)
            listing.show()
            _settle()
            found = cuts(listing)
            assert [row for _what, row, *_rest in found] == [1], found
            listing.resize(800, 100)
            _settle()
            assert cuts(listing) == []

    def test_it_measures_a_table_or_a_list_only(self):
        from ogr_ui.testing.columns import cuts
        try:
            cuts(QWidget())
        except TypeError:
            return
        raise AssertionError("cuts() took a widget that is no table")

    def test_the_fonts_are_put_back(self):
        from PySide6.QtGui import QFontDatabase
        from ogr_ui.testing.columns import interface_fonts
        app = _app()
        families, font = QFontDatabase.families(), QFont(app.font())
        with interface_fonts() as real:
            assert real == bool(QFontDatabase.families())
        assert QFontDatabase.families() == families
        assert app.font() == font

    def test_an_icon_font_is_no_letter(self):
        """Change of 2026-12-19: the fonts qtawesome registers, which any
        window with icons leaves in the process, made Qt's families not
        empty, and the fonts of Windows were not loaded. OGR SupraBlock's
        serial run saw a roomy list cut (426 px wanted, 219 had). With an
        icon font registered first, the measure is still in Segoe UI where
        Windows' fonts are, and a roomy table cuts nothing; after, the icon
        font is still there and what was added is not."""
        import os
        from pathlib import Path

        import qtawesome
        from PySide6.QtGui import QFontDatabase, QFontInfo
        from ogr_ui.testing.columns import WINDOWS_FONTS, cuts, interface_fonts
        app = _app()
        fonts = Path(qtawesome.__file__).parent / "fonts"
        icon_font = QFontDatabase.addApplicationFont(
            str(next(fonts.glob("fontawesome6-solid-webfont-*.ttf"))))
        assert icon_font >= 0
        windows = (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
                   / WINDOWS_FONTS[0]).exists()
        try:
            families, font = QFontDatabase.families(), QFont(app.font())
            with interface_fonts() as real:
                try:
                    assert real
                    if windows:
                        assert QFontInfo(app.font()).family() == "Segoe UI"
                        table = _table(["Dip direction (°)", "Value", "Unit", "Rule"],
                                       [["1234567.891", "", "kPa", ""]], width=900,
                                       fitted=False)
                        combo = QComboBox()
                        combo.addItems(["Joint 4 (45/052) · cohesion (kPa)"])
                        table.setCellWidget(0, 3, combo)
                        for column in range(4):
                            table.setColumnWidth(column, 220)
                        _settle()
                        assert cuts(table) == [], cuts(table)
                finally:
                    _delete_made()
            assert QFontDatabase.families() == families
            assert app.font() == font
        finally:
            QFontDatabase.removeApplicationFont(icon_font)


# ======================================================================
class TestTheControlsCutAndTheFittingDoesNot:
    """The defects of the spec, each with Qt's mode (it cuts) and with
    ``fit_columns`` (it does not)."""

    def _grown_box(self, fitted):
        table = _table(["Variable", "From"], [["Joint 4 cohesion", ""]],
                       fitted=fitted, show=False)
        if not fitted:
            table.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeMode.ResizeToContents)
        box = QDoubleSpinBox()
        table.setCellWidget(0, 1, box)
        table.show()
        _settle()
        # the program sets the range, the unit and the value of another
        # variable, with the box's signals blocked
        box.blockSignals(True)
        box.setRange(-1e6, 1e6)
        box.setSuffix(" kPa")
        box.setValue(-123456.75)
        box.blockSignals(False)
        _settle()
        return table

    def test_a_number_box_whose_text_grows(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            assert ("widget", 1) in _kinds(cuts(self._grown_box(fitted=False)))
            assert cuts(self._grown_box(fitted=True)) == []

    def test_a_stretched_column(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            rows = [["Factor of safety (critical)", "1.234", "Sliding on joint 2"]]
            labels = ["Name", "Value", "Mode"]
            plain = _table(labels, rows, width=260, height=150, fitted=False)
            header = plain.horizontalHeader()
            header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            _settle()
            assert ("cell", 0) in _kinds(cuts(plain))
            fitted = _table(labels, rows, width=260, height=150)
            assert cuts(fitted) == []
            assert fitted.horizontalScrollBar().maximum() > 0  # it scrolls instead

    def test_a_last_section_stretched_and_the_room_shared(self):
        with _measuring():
            plain = _table(["Name", "Value"], [["FS", "1.2"]], width=600, fitted=False)
            plain.resizeColumnsToContents()
            plain.horizontalHeader().setStretchLastSection(True)
            _settle()
            assert plain.columnWidth(1) > 3 * plain.columnWidth(0)
            from ogr_ui.columns import fitter_of
            fitted = _table(["Name", "Value"], [["FS", "1.2"]], width=600)
            needs = fitter_of(fitted).needs
            extra = [fitted.columnWidth(c) - needs[c] for c in range(2)]
            assert abs(extra[0] - extra[1]) <= 1, extra  # shared alike
            assert sum(fitted.columnWidth(c) for c in range(2)) == fitted.viewport().width()


# ======================================================================
class _Big(QAbstractTableModel):
    """``rows`` rows of short numbers and one long text the model names."""

    def __init__(self, rows=5000, columns=2, long_row=4321):
        super().__init__()
        self.count, self.columns, self.long_row = rows, columns, long_row

    def rowCount(self, parent=QModelIndex()):  # noqa: N802
        return 0 if parent.isValid() else self.count

    def columnCount(self, parent=QModelIndex()):  # noqa: N802
        return 0 if parent.isValid() else self.columns

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if index.row() == self.long_row and index.column() == 1:
                return "a very long text that only one row has"
            return f"{index.row() * 0.5:.2f}"
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):  # noqa: N802
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return f"C{section}"
        return None

    def widest_rows(self):
        return [self.long_row]


class TestTheWidthOfEachColumn:
    """RF-1 to RF-7, RF-16 and the time."""

    def test_it_fits_a_table_only_and_once(self):
        from ogr_ui.columns import fit_columns
        with _measuring():
            table = _table(["A"], [["1"]])
            first = fit_columns(table)
            assert fit_columns(table, elastic=()) is first and first.elastic is None
            try:
                fit_columns(QListWidget())
            except TypeError:
                return
            raise AssertionError("fit_columns() took a list")

    def test_a_wide_row_out_of_sight_counts(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            rows = [[str(i), "1.0"] for i in range(100)]
            rows[90][1] = "Latin Hypercube and something longer"
            table = _table(["ID", "Value"], rows, width=600, height=150)
            assert table.rowViewportPosition(90) > table.viewport().height()
            assert cuts(table) == []

    def test_a_large_table_is_measured_on_a_sample_and_the_rows_named(self):
        from ogr_ui.columns import SAMPLE, fit_columns
        from ogr_ui.testing.columns import cuts
        with _measuring():
            view = QTableView()
            _MADE.append(view)
            view.setModel(_Big())
            fitter = fit_columns(view)
            rows = fitter.rows(view.model())
            assert len(rows) <= SAMPLE + 2 and 4321 in rows and 4999 in rows
            view.resize(500, 200)
            view.show()
            _settle()
            assert cuts(view, rows=[0, 4321, 4999]) == []

    def test_a_floor_for_a_column_with_no_rows(self):
        from ogr_ui.columns import fitter_of, list_width
        with _measuring():
            texts = ["Joint property «p2» · friction angle (°)"]
            table = _table(["Data"], [], width=100, floors={0: lambda: list_width(texts)})
            assert fitter_of(table).needs[0] >= list_width(texts)
            plain = _table(["Data"], [], width=100)
            assert fitter_of(plain).needs[0] < list_width(texts)

    def test_the_room_left_is_shared_among_all_one_or_none(self):
        from ogr_ui.columns import fitter_of
        from ogr_ui.testing.columns import cuts
        with _measuring():
            rows = [["Factor of safety", "1.23", "—"]]
            table = _table(["Name", "Value", "Unit"], rows, width=700)
            header, needs = table.horizontalHeader(), fitter_of(table).needs
            extra = [header.sectionSize(c) - needs[c] for c in range(3)]
            assert sum(needs) + sum(extra) == table.viewport().width()
            assert min(extra) > 100 and max(extra) - min(extra) <= 1
            one = _table(["Name", "Value", "Unit"], rows, width=700, elastic=(0,))
            header, needs = one.horizontalHeader(), fitter_of(one).needs
            assert [header.sectionSize(c) for c in (1, 2)] == needs[1:]
            assert sum(header.sectionSize(c) for c in range(3)) == one.viewport().width()
            none = _table(["Name", "Value", "Unit"], rows, width=700, elastic=())
            header, needs = none.horizontalHeader(), fitter_of(none).needs
            assert [header.sectionSize(c) for c in range(3)] == needs
            assert not header.stretchLastSection()
            for each in (table, one, none):
                assert cuts(each) == []

    def test_without_room_the_table_scrolls_and_cuts_nothing(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            labels = [LONG_HEADER, "Force to Prevent Sliding (kN/m)", "Normal Force (kN/m)"]
            table = _table(labels, [["-422.44", "0.00", "455.30"]], width=150)
            assert table.horizontalScrollBar().maximum() > 0
            assert cuts(table) == []

    def test_the_table_asks_for_its_content_and_its_window_opens_at_it(self):
        from ogr_ui.columns import fitter_of, open_at_table_size
        with _measuring():
            parent = QWidget()
            _MADE.append(parent)
            parent.resize(300, 200)
            dialog = QDialog(parent)
            layout = QVBoxLayout(dialog)
            labels = ["Block"] + [LONG_HEADER] * 6
            table = _table(labels, [["1"] + ["-422.44"] * 6], show=False, adjust=True)
            layout.addWidget(table)
            dialog.show()
            _settle()
            fitter = fitter_of(table)
            assert table.sizeHint().width() >= fitter.content_width()
            open_at_table_size(dialog)
            _settle()
            screen = dialog.screen().availableGeometry()
            assert dialog.width() <= screen.width()
            assert table.viewport().width() >= min(fitter.content_width(), screen.width() - 80)
            small = QDialog(parent)
            QVBoxLayout(small).addWidget(_table(["A"], [["1"]], show=False, adjust=True))
            small.show()
            open_at_table_size(small, QSize(480, 320))
            assert small.width() >= 480 and small.height() >= 320

    def test_a_hundred_thousand_rows_within_the_threshold(self):
        from ogr_ui.columns import fit_columns
        with _measuring():
            view = QTableView()
            _MADE.append(view)
            view.setModel(_Big(rows=100_000, columns=10, long_row=77_777))
            view.resize(800, 300)
            start = time.perf_counter()
            fit_columns(view)
            view.show()
            _settle(1)
            spent = time.perf_counter() - start
            assert spent < 0.4, spent


# ======================================================================
class TestWhenItMeasuresAgain:
    """RF-8 to RF-11."""

    def test_boxes_that_change_what_they_show_in_both_themes(self):
        from ogr_ui.testing.columns import cuts
        for theme in ("light", "dark"):
            with _measuring(theme):
                table = _table(["Data", "Value", "Current"], [["", "", ""]], width=200)
                combo, box, label = QComboBox(), _number_box(), QLabel("0")
                combo.addItems(["FS"])
                box.setValue(1.0)
                for column, widget in enumerate((combo, box, label)):
                    table.setCellWidget(0, column, widget)
                _settle()
                assert cuts(table) == [], theme
                combo.addItem("Joint property «p2» · friction angle (°)")
                combo.setCurrentIndex(1)
                box.setSuffix(" kPa")
                box.setValue(-123456.75)
                label.setText("1234.56 kPa")
                _settle()
                assert cuts(table) == [], theme

    def test_a_new_model_rows_and_headers(self):
        from ogr_ui.columns import fit_columns
        from ogr_ui.testing.columns import cuts
        with _measuring():
            view = QTableView()
            _MADE.append(view)
            fit_columns(view)
            view.resize(300, 200)
            view.show()
            model = QStandardItemModel(1, 2)
            model.setHorizontalHeaderLabels(["A", "B"])
            view.setModel(model)
            _settle()
            assert cuts(view) == []
            other = QStandardItemModel(2, 3)
            other.setHorizontalHeaderLabels(["Name", "Value", "Dip direction (°)"])
            other.setData(other.index(1, 0), "a name much longer than before")
            view.setModel(other)
            _settle()
            assert cuts(view) == []
            other.setData(other.index(0, 1), "-1234567.890123")
            other.setHorizontalHeaderLabels(["Nombre", "Valor", "Dirección de buzamiento (°)"])
            _settle()
            assert cuts(view) == []

    def test_a_larger_font(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            table = _table(["Name", "Value"], [["Factor of safety", "1.23"]], width=200)
            narrow = table.columnWidth(0)
            font = QFont(table.font())
            font.setPointSizeF(font.pointSizeF() * 2)
            table.setFont(font)
            _settle()
            assert table.columnWidth(0) > narrow
            assert cuts(table) == []

    def test_a_width_dragged_is_kept_until_the_columns_change(self):
        from ogr_ui.columns import fitter_of
        from ogr_ui.testing.columns import cuts
        with _measuring():
            table = _table(["Name", "Value"], [["Factor of safety", "1.23"]], width=500)
            header, fitter = table.horizontalHeader(), fitter_of(table)
            header.resizeSection(0, header.sectionSize(0) + 40)  # Qt's, not the user's
            _settle()
            assert header.sectionSize(0) == fitter.widths()[0]
            edge = QPoint(header.sectionViewportPosition(1) + header.sectionSize(1) - 1,
                          header.height() // 2)
            QTest.mousePress(header.viewport(), Qt.MouseButton.LeftButton,
                             Qt.KeyboardModifier.NoModifier, edge)
            QTest.mouseMove(header.viewport(), edge + QPoint(60, 0))
            QTest.mouseRelease(header.viewport(), Qt.MouseButton.LeftButton,
                               Qt.KeyboardModifier.NoModifier, edge + QPoint(60, 0))
            dragged = header.sectionSize(1)
            table.resize(520, 200)
            _settle()
            assert header.sectionSize(1) == dragged and 1 in fitter.user
            table.setHorizontalHeaderLabels(["Nombre", "Valor"])
            _settle()
            assert 1 not in fitter.user
            assert cuts(table) == []

    def test_a_table_deleted_with_its_fitting_pending(self):
        with _measuring():
            table = _table(["A"], [["1"]])
            table.setItem(0, 0, QTableWidgetItem("2"))  # a measure pending
            _MADE.remove(table)
            table.deleteLater()
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            _settle()


# ======================================================================
class TestTheHeader:
    """RF-12 to RF-15."""

    def test_nineteen_long_headers_control_and_fitting(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            rows = [["-422.44"] * 19] * 3
            plain = _table([LONG_HEADER] * 19, rows, fitted=False)
            plain.resizeColumnsToContents()
            numbers = plain.sizeHintForColumn(0)
            assert plain.columnWidth(0) > 2 * numbers
            fitted = _table([LONG_HEADER] * 19, rows, width=200)
            assert fitted.columnWidth(0) < plain.columnWidth(0) * 0.75
            assert cuts(fitted) == []

    def test_on_two_lines_and_the_model_keeps_it_whole_in_both_themes(self):
        from ogr_ui.testing.columns import cuts
        for theme in ("light", "dark"):
            with _measuring(theme):
                table = _table(["Mode", LONG_HEADER], [["Sliding", "0.00"]], width=200)
                header = table.horizontalHeader()
                assert header.shown_text(0) == "Mode"
                assert header.shown_text(1).count("\n") == 1, theme
                assert header.shown_text(1).replace("\n", " ") == LONG_HEADER
                assert header.sectionSize(1) < header.need(1, LONG_HEADER).width()
                assert header.height() >= 2 * header.fontMetrics().lineSpacing()
                assert table.model().headerData(1, Qt.Orientation.Horizontal) == LONG_HEADER
                assert cuts(table) == [], theme

    def test_a_header_without_spaces_takes_its_width(self):
        from ogr_ui.testing.columns import cuts
        with _measuring():
            table = _table(["Displacement(mm)"], [["1"]], width=100)
            assert "\n" not in table.horizontalHeader().shown_text(0)
            assert cuts(table) == []

    def test_a_header_narrowed_by_hand_says_itself_whole(self):
        with _measuring():
            table = _table(["Name", "Dip direction (°)"], [["Joint 1", "180.00"]], width=300)
            header = table.horizontalHeader()
            header.resizeSection(1, 20)
            _settle(1)
            centre = QPoint(header.sectionViewportPosition(1) + 10, header.height() // 2)
            event = QHelpEvent(QEvent.Type.ToolTip, centre, header.viewport().mapToGlobal(centre))
            assert header.viewportEvent(event)
            assert QToolTip.text() == "Dip direction (°)"
            QToolTip.hideText()
            # the model's own tooltip wins: the header does not show the label
            table.horizontalHeaderItem(1).setToolTip("its own")
            header.viewportEvent(event)
            assert QToolTip.text() != "Dip direction (°)"
            QToolTip.hideText()

    def test_each_line_is_cut_with_an_ellipsis(self):
        from PySide6.QtWidgets import QStyleOptionHeaderV2
        with _measuring():
            table = _table(["Mode", LONG_HEADER], [["Sliding", "0.00"]], width=200)
            header = table.horizontalHeader()
            header.resizeSection(1, 40)
            option = QStyleOptionHeaderV2()
            header.initStyleOption(option)
            header.initStyleOptionForIndex(option, 1)
            lines = option.text.split("\n")
            assert len(lines) == 2 and all(line.endswith("…") for line in lines), lines

    def test_on_one_line_when_the_program_says_so(self):
        from ogr_ui.columns import FittedHeader
        from ogr_ui.testing.columns import cuts
        with _measuring():
            table = _table(["Mode", LONG_HEADER], [["Sliding", "0.00"]], width=200,
                           wrap_headers=False)
            header = table.horizontalHeader()
            assert type(header) is QHeaderView
            assert header.sectionSize(1) >= header.sectionSizeFromContents(1).width()
            assert cuts(table) == []
            assert not isinstance(header, FittedHeader)

    def test_a_header_of_the_program_is_kept(self):
        from ogr_ui.testing.columns import cuts

        class Numbered(QHeaderView):
            pass

        with _measuring():
            table = _table(["Mode", LONG_HEADER], [["Sliding", "0.00"]], fitted=False, show=False)
            own = Numbered(Qt.Orientation.Horizontal, table)
            table.setHorizontalHeader(own)
            from ogr_ui.columns import fit_columns
            fit_columns(table)
            table.show()
            _settle()
            assert table.horizontalHeader() is own
            assert cuts(table) == []

    def test_hidden_columns_sorting_and_a_hidden_header_are_kept(self):
        from ogr_ui.columns import fit_columns
        from ogr_ui.testing.columns import cuts
        with _measuring():
            table = _table(["Name", "Secret", "Value"],
                           [["b", "x", "2"], ["a", "y", "1"]], fitted=False, show=False)
            table.setSortingEnabled(True)
            table.sortByColumn(2, Qt.SortOrder.DescendingOrder)
            table.setColumnHidden(1, True)
            fit_columns(table)
            table.show()
            _settle()
            header = table.horizontalHeader()
            assert header.isSectionHidden(1) and header.sectionSize(1) == 0
            assert header.isSortIndicatorShown()
            assert header.sortIndicatorSection() == 2
            assert header.sortIndicatorOrder() == Qt.SortOrder.DescendingOrder
            assert table.isSortingEnabled()
            assert cuts(table) == []
            bare = _table(["A", "B"], [["1", "2"]], fitted=False, show=False)
            bare.horizontalHeader().hide()
            fit_columns(bare)
            bare.show()
            _settle()
            assert bare.horizontalHeader().isHidden()


# ======================================================================
class TestTheList:
    """RF-17."""

    def test_as_wide_as_its_longest_entry_each_whole_in_its_tooltip(self):
        from ogr_ui.columns import fit_list
        from ogr_ui.testing.columns import cuts
        with _measuring():
            parent = QWidget()
            _MADE.append(parent)
            layout = QVBoxLayout(parent)
            listing = QListWidget()
            listing.addItems(["EN 1997-1, design approach 2, combination 1",
                              "EN 1997-1, design approach 2, combination 2"])
            layout.addWidget(listing)
            fit_list(listing)
            fit_list(listing)
            parent.resize(60, 200)
            parent.show()
            _settle()
            assert cuts(listing) == []
            assert [listing.item(r).toolTip() for r in range(2)] == \
                [listing.item(r).text() for r in range(2)]
            listing.addItem("A longer name of a design standard than any before it")
            _settle()
            assert cuts(listing) == []
            assert listing.item(2).toolTip() == listing.item(2).text()
            try:
                fit_list(QTableWidget())
            except TypeError:
                return
            raise AssertionError("fit_list() took a table")
