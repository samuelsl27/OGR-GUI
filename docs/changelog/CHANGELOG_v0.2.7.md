# OGR GUI 0.2.7 — 2026-12-21

Dos cambios compatibles que pide OGR InfraBlock:

- [spec 014](../../spec/features/014-espacio-seleccion-y-recorte/spec.md): **en la entrada X,Y el espacio
  separa x e y; lo rechazado se queda seleccionado; el mensaje de la barra se recorta otra vez cuando cambia su
  sitio**. Lo pide InfraBlock (su R01-09), en `Block/Promps/2026_12_21_infrablock_pide_ogr_gui_espacio_seleccion_y_recorte.md`;
  lo del espacio es una decisión de la propietaria del 2026-12-21, que enmienda la spec 006 y D-7;
- [spec 015](../../spec/features/015-flechas-fila-pestana-y-rotulos/spec.md): **las flechas de un campo
  numérico, la fila elegida, la pestaña activa y los rótulos apagados, visibles en los dos temas**. Lo pide
  InfraBlock (su R01-28), en `Block/Promps/2026_12_21_infrablock_pide_ogr_gui_flechas_pestana_y_fila_elegida.md`.

## 1. Qué cambia

| Pieza | 0.2.6 | 0.2.7 |
|---|---|---|
| `ogr_ui.point_entry.read_point` | dos números separados por una coma | también, sin coma, por blancos (uno o más espacios, o un tabulador): `264.5 303`, `@13 0`. Se siguen rechazando la coma decimal (`264,5 303`: la coma separa `264` de `5 303`), el punto y coma y uno o tres números |
| `ogr_ui.point_entry.WRITE_A_POINT` | «Write a point as x, y with a decimal point (1.5, 2.5), @dx, dy or @distance<angle.» | «Write a point as x, y or x y with a decimal point (1.5, 2.5 or 1.5 2.5), @dx, dy or @distance<angle.», con su español |
| La ayuda de la entrada X,Y | «… x, y with a decimal point, …» | «… x, y or x y with a decimal point, …», con su español; el texto guía no cambia |
| La entrada X,Y, al rechazar | deja el texto sin seleccionar | lo deja seleccionado entero y con el foco: la tecla siguiente lo sustituye |
| `ElidingStatusBar.message_room()` | los hijos **sin nombre** (`findChildren(QWidget, "", …)`) | todos los widgets de la barra, con nombre o sin él |
| `ElidingStatusBar.fit_message()` | — | nueva: recorta otra vez el mensaje al sitio de ahora, con el tiempo que le queda, solo si el recorte cambia; la llama la barra cuando uno de sus widgets (también uno añadido después) se mueve, cambia de tamaño, se enseña o se oculta, y al cambiar ella de tamaño |
| `ogr_ui.themes.install_style(app=None)`, `remove_style(app=None)` | — | nuevas: ponen y quitan `ogr_ui.themes.suite_style.SuiteStyle`, un `QProxyStyle` sobre el estilo de la aplicación que dibuja las flechas de un campo numérico (un triángulo del color del texto; en el color `disabled` del tema donde el campo no puede ir o está deshabilitado) y la fila elegida de una vista (el color de selección y una barra de 3 px de `selection_mark`, una por fila). Una vez: otra llamada no hace nada. Lo llama el programa al arrancar, no `apply_theme` (decisión de la propietaria del 2026-12-21) |
| `QTabBar::tab:selected`, en las dos hojas | solo cambia de fondo | una línea de 2 px arriba (`#2f6fbf` en claro, `#8aa8d8` en oscuro) y `padding-top: 4px`: el alto no cambia |
| `theme_color("toggle_off")` | `#707070` (claro), `#9a9a9a` (oscuro) | `#444444`, `#c8c8c8` |
| `theme_color("selection_mark")` | — | nuevo: `#2f6fbf` (claro), `#9ab6d6` (oscuro) |
| Un rótulo de la barra de dibujo (`_ToggleLabel`) | `padding: 2px 8px`, sin borde | `padding: 1px 7px` y un borde de 1 px: del color del texto si está apagado, del fondo si está encendido; los dos miden lo mismo |

La paleta, el resto de las hojas, `apply_theme` y el texto guía de la entrada no cambian.

## 2. Qué se encontró

**El espacio.** No hacía falta el rodeo de la copia de InfraBlock (escribir la coma y volver a leer): basta con
que `_pair` parta por blancos cuando no hay coma. `read_number` acepta blancos solo alrededor del número, así que
`264,5 303` se sigue rechazando sin más reglas.

**La barra.** Comprobado aquí (PySide6 6.12.0): con un rótulo sin nombre y otro con él,
`findChildren(QWidget, "", Qt.FindDirectChildrenOnly)` da 1 y `findChildren(QWidget, options=…)` da 2. Qt manda
`ChildAdded` también mientras se construye la barra, antes de que existan sus atributos: lo que responde a un
evento los lee con valor por defecto. `resizeEvent` usa ahora `fit_message`, que no vuelve a poner un mensaje
cuyo recorte no cambia (antes lo ponía con cada cambio de tamaño).

**El estilo.** Medido aquí en un proceso con la plataforma `windows` (Windows 11 al 150 %, PySide6 6.12.0):

- en este PC, `windows11`, `windowsvista` y `Windows` sí dibujan flechas bajo la hoja; `Fusion` deja un punto
  (2 y 4 píxeles a 3:1 dentro del botón). InfraBlock no las vio con `windows11`; con el estilo de la suite salen
  en los cuatro, de 12,63 (oscuro) a 21 (claro) con su botón;
