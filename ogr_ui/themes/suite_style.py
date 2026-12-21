# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
The style of the suite: the platform's style with the arrows of a numeric
field and the chosen row of a list drawn here (OGR GUI 0.2.7, spec 015).

OGR InfraBlock's R01-28, measured on Windows 11 at 150 %:

* the sheets of the themes give ``QSpinBox`` and ``QDoubleSpinBox`` a box
  and a fill and nothing to their buttons, so Qt draws the box by the sheet
  and asks the style beneath for the arrows (``PE_IndicatorSpinUp`` and
  ``PE_IndicatorSpinDown``): ``windows11`` does not draw them that way and
  ``Fusion`` leaves a dot (0 and 3 pixels at 3:1 in the button). Here they
  are a triangle in the colour of the text of the field, in the theme's
  ``disabled`` one where the field cannot go that way or is disabled;
* with ``windows11`` the background of a chosen row is the style's, a grey
  almost as the list's (1.03 in dark, 1.09 in light), not the selection
  colour of the sheet. Here the row is filled with the selection colour of
  the option and marked with a bar of 3 px at its left, in the colour of
  the role ``selection_mark`` of the active theme, once per row (in the
  first cell of a row of a table); whether the style beneath asks for the
  panel of the row (``PE_PanelItemViewItem``) or paints the whole row itself
  (``CE_ItemViewItem``, ``windows11``).

Everything else is drawn by the style beneath. The program puts it on once,
at start, with :func:`install_style` (the owner's decision of 2026-12-21:
not inside ``apply_theme``, so that the application's style does not change
with the first theme and the leak check of every program's runner stays as
it is); the tests take it off with :func:`remove_style` (rule 5).

From OGR InfraBlock's local copy (``ogr_infrablock/gui/theme.py``, its
spec 001, decision 55), which it removes when this comes.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPalette, QPolygonF
from PySide6.QtWidgets import (QApplication, QDoubleSpinBox, QProxyStyle,
                               QSpinBox, QStyle, QStyleFactory,
                               QStyleOptionViewItem)

#: The width of the bar of a chosen row, in pixels.
ROW_BAR = 3

#: The property of the application that says the style is on: the name of
#: the style beneath, to put back.
_BASE = "ogr_ui_suite_style_base"

_UP = (QStyle.PrimitiveElement.PE_IndicatorSpinUp,
       QStyle.PrimitiveElement.PE_IndicatorSpinPlus)
_SPIN = _UP + (QStyle.PrimitiveElement.PE_IndicatorSpinDown,
               QStyle.PrimitiveElement.PE_IndicatorSpinMinus)
#: Where a cell is in its row when it carries the bar: a list's row
#: (Invalid), the first cell of a table's, or the only one.
_FIRST = (QStyleOptionViewItem.ViewItemPosition.Invalid,
          QStyleOptionViewItem.ViewItemPosition.Beginning,
          QStyleOptionViewItem.ViewItemPosition.OnlyOne)


