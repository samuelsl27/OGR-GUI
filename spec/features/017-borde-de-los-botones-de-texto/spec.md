# Spec 017 — Un botón de texto se ve como un botón

> Estado: borrador (2026-12-23)

## Contexto y objetivo

Las dos hojas de `ogr_ui.themes` dan a todo `QToolButton` un borde transparente. Es lo que quiere una
barra de herramientas; fuera de ella, un botón con texto se lee como un rótulo. Lo pide OGR InfraBlock
(R01-11 de su revisión 01, RF-8; `Block/Promps/2026_12_22_infrablock_pide_ogr_gui_y_coreblock_botones_de_texto_y_fila_de_estadistica.md`,
punto 1): «Copy», «Paste» o «Assign property to selected rows:» de la tabla de orientaciones, «Previous»
y «Next», el botón de una distribución. Tiene una copia local (`gui/text_buttons.py`, su decisión 67).

Medido el 2026-12-23 en la 0.2.8, sin pantalla y con el estilo `windows11`:

- el borde de un botón de texto da 1,0:1 con el fondo en los dos temas: no se ve;
- **la copia de InfraBlock deja fuera los botones con texto y sin icono que no dicen su estilo**: Qt les
  pone «solo icono» por defecto, pero enseñan el texto. Así están «Defaults…» y los botones que abren los
  detalles y la leyenda en OGR SupraBlock, y el de volver a juntar los bloques en la vista 3D de
  OGR-CoreBlock.

## Usuarios / actores

- El ingeniero que usa OGR SupraBlock u OGR InfraBlock y tiene que saber qué se puede pulsar.
- Los programas de la suite, que no tienen que llamar a nada: va en el tema.

## Historias de usuario

- H1: Como ingeniero quiero distinguir un botón de un rótulo sin pasar el ratón por encima.

## Requisitos funcionales (EARS)

- **RF-1**: EL SISTEMA dará a todo `QToolButton` con texto que no esté en una barra de herramientas ni
  sea `autoRaise` un borde de 1 px a 3:1 o más de su fondo (WCAG 2.1, 1.4.11), en los dos temas, también
  si no dice su estilo de botón o está deshabilitado.
- **RF-2**: EL SISTEMA dejará como estaban los botones de una barra de herramientas, los `autoRaise`, los
  que no tienen texto y los que Qt pone dentro de un campo, de unas pestañas y del calendario.
- **RF-3**: MIENTRAS el ratón esté sobre un botón con borde, o esté pulsado o marcado, EL SISTEMA
  mantendrá el borde a 3:1 o más, con el relleno de ese estado que ya tenía el tema.
- **RF-4**: CUANDO cambie el tema, EL SISTEMA dará al borde el color del nuevo, sin que el programa llame
  a nada.
- **RF-5**: EL SISTEMA no cambiará el tamaño de ningún botón.
- **RF-6**: EL SISTEMA dará el color del borde como un papel de `ROLE_COLORS`, `button_border`.

## Requisitos no funcionales

Los dos temas; Linux, Windows y macOS; sin filtro de eventos de la aplicación, que se ejecutaría en cada
evento del programa.

## Diseño

- D-10 (contraste de un control, 3:1) y D-9 (el borde no pesa más que el texto). Un papel nuevo con nombre de
  uso, en los dos temas.
- El color es `#7f7f7f` en el claro (3,6:1 medido) y `#8a8a8a` en el oscuro (4,1:1), no el `muted` de la
  copia (6,7 y 6,0): basta para verse y no pesa más que el texto del botón.

## Qué cambia para los programas

Compatible, tercer número: **0.2.9**. Se nota al mirar: los botones de texto ganan borde.

- **OGR InfraBlock**: quita `gui/text_buttons.py`, sus dos llamadas en `gui/app.py`, lo suyo de
  `tests/_gui.py` y el `framed` de `tests/test_text_buttons.py` (el resto del test sirve).
- **OGR-CoreBlock** sube su `[gui]`; **OGR SupraBlock** la recibe con su etiqueta. Sin cambios de código.
- **OGR FEM2D**: no tiene ningún `QToolButton` propio.

## Casos límite

- Un botón que se enseña vacío y recibe su texto después no gana el borde hasta que cambia el tema o se
  vuelve a pulir: Qt lee la propiedad al pulirlo. Quien lo haga llama a `style().polish(botón)`.
- Un botón fuera de una barra con icono y sin texto a la vista, pero con el texto de su acción, gana el
  borde: la hoja no puede saber si hay icono. Ningún programa de la suite tiene hoy uno.
- Una hoja propia del botón (la copia de InfraBlock) sigue mandando mientras esté.

## Fuera de alcance

- **El borde de `QPushButton` y el de los campos, a 1,9:1 en los dos temas** (`#b0b0b0` y `#555`), también
  por debajo de 3:1. Encontrado al medir; se anota en «Lo que falta» y se decide aparte.
- El punto 2 del pedido, ya hecho por OGR-CoreBlock.

## Criterios de finalización

- Todos los RF con su test, que falla en la 0.2.8 donde el RF cambia algo, y la suite entera en verde en
  las tres plataformas.
- Las suites de OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock contra este árbol, en copias exportadas.
- Capturas de los dos temas miradas. La lista de diseño marcada.
- El changelog, `consumidores.md`, la respuesta y el cierre del pedido en `Block/Promps`, y el aviso a
  OGR-CoreBlock.

## Dudas abiertas

Ninguna.
