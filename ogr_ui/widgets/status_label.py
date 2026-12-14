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
* shows a text with line breaks on one line, with « · » for each run of
  breaks.

``text()`` is always the text the program gave. The label is one line:
``setWordWrap`` does not change its size.

Author: Samuel Sáez López (UPCT)
"""
from __future__ import annotations

import re

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QLabel

#: The narrowest the label gets, in average characters of its font (RF-2).
MIN_CHARS = 6
#: The widest the label asks to be, in average characters of its font (RF-3).
MAX_CHARS = 60
#: What a run of line breaks is shown as (RF-11).
BREAK = " · "

_BREAKS = re.compile(r"[\r\n  ]+")


def one_line(text: str) -> str:
    """``text`` on one line: each run of line breaks becomes « · », and the
    pieces left empty (or only spaces) by breaks at either end or in a row
    are dropped; each piece loses the spaces around it. A text with no
    break is returned as it is."""
    if not _BREAKS.search(text):
        return text
    pieces = (p.strip() for p in _BREAKS.split(text))
    return BREAK.join(p for p in pieces if p)


class StatusLabel(QLabel):
    """A one-line label whose size does not depend on its text (spec 008)."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        # With marks in a huge text, the mouse over a label with text
        # interaction makes Qt lay out the whole document (plan 008)
        self.setTextInteractionFlags(Qt.NoTextInteraction)
        self._source = None     # (text, format) the line below is from
        self._line = ""

    # ------------------------------------------------------------------
    def _one_line(self) -> str:
        """The text on one line, made again only when ``text()`` or
        ``textFormat()`` changed: ``QLabel.setText``, ``clear`` and
        ``setNum`` are C++ calls a Python override would not hear of, and
        each already asks for a new size and a repaint."""
        source = (self.text(), self.textFormat())
        if source != self._source:
            self._source = source
            self._line = one_line(source[0])
        return self._line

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
