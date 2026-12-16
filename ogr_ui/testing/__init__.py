# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The checks of rules 2 and 3 of the suite, for each program's tests to
call on its own package and its own window: :mod:`ogr_ui.testing.texts`
(every visible text through ``tr()``, every key translated) and
:mod:`ogr_ui.testing.menus` (every action in a menu, every disabled entry
saying why). And, since 0.2.1, :mod:`ogr_ui.testing.commands`: the command
search driven with the keyboard, without a screen; since 0.2.3,
:mod:`ogr_ui.testing.columns`: what a table or a list does not show whole,
and the interface font of Windows off screen."""
