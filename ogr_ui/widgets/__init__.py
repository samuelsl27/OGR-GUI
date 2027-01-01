# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Widgets the programs share: the status bar and its label that does not
widen the window, the colour legend, the number boxes and the number cells of a table."""
from .legend import ColourScaleLegend, StatusIndicators, ToggleLabel
from .number_box import (NumberBox, NumberCellDelegate, PreciseNumberBox,
                         cell_number, keep_value, kept_value, number_cell,
                         number_columns)
from .status_bar import ElidingStatusBar, OgrStatusBar
from .status_label import StatusLabel

__all__ = ["ColourScaleLegend", "StatusIndicators", "ToggleLabel",
           "ElidingStatusBar", "OgrStatusBar", "StatusLabel", "NumberBox",
           "PreciseNumberBox", "NumberCellDelegate", "number_columns",
           "keep_value", "kept_value", "number_cell", "cell_number"]
