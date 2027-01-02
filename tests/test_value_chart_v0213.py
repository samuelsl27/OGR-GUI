# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
OGR GUI 0.2.13 — a point singled out on a chart, and one value for each name
(spec 026, RF-1 to RF-6). The pieces are OGR Slip2D's (its v0.1.625).

The invariants: the point is where it is said, with a line to each axis, and
its label can be read even when no series has a name (Slip2D's was lost
there); without a point the chart is the one of 0.2.12; the value chart has
one line for each name, the first on top, a dot where there is a value and
the program's text in every line, also in that of a value that is not a
number (Slip2D's stayed empty); and nothing is modal.

Author: Samuel Sáez López
"""
from __future__ import annotations

import contextlib

SERIES = [("Moment", [0.0, 1.0, 2.0], [1.5, 1.4, 1.2]),
          ("Force", [0.0, 1.0, 2.0], [1.1, 1.3, 1.6])]
ROWS = [("Bishop", 1.234, "1.234"), ("Spencer", None, "did not converge"),
        ("Janbu", float("nan"), "no number"), ("GLE", 1.31, "1.310")]


@contextlib.contextmanager
def _owner():
    from PySide6.QtWidgets import QApplication, QDialog, QMainWindow
    app = QApplication.instance() or QApplication([])
    raw = QDialog.exec

    def modal(*_a, **_k):
        raise AssertionError("a modal window")
    QDialog.exec = modal
    w = QMainWindow()
    try:
        yield w
    finally:
        QDialog.exec = raw
        for dlg in list(getattr(w, "_chart_windows", [])):
            dlg.close()
            dlg.setParent(None)
            dlg.deleteLater()
        w.deleteLater()
        app.processEvents()


def _axes(dlg):
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
    canvas, = dlg.findChildren(FigureCanvasQTAgg)
    canvas.draw()
    return canvas.figure.axes[0]


def _xy(owner, series=SERIES, **kw):
    from ogr_ui.xy_chart import show_xy_chart
    return _axes(show_xy_chart(owner, "t", series, "x", "y", **kw))


def _values(owner, rows=ROWS):
    from ogr_ui.xy_chart import show_value_chart
    return show_value_chart(owner, "Results", rows, "Factor")


def _names(ax):
    legend = ax.get_legend()
    return [t.get_text() for t in legend.get_texts()] if legend else []


class TestAPointSingledOut:
    def test_it_is_there_with_a_line_to_each_axis(self):
        with _owner() as w:
            ax = _xy(w, mark=(1.4, 1.35, "result"))
            _moment, _force, down, across, point = ax.lines
            assert set(down.get_xdata()) == {1.4}
            assert set(across.get_ydata()) == {1.35}
            assert point.get_xydata().tolist() == [[1.4, 1.35]]
            assert _names(ax) == ["Moment", "Force", "result"]

    def test_its_label_is_read_with_a_series_without_a_name(self):
        with _owner() as w:
            nameless = [("", [0, 1], [0, 1])]
            assert _names(_xy(w, nameless, mark=(0.5, 0.5, "here"))) \
                == ["here"]
            assert _names(_xy(w, nameless, mark=(0.5, 0.5, ""))) == []

    def test_one_out_of_the_series_is_seen(self):
        with _owner() as w:
            ax = _xy(w, mark=(9.0, 7.0, "far"))
            assert ax.get_xlim()[1] > 9.0 and ax.get_ylim()[1] > 7.0

    def test_without_one_it_is_the_chart_of_always(self):
        with _owner() as w:
            ax = _xy(w)
            assert [ln.get_label() for ln in ax.lines] == ["Moment", "Force"]
            assert _names(ax) == ["Moment", "Force"]
            assert _names(_xy(w, [("", [0, 1], [0, 1])])) == []


class TestOneValueForEachName:
    def test_the_order_the_dots_and_the_texts(self):
        with _owner() as w:
            ax = _axes(_values(w))
            assert [t.get_text() for t in ax.get_yticklabels()] \
                == [name for name, _v, _t in ROWS]
            low, high = ax.get_ylim()
            assert low > high                       # the first one on top
            dots, = ax.lines
            assert dots.get_xydata().tolist() == [[1.234, 0], [1.31, 3]]
            assert not ax.patches                   # and no bars
            assert {t.get_text(): t.xy[1] if hasattr(t, "xy")
                    else t.get_position()[1] for t in ax.texts} \
                == {text: k for k, (_n, _v, text) in enumerate(ROWS)}
            assert ax.get_xlabel() == "Factor"

    def test_it_is_not_modal_and_is_kept(self):
        with _owner() as w:
            dlg = _values(w)
            assert not dlg.isModal() and dlg.isVisible()
            assert dlg.windowTitle() == "Results" and dlg.parent() is w
            other = _values(w)
            assert w._chart_windows == [dlg, other]

    def test_no_value_or_no_row_opens_the_same(self):
        with _owner() as w:
            for rows in ([], [("A", None, "why")],
                         [("A", float("inf"), "why")]):
                ax = _axes(_values(w, rows))
                assert [t.get_text() for t in ax.texts] \
                    == [text for _n, _v, text in rows]

    def test_its_axis_does_not_take_the_locale(self):
        import matplotlib
        from matplotlib.ticker import ScalarFormatter
        with _owner() as w, matplotlib.rc_context(
                {"axes.formatter.use_locale": True}):
            fmt = _axes(_values(w)).xaxis.get_major_formatter()
            assert isinstance(fmt, ScalarFormatter)
            assert fmt.get_useLocale() is False
