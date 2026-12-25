# Third-party notices

OGR GUI is released under the AGPL-3.0-or-later (see [`LICENSE`](LICENSE)). It depends on the
following works, which are distributed under their own licences and are not part of this
repository. All of them are compatible with the AGPL-3.0-or-later.

## Icons

The icons the interface shows (`ogr_ui/resources/icons.py`) are drawn from **Font Awesome 6 Free**
by Fonticons, Inc. (https://fontawesome.com), through **qtawesome**:

- Font Awesome Free icons: **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/). This
  notice is the attribution that licence asks for.
- Font Awesome Free fonts: **SIL OFL 1.1** (https://openfontlicense.org).
- qtawesome (https://github.com/spyder-ide/qtawesome): **MIT**.

The icons are used as published, recoloured at run time; none is modified in its drawing.

## Colour tables

Five of the contour palettes (`ogr_ui/palette_tables.py`) are the tables their authors publish, taken
on 2026-12-25 and changed only in form (eight bits a channel). The text of each licence is in
[`LICENSE-PALETTES.txt`](LICENSE-PALETTES.txt), which is installed with the package.

| Palette | Authors | Licence | Taken from |
|---|---|---|---|
| Turbo | Anton Mikhailov, © 2019 Google LLC | Apache-2.0 | https://gist.github.com/mikhailov-work/ee72ba4191942acecc03fe6da94fc73f |
| Magma, Plasma | Nathaniel J. Smith and Stéfan van der Walt | CC0 1.0 | https://github.com/BIDS/colormap |
| Cividis | J. R. Nuñez, C. R. Anderton and R. S. Renslow, © 2017 Battelle Memorial Institute | BSD-style, with a clause on the use of Battelle's name | https://github.com/pnnl/cmaputil |
| Batlow | Fabio Crameri, © 2023 | MIT | Scientific colour maps 8.0.1, https://doi.org/10.5281/zenodo.8409685 |

## Libraries

| Library | Licence | Used for |
|---|---|---|
| PySide6 (Qt for Python) | LGPL-3.0 | the whole interface |
| qtawesome | MIT | the icons (above) |
| Matplotlib | Matplotlib License (PSF-based) | the non-modal XY chart |

The tests also use **OGR Core** (`ogr-core`, AGPL-3.0-or-later, the same author) for the suite's
test runner. It is not a dependency of the package.