class SuiteStyle(QProxyStyle):
    """The style beneath, with the arrows of the numeric fields and the
    chosen row of an item view drawn here."""

    def drawPrimitive(self, element, option, painter, widget=None):  # noqa: N802
        if element in _SPIN:
            self._arrow(element, option, painter, _can_go(element, option,
                                                          widget))
            return
        if (element == QStyle.PrimitiveElement.PE_PanelItemViewItem
                and option.state & QStyle.StateFlag.State_Selected):
            self._chosen_row(option, painter)
            return
        super().drawPrimitive(element, option, painter, widget)

    def drawControl(self, element, option, painter, widget=None):  # noqa: N802
        # «windows11» paints the chosen row of a view itself, inside this
        # control, without asking for PE_PanelItemViewItem: the row is
        # painted here and the style paints the rest as for a row not
        # chosen, with the text in the colour of a chosen one
        if (element == QStyle.ControlElement.CE_ItemViewItem
                and option.state & QStyle.StateFlag.State_Selected):
            self._chosen_row(option, painter)
            plain = QStyleOptionViewItem(option)
            plain.state &= ~QStyle.StateFlag.State_Selected
            for group in (QPalette.ColorGroup.Active,
                          QPalette.ColorGroup.Inactive):
                plain.palette.setColor(
                    group, QPalette.ColorRole.Text,
                    option.palette.color(group,
                                         QPalette.ColorRole.HighlightedText))
            super().drawControl(element, plain, painter, widget)
            return
        super().drawControl(element, option, painter, widget)

    @staticmethod
    def _arrow(element, option, painter, enabled: bool) -> None:
        # as large as the button lets: «windows11» puts its two buttons side
        # by side, the others one over the other
        rect = option.rect
        half = max(3.0, min(rect.width() * 0.36, rect.height() * 0.32))
        height = 1.1 * half
        cx = rect.x() + rect.width() / 2.0
        cy = rect.y() + rect.height() / 2.0
        if element in _UP:
            tip, base = cy - height / 2.0, cy + height / 2.0
        else:
            tip, base = cy + height / 2.0, cy - height / 2.0
        # Not the disabled colour of the palette: a sheet that gives the
        # field a ``color`` gives it to every group, and the arrow at the
        # end of the range looked enabled in the dark theme
        if enabled:
            colour = option.palette.color(QPalette.ColorGroup.Normal,
                                          QPalette.ColorRole.Text)
        else:
            from ogr_ui.themes import theme_color
            colour = QColor(theme_color("disabled"))
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(colour)
        painter.drawPolygon(QPolygonF([QPointF(cx - half, base),
                                       QPointF(cx + half, base),
                                       QPointF(cx, tip)]))
        painter.restore()

    @staticmethod
    def _chosen_row(option, painter) -> None:
        from ogr_ui.themes import theme_color
        painter.save()
        painter.fillRect(option.rect,
                         option.palette.color(QPalette.ColorRole.Highlight))
        if option.viewItemPosition in _FIRST:
            rect = option.rect
            painter.fillRect(rect.x(), rect.y(), ROW_BAR, rect.height(),
                             QColor(theme_color("selection_mark")))
        painter.restore()


def _can_go(element, option, widget) -> bool:
    """Whether the field can go the way of the arrow ``element``. The style
    clears ``State_Enabled`` where it cannot, except ``windowsvista``, which
    passes both ways enabled at the end of the range: a spin box of Qt is
    asked itself."""
    if not option.state & QStyle.StateFlag.State_Enabled:
        return False
    if isinstance(widget, (QSpinBox, QDoubleSpinBox)):
        if widget.isReadOnly():
            return False
        if widget.wrapping():
            return True
        if element in _UP:
            return widget.value() < widget.maximum()
        return widget.value() > widget.minimum()
    return True


def _application(app):
    return app if app is not None else QApplication.instance()


def installed(app=None) -> bool:
    """Whether the style of the suite is on in ``app`` (the running
    application by default)."""
    app = _application(app)
    return app is not None and bool(app.property(_BASE))


def _base_name(app) -> str:
    """The name of the application's style. With a sheet, ``app.style()``
    is the sheet's, with no name: the sheet is taken off for a moment to
    read the one beneath."""
    name = app.style().name()
    if name:
        return name
    sheet = app.styleSheet()
    if sheet:
        app.setStyleSheet("")
        try:
            name = app.style().name()
        finally:
            app.setStyleSheet(sheet)
    return name or "fusion"


def install_style(app=None) -> None:
    """Put the style of the suite over the style ``app`` has (the running
    application by default), once: a second call changes nothing. Called by
    the program at start, before or after its theme."""
    app = _application(app)
    if app is None or installed(app):
        return
    name = _base_name(app)
    base = QStyleFactory.create(name) or QStyleFactory.create("fusion")
    app.setProperty(_BASE, base.name() or name)
    app.setStyle(SuiteStyle(base))


def remove_style(app=None) -> None:
    """Put back the style that was beneath the style of the suite (the
    tests, rule 5); nothing when it is not on."""
    app = _application(app)
    if app is None or not installed(app):
        return
    name = str(app.property(_BASE))
    app.setStyle(QStyleFactory.create(name) or QStyleFactory.create("fusion"))
    app.setProperty(_BASE, None)
