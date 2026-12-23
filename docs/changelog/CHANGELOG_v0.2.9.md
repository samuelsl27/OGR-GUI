# OGR GUI 0.2.9 — 2026-12-23

Un cambio compatible que pide OGR InfraBlock (su R01-11, RF-8):
[spec 017](../../spec/features/017-borde-de-los-botones-de-texto/spec.md), **un botón de texto se ve como un botón**. El
pedido es el punto 1 de
`Block/Promps/2026_12_22_infrablock_pide_ogr_gui_y_coreblock_botones_de_texto_y_fila_de_estadistica.md`.

## 1. Qué cambia

| Pieza | 0.2.8 | 0.2.9 |
|---|---|---|
| Un `QToolButton` con texto fuera de una barra de herramientas, en las dos hojas | borde transparente: se lee como un rótulo | un borde de 1 px a 3:1 o más de su fondo, también deshabilitado |
| El mismo, bajo el ratón, pulsado o marcado | el relleno del tema y un borde a 1,9 o 2,4:1 en el claro | el mismo relleno, con el borde en `selection_mark` |
| `theme_color("button_border")` | — | nuevo: `#7f7f7f` (claro), `#8a8a8a` (oscuro) |

No cambian los botones de una barra de herramientas, los `autoRaise`, los que no tienen texto ni los que Qt pone en un
campo, en unas pestañas y en el calendario. Ningún botón cambia de tamaño. El programa no tiene que llamar a nada.

## 2. Qué se encontró

- **El borde se mide a 3,61:1 en el tema claro y a 4,10 en el oscuro** (antes, 1,0 en los dos), igual con `windows11`,
  `windowsvista`, `Windows` y `Fusion`. Con el ratón encima, 4,56 y 6,77.
- **La copia de InfraBlock dejaba fuera los botones que no dicen su estilo.** Qt les da «solo icono» y, si no tienen
  icono, enseñan su texto: «Defaults…» y los botones de detalles y de leyenda de OGR SupraBlock, y uno de la vista 3D de
  OGR-CoreBlock. Aquí llevan borde.
- **Un selector `[text=""]` de Qt no casa con un botón al que nadie ha dado texto**, y `[text]` casa con el que lo tiene
  vacío: hacen falta los dos.
- **Qt lee el texto al pulir el botón.** Uno que se enseña vacío y recibe su texto después necesita
  `boton.style().polish(boton)` para tener borde.
- **`QPushButton` y los campos tienen su borde a 1,9:1 en los dos temas**, también por debajo de 3:1. No se toca aquí:
  está en «Lo que falta» de las referencias de diseño.
- El changelog de la 0.2.8 decía que su suite pasó en serie en este PC, y fue en cuatro procesos (en serie, en la CI).
  Corregido allí.

## 3. Tests

- `tests/test_text_buttons_v029.py` (7 casos): el borde medido en la imagen en ocho estados y los dos temas; el color; el
  cambio de tema; el tamaño; lo que no cambia, píxel a píxel con la hoja de la 0.2.8; y en Windows, los cuatro estilos.
- Contra la 0.2.8 fallan 6 de los 7. El que pasa, `test_the_other_buttons_pixel_for_pixel`, vigila que lo demás no cambie.
- La suite entera de este repositorio, sin filtrar y en serie: 827 de 827.
- Las suites de los programas, en copias exportadas, contra este árbol. Ningún fallo es de este cambio:
  - **OGR-CoreBlock** (`16b8097`, su `v0.1.27`): 1303 en verde y 8 en rojo: 7 de tiempos y uno porque la copia no tiene git;
  - **OGR SupraBlock** (`f34c3e0`): 1665 en verde y 4 en rojo, de tiempos;
  - **OGR InfraBlock** (`013f59a`, con su copia local puesta): 1512 en verde y 6 en rojo, de tiempos.

  Corrieron a la vez y con el equipo ocupado. Los de tiempos que arrancan el programa o dibujan (7) se han repetido solos,
  dos veces con cada versión: fallan dos con la 0.2.9 y los mismos dos, y el arranque de InfraBlock, con la 0.2.8.
- **OGR InfraBlock sin su copia**, en otra copia exportada: los botones de «Input Data» y el de una distribución llevan
  borde en los dos temas, y los de su barra y su flecha, no.

## 4. Qué tiene que hacer un programa

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.9`. Nada más.
- **OGR InfraBlock**, cuando le llegue con la etiqueta de OGR-CoreBlock: quitar `gui/text_buttons.py`, sus dos llamadas en
  `gui/app.py` y lo suyo de `tests/_gui.py`. En `tests/test_text_buttons.py`, `framed` deja de existir: el borde se mide
  con `_border_contrast`, y el test del botón de una distribución tiene que aplicar antes un tema (`app.change_theme`),
  porque sin él no hay hoja.
- **OGR SupraBlock**: la recibe igual, sin nada que cambiar.
- **OGR FEM2D, OGR Slip2D y OGR Data**: nada.