- `windowsvista` pasa las dos flechas como habilitadas también en el extremo del rango (`stepEnabled` dice las
  dos direcciones): el estilo pregunta al `QSpinBox` o `QDoubleSpinBox` mismo (su valor, su mínimo, su máximo, si
  da la vuelta y si es de solo lectura);
- en el tema oscuro, la hoja da `color: #e0e0e0` al campo y Qt lo pone en todos los grupos de la paleta, también
  en el deshabilitado: la flecha del extremo salía igual que la otra. Por eso el gris es `theme_color("disabled")`
  y no el de la paleta;
- la fila elegida, contraste con la lista a 1,5 px de su borde izquierdo (sin el estilo de la suite → con él):
  `windows11` 1,00 → 5,06 (claro) y 1,00 → 6,77 (oscuro); `windowsvista` 1,41 → 5,06 y 1,08 → 6,77; `Windows` y
  `Fusion` 1,49 → 5,06 y 2,93 → 6,77. Con `windows11` el fondo de la fila elegida sin el estilo es 1,09 (claro) y
  1,19 (oscuro) contra la lista;
- la pestaña activa: 3,98 (claro) y 4,70 (oscuro) contra la de al lado, con el mismo alto (27 px lógicos con los
  cuatro estilos);
- los rótulos apagados, 8,02 sobre la barra clara y 6,80 sobre la oscura (eran 4,08 y 4,04).

Que el estilo lo pusiera `apply_theme` habría cambiado el estilo de la aplicación con el primer tema: el control de
fugas de cada runner compara el nombre del estilo antes y después de cada archivo, y cada programa habría tenido que
añadir una entrada a su lista blanca. Lo pone el programa.

## 3. Tests

- `tests/test_space_separates_v027.py` (17 casos): lo que se lee con espacio, lo que se sigue rechazando, el motivo
  y la ayuda en los dos idiomas, y la entrada de una barra (lo rechazado seleccionado entero, la tecla siguiente lo
  sustituye, una flecha quita la selección, el foco).
- `tests/test_eliding_bar_v027.py` (9 casos): un rótulo con nombre acaba el sitio; un rótulo que crece, que se
  oculta y se enseña o que se añade después recorta otra vez el mensaje con el tiempo que le quedaba; sin cambio, sin
  mensaje, con el tiempo agotado o con la barra sin enseñar, nada.
- `tests/test_suite_style_v027.py` (13 casos): ponerlo una vez y quitarlo, también bajo una hoja; lo demás, pixel a
  pixel como el estilo de debajo; las flechas a 3:1 y grises en el extremo y deshabilitadas, con su control; la barra
  de la fila a 3:1, del color del tema y una por fila de tabla, con su control; la marca de la pestaña en las hojas y
  dibujada, con el mismo alto; los rótulos apagados a 4,5:1, con borde y del tamaño del encendido; y en Windows, en
  un proceso con la plataforma `windows`, los cuatro estilos en los dos temas.
- Cambiados a propósito, con su comentario: `test_point_entry_v013`, `test_coordinate_comma_v020` y
  `test_status_bar_v010` (`12.5 3.2` se lee; el motivo y la ayuda nuevos) y `test_themes_icons_v010`
  (`toggle_off` deja de ser el literal de Slip2D v0.1.316).
- La CI de la PR #19, en verde en Linux, Windows y macOS (769 de 769); en el Windows de la CI, `TestOnWindows` midió
  los cuatro estilos. Su primera corrida falló en dos medidas, no en la pieza: el fondo de la pestaña de al lado se
  leía en su centro, donde Ubuntu y el Windows de la CI pintan el texto suavizado en color; y en macOS la letra más
  grande agranda el campo y el punto de `Fusion` sin el estilo de la suite (9 píxeles a 3:1). El fondo se lee ahora
  en el relleno de la pestaña, el color de la flecha se compara con el del texto del campo y el control de las
  flechas se queda en Linux y Windows.
- La suite entera de este repositorio, 769 de 769, en serie y con `--jobs 4`. La de OGR-CoreBlock (`0d1aa3f`, su
  `v0.1.24`, en una copia exportada) contra este árbol: 1275 en verde y 8 en rojo, ninguno de `ogr_ui`: 1 por ser una
  copia exportada (sin git) y 7 de tiempos, los mismos que con la 0.2.6.

## 4. Qué tiene que hacer un programa

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.7`. Nada más.
- **OGR InfraBlock**: con la etiqueta de OGR-CoreBlock que lo traiga, borrar `gui/point_entry.py`; en
  `gui/status_bar.py`, lo que toma la entrada (`_take_entry`, `submit_point`), lo que recorta el mensaje
  (`message_room`, `fit_message`, `childEvent`, `eventFilter`, `ROOM_EVENTS`) y lo de los rótulos (`OFF`,
  `ON_BACKGROUND`, `_restyle` y lo que lo llama); en `gui/theme.py`, `ProgramStyle`, `install_style`, `remove_style`,
  `installed`, `platform_style` y `window_sheet` (la marca de la pestaña ya está en la hoja), y llamar a
  `ogr_ui.themes.install_style(app)` al arrancar y `remove_style` en sus tests. Sus tests que esperen la clave de su
  motivo propio pasan a la de `ogr_ui.point_entry.WRITE_A_POINT`, que es la misma.
- **OGR SupraBlock**: con esa etiqueta, llamar a `ogr_ui.themes.install_style(app)` al arrancar (y
  `remove_style(app)` en los tests que lo pongan). Lo demás le llega sin hacer nada.
- **OGR FEM2D** (fija la `v0.2.0`), **OGR Slip2D, OGR Data**: nada hasta que fijen una versión que lo traiga;
  entonces, los tests que esperen que `1.5 2.5` se rechace o el texto del motivo de la 0.2.0, y, si lo quieren,
  `install_style`.
