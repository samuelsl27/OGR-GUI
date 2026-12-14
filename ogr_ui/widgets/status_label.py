# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""
A label for the status bar that does not widen the window (OGR GUI 0.2.2,
spec 008).

A plain ``QLabel`` asks for its whole text as its minimum width, and the
permanent widgets of a status bar add up to the minimum width of the
window. OGR SupraBlock joined in one such label the overturning notes of a
probabilistic run: with 10 000 samples the window asked for 2 247 240 px,
Windows could not create its surface and the program aborted, losing the
work (its R01-36, 2026-12-14). Fixing only the minimum is not enough: the
preferred width stayed at the whole text, and a window fitted to its
content (``adjustSize()``) grew the same.

:class:`StatusLabel` is a ``QLabel`` used as one -- ``setText``, ``text``,
``setToolTip``, a style sheet, ``setAccessibleName`` -- that:

* is at least 6 average characters of its font wide and prefers its text
  on one line up to 60 of them, and is one line of its font high, whatever
  its text (so both grow with a larger system font);
* shows a text with marks without them (``<b>FS 1.05</b>`` is «FS 1.05»),
  when a plain label would paint it with format: always with
  ``Qt.RichText``, never with ``Qt.PlainText``, by ``Qt.mightBeRichText``
  with ``Qt.AutoText`` (the default), and Markdown's with
  ``Qt.MarkdownText``;
* shows a text with line breaks on one line, with « · » for each run of
  breaks;
* paints itself: all of that line that fits from the start, ending in «…»
  when it does not fit (or only «…» when not even a letter does), with the
  colour, the font and the alignment of a label, enabled or not;
* while its text is cut, gives it whole in its tooltip, without marks and
  with its line breaks, and under it the tooltip the program gave, if any:
  at most its first 20 lines, each cut with «…» at the width of the
  screen, and a line «…» if there are more (a tooltip with SupraBlock's
  10 000 notes would be taller than the screen). While the text is whole,
  the tooltip is the program's, or none.

What is painted is :meth:`StatusLabel.shown_text`, and what a tooltip would
show now, :meth:`StatusLabel.shown_tool_tip`. ``toolTip()`` and
``setToolTip()`` stay the program's. ``text()`` is always the text the
program gave, marks and breaks included, and a screen reader reads it whole
without its marks (as it reads a ``QLabel``), unless the program gives an
accessible name of its own. The label is one line: ``setWordWrap`` does not
change its size.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import re

from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtGui import QFontMetrics, QPainter, QPalette, QTextDocumentFragment
from PySide6.QtGui import Qt as QtGui_Qt
from PySide6.QtWidgets import QLabel, QToolTip

#: The narrowest the label gets, in average characters of its font (RF-2).
MIN_CHARS = 6
#: The widest the label asks to be, in average characters of its font (RF-3).
MAX_CHARS = 60
#: What a run of line breaks is shown as (RF-11).
BREAK = " · "
#: The end of a cut text (RF-6).
ELLIPSIS = "…"
#: The most lines of the whole text a tooltip gives (RF-15).
TIP_LINES = 20
#: Room kept on the screen for the tooltip's own margins, in pixels.
TIP_MARGIN_PX = 32

_BREAKS = re.compile("[\r\n\u2028\u2029]+")
_LINE = re.compile("\r\n|[\r\n\u2028\u2029]")


def one_line(text: str) -> str:
    """``text`` on one line: each run of line breaks becomes « · », and the
    pieces left empty (or only spaces) by breaks at either end or in a row
    are dropped; each piece loses the spaces around it. A text with no
    break is returned as it is."""
    if not _BREAKS.search(text):
        return text
    pieces = (p.strip() for p in _BREAKS.split(text))
    return BREAK.join(p for p in pieces if p)


def without_marks(text: str, fmt=Qt.AutoText) -> str:
    """``text`` as a plain ``QLabel`` with ``fmt`` would show it, without
    its marks: what it would paint with format loses them, and the rest is
    returned as it is. Paragraphs and ``<br>`` become line breaks."""
    if fmt == Qt.PlainText:
        return text
    if fmt == Qt.MarkdownText:
        return QTextDocumentFragment.fromMarkdown(text).toPlainText()
    if fmt == Qt.RichText or QtGui_Qt.mightBeRichText(text):
        return QTextDocumentFragment.fromHtml(text).toPlainText()
    return text


def elide(fm: QFontMetrics, line: str, width: int) -> str:
    """All of ``line`` that fits in ``width`` pixels of ``fm`` from the
    start, with «…» when it does not fit, and «…» alone when not even a
    letter does; ``""`` for an empty line.

    Eliding a huge line measures all of it (96 ms for a million
    characters). When no character is narrower than one pixel, a prefix one
    character longer than the width in pixels does not fit either, and Qt
    cuts it where it would cut the whole; with narrower characters the
    prefix may fit, and then the whole is cut."""
    if not line:
        return ""
    width = max(width, 0)
    cut = None
    if len(line) > width + 1:
        head = line[:width + 1]
        cut = fm.elidedText(head, Qt.ElideRight, width)
        if cut == head:
            cut = None
    if cut is None:
        cut = fm.elidedText(line, Qt.ElideRight, width)
    return cut if cut else ELLIPSIS


