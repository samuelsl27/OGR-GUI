# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""
OGR GUI 0.2.13 — the colour legend over a corner of a view, and on paper
(spec 025, RF-1 to RF-10). The pieces are OGR Slip2D's (its v0.1.625).

The invariants: it stands in the corner it is told, clear of what the view
draws on its edges, whatever the size of the view; a view smaller than the
legend shows its beginning (Slip2D's lost its title there); the mouse goes
through; on paper its texts are black in any theme; back in a panel it is
painted as one that never left it; and taking the view or the legend apart
writes no error (Slip2D's did).

Author: Samuel Sáez López
"""
from __future__ import annotations

import contextlib
import gc
import sys

from PySide6.QtCore import QPoint, QSize, Qt
from PySide6.QtGui import QColor, QImage, QPalette

from ogr_ui.widgets.legend import CORNERS, PANEL, ColourScaleLegend

_BANDS = ["#0000ff", "#00ff00", "#ff0000"]


def _app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def _configured(title="Factor"):
    legend = ColourScaleLegend()
    legend.configure(0.0, 3.0, lambda v: "#00ff00", title=title, bands=_BANDS,
                     labels=["0", "1", "2", "3+"])
    return legend


@contextlib.contextmanager
def _over(w=600, h=400, corner="top_left", inset=(0, 0), title="Factor"):
    import shiboken6
    from PySide6.QtWidgets import QGraphicsView
    app = _app()
    view = QGraphicsView()
    view.resize(w, h)
    view.show()
    legend = _configured(title)
    legend.stick_to(view, corner, inset)
    legend.show()
    app.processEvents()
    try:
        yield view, legend
    finally:
        for widget in (legend, view):
            if shiboken6.isValid(widget):
                shiboken6.delete(widget)
        app.processEvents()


def _gaps(view, legend):
    """Free pixels at the left, top, right and bottom of the legend."""
    room, me = view.viewport().geometry(), legend.geometry()
    return (me.left() - room.left(), me.top() - room.top(),
            room.right() - me.right(), room.bottom() - me.bottom())


def _painted(legend, size=QSize(120, 200)):
    legend.resize(size)
    image = QImage(size, QImage.Format.Format_ARGB32)
    image.fill(QColor("#ffffff"))
    legend.render(image, QPoint())
    return image


def _colours(image):
    return {image.pixelColor(x, y).name(QColor.NameFormat.HexArgb)
            for x in range(image.width()) for y in range(image.height())}


class TestItsPlace:
    def test_each_corner_clear_of_the_edges(self):
        for corner in CORNERS:
            with _over(corner=corner, inset=(36, 16)) as (view, legend):
                left, top, right, bottom = _gaps(view, legend)
                if corner.endswith("left"):
                    assert left == 36 + 8 and right > left, corner
                else:
                    assert right == 8 and left > 36, corner
                if corner.startswith("top"):
                    assert top == 8 and bottom > top, corner
                else:
                    assert bottom == 16 + 8 and top > bottom, corner
                assert legend.corner() == corner

    def test_it_keeps_it_when_the_view_changes(self):
        for corner in CORNERS:
            with _over(corner=corner) as (view, legend):
                near = [i for i, g in enumerate(_gaps(view, legend)) if g == 8]
                assert len(near) == 2
                for size in ((900, 700), (420, 300)):
                    view.resize(*size)
                    _app().processEvents()
                    gaps = _gaps(view, legend)
                    assert [gaps[i] for i in near] == [8, 8], (corner, size)

    def test_a_view_smaller_than_it_shows_its_beginning(self):
        for corner in CORNERS:
            for size in ((300, 170), (300, 190), (90, 120)):
                with _over(*size, corner=corner,
                           inset=(36, 16)) as (view, legend):
                    left, top, _r, _b = _gaps(view, legend)
                    assert left >= 0 and top >= 0, (corner, size)

    def test_from_one_corner_or_view_to_another(self):
        with _over() as (view, legend), _over() as (other, _second):
            legend.stick_to(view, "bottom_right")
            assert legend.isVisible() and legend.parent() is view
            legend.stick_to(other, "top_right")
            legend.show()
            assert legend.parent() is other
            before = legend.geometry()
            view.resize(300, 300)
            _app().processEvents()
            assert legend.geometry() == before      # the first one let it go

    def test_an_unknown_corner_is_refused_naming_it(self):
        with _over() as (view, legend):
            for corner in ("middle", PANEL, None):
                try:
                    legend.stick_to(view, corner)
                except ValueError as exc:
                    assert repr(corner) in str(exc)
                else:
                    raise AssertionError(corner)
            assert legend.corner() == "top_left"

    def test_the_mouse_goes_through_to_the_view(self):
        with _over() as (view, legend):
            at = legend.geometry().center()
            assert view.childAt(at) is view.viewport()
            legend.leave_view()
            assert not legend.testAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents)


class TestWhatItPaints:
    def test_back_in_a_panel_it_is_as_if_it_never_left(self):
        import shiboken6
        _app()
        never = _configured()
        try:
            with _over(inset=(36, 16)) as (_view, legend):
                legend.set_background(True)
                legend.leave_view()
                assert legend.corner() is None and legend.parent() is None
                assert _painted(legend) == _painted(never)
        finally:
            shiboken6.delete(never)

    def test_the_background_covers_the_view_or_not(self):
        with _over() as (_view, legend):
            size = legend.size()
            assert not legend.has_background()
            bare = legend.paper_image(1.0)
            legend.set_background(True)
            assert legend.has_background()
            covered = legend.paper_image(1.0)
            x, y = size.width() - 4, 3
            assert bare.pixelColor(x, y).alpha() == 0
            assert covered.pixelColor(x, y) == QColor("#ffffff")
            assert covered.pixelColor(0, size.height() // 2).alpha() > 0
            # on the screen, with the colour of the window
            palette = legend.palette()
            palette.setColor(QPalette.ColorRole.Window, QColor("#123456"))
            legend.setPalette(palette)
            on_screen = legend.grab().toImage()
            ratio = on_screen.devicePixelRatio()
            assert on_screen.pixelColor(int(x * ratio), int(y * ratio)) \
                == QColor("#123456")

    def test_on_paper_it_is_black_in_any_theme(self):
        with _over(title="") as (_view, legend):
            legend.set_background(True)
            images = []
            # the window in a colour and not in a grey: the soft edge of a
            # black letter on white goes through any grey
            window = QColor("#205080")
            for ink in ("#000000", "#ffffff", "#ff00ff"):
                palette = legend.palette()
                palette.setColor(QPalette.ColorRole.WindowText, QColor(ink))
                palette.setColor(QPalette.ColorRole.Window, window)
                legend.setPalette(palette)
                images.append(legend.paper_image(2.0))
            assert images[0] == images[1] == images[2], [
                sorted(_colours(i) ^ _colours(images[0]))[:9] for i in images]
            shown = _colours(images[0])
            assert {"#ffffffff", "#ff000000"} <= shown, sorted(shown)[:9]
            assert "#ff205080" not in shown, sorted(shown)[:9]

    def test_on_paper_it_has_the_pixels_asked_for(self):
        with _over() as (_view, legend):
            for ratio in (1.0, 2.5, 6.25):
                image = legend.paper_image(ratio)
                assert image.devicePixelRatio() == ratio
                assert image.width() == round(legend.width() * ratio)
                assert image.height() == round(legend.height() * ratio)
                # the colours of the bands, all there
                assert {"#ff0000ff", "#ff00ff00", "#ffff0000"} \
                    <= _colours(image)

    def test_on_paper_from_a_panel(self):
        import shiboken6
        _app()
        legend = _configured()
        try:
            legend.resize(120, 200)
            legend.set_background(True)         # of a view: not of a panel
            image = legend.paper_image(1.0)
            assert image.pixelColor(118, 198).alpha() == 0
        finally:
            shiboken6.delete(legend)


class TestTakenApart:
    def test_no_error_in_any_order(self):
        """An exception inside an event filter cannot reach the caller:
        PySide prints it, so the test listens where it is printed."""
        import io
        import shiboken6
        from PySide6.QtWidgets import QGraphicsView
        app = _app()
        said, before = io.StringIO(), (sys.stderr, sys.unraisablehook,
                                       sys.excepthook)
        sys.stderr = said
        sys.unraisablehook = lambda u: said.write(repr(u.exc_value))
        sys.excepthook = lambda *a: said.write(repr(a[1]))
        try:
            # "both": the legend keeps its view, and the view its child: only
            # the collector ends them, and it empties the legend first
            for first in ("view", "legend", "both"):
                view, legend = QGraphicsView(), _configured()
                view.show()
                legend.stick_to(view, "top_left")
                legend.show()
                if first == "view":
                    shiboken6.delete(view)
                elif first == "legend":
                    shiboken6.delete(legend)
                    view.resize(333, 222)
                    app.processEvents()
                del view, legend
                gc.collect()
                app.processEvents()
        finally:
            sys.stderr, sys.unraisablehook, sys.excepthook = before
        assert said.getvalue() == "", said.getvalue()