class StatusLabel(QLabel):
    """A one-line label whose size does not depend on its text (spec 008)."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        # With marks in a huge text, the mouse over a label with text
        # interaction makes Qt lay out the whole document (plan 008)
        self.setTextInteractionFlags(Qt.NoTextInteraction)
        self._source = None     # (text, format) the two below are from
        self._plain = ""        # the text without its marks, breaks kept
        self._line = ""         # and on one line
        self._cut_key = None    # (line, width, font) the cut below is for
        self._cut = ""

    # ------------------------------------------------------------------
    def _prepare(self) -> None:
        """The text without marks and on one line, made again only when
        ``text()`` or ``textFormat()`` changed: ``QLabel.setText``,
        ``clear`` and ``setNum`` are C++ calls a Python override would not
        hear of, and each already asks for a new size and a repaint."""
        source = (self.text(), self.textFormat())
        if source != self._source:
            self._source = source
            self._plain = without_marks(*source)
            self._line = one_line(self._plain)

    def _one_line(self) -> str:
        self._prepare()
        return self._line

    def plain_text(self) -> str:
        """The text without its marks, its line breaks kept."""
        self._prepare()
        return self._plain

    def _margins(self) -> QSize:
        m = self.contentsMargins()
        return QSize(m.left() + m.right() + 2 * self.margin(),
                     m.top() + m.bottom() + 2 * self.margin())

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        fm = self.fontMetrics()
        return QSize(MIN_CHARS * fm.averageCharWidth(), fm.height()) \
            + self._margins()

    def sizeHint(self) -> QSize:  # noqa: N802
        fm = self.fontMetrics()
        cap = MAX_CHARS * fm.averageCharWidth()
        line = self._one_line()
        # a prefix of ``cap`` characters is enough to know whether the line
        # reaches the cap whenever no character is narrower than one pixel;
        # measuring the whole of a huge text would take 75 ms a call
        width = min(fm.horizontalAdvance(line[:cap]), cap)
        width = max(width, MIN_CHARS * fm.averageCharWidth())
        return QSize(width, fm.height()) + self._margins()

    # ------------------------------------------------------------------
    def _text_rect(self):
        m = self.margin()
        return self.contentsRect().adjusted(m, m, -m, -m)

    def shown_text(self) -> str:
        """What the label paints at its present width: its text on one
        line, whole if it fits, else all that fits from the start and
        «…» (RF-6). Made again when the text, the width or the font
        change (RF-7)."""
        line = self._one_line()
        width = self._text_rect().width()
        key = (line, width, self.font().toString())
        if key != self._cut_key:
            self._cut_key = key
            self._cut = elide(self.fontMetrics(), line, width)
        return self._cut

    def is_cut(self) -> bool:
        """Whether the label shows less than its text on one line."""
        return self.shown_text() != self._one_line()

    def shown_tool_tip(self) -> str:
        """The tooltip the label would show now: while the text is cut, the
        whole text (its first 20 lines, each at most the width of the
        screen) and under it the program's tooltip, as HTML; while it is
        whole, the program's tooltip as it gave it, or ``""`` (RF-8, RF-9,
        RF-15)."""
        own = self.toolTip()
        if not self.is_cut():
            return own
        fm = QFontMetrics(QToolTip.font())
        screen = self.screen()
        room = (screen.availableGeometry().width() if screen is not None
                else 1024) - TIP_MARGIN_PX
        lines = _LINE.split(self.plain_text(), TIP_LINES)
        shown = [elide(fm, ln, room) for ln in lines[:TIP_LINES]]
        if len(lines) > TIP_LINES:
            shown.append(ELLIPSIS)
        # escaped, so that Qt never reads a text with «<» as format
        tip = QtGui_Qt.convertFromPlainText("\n".join(shown),
                                            Qt.WhiteSpaceNormal)
        if own:
            tip += own if QtGui_Qt.mightBeRichText(own) else \
                QtGui_Qt.convertFromPlainText(own, Qt.WhiteSpaceNormal)
        return tip

    # ------------------------------------------------------------------
    def event(self, event) -> bool:
        """A tooltip asked for while the text is cut shows the composed one;
        any other, as in a QLabel (the program's, or the parent's when it
        has none)."""
        if event.type() == QEvent.ToolTip and self.is_cut():
            QToolTip.showText(event.globalPos(), self.shown_tool_tip(), self)
            return True
        return super().event(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        try:
            self.drawFrame(painter)
            self.style().drawItemText(
                painter, self._text_rect(), int(self.alignment()),
                self.palette(), self.isEnabled(), self.shown_text(),
                QPalette.WindowText)
        finally:
            painter.end()

    def changeEvent(self, event) -> None:  # noqa: N802
        super().changeEvent(event)
        if event.type() in (QEvent.FontChange, QEvent.StyleChange):
            self.updateGeometry()
            self.update()
