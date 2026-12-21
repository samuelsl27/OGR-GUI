# Spec 015 — Las flechas de un campo numérico, la fila elegida, la pestaña activa y los rótulos apagados

> Estado: hecha (2026-12-21, v0.2.7). Aprobada el 2026-12-21. La propietaria aprobó la spec y que el plan, las tareas, la implementación y la
> versión sigan sin parar en cada puerta, salvo que algo choque con la spec o con una regla.

## Contexto y objetivo

OGR InfraBlock lo pide el 2026-12-21 (`Block/Promps/2026_12_21_infrablock_pide_ogr_gui_flechas_pestana_y_fila_elegida.md`,
R01-28 de su revisión 01, «tema oscuro y textos en español», prioridad media), con copia a OGR SupraBlock y a
OGR-CoreBlock. Es blanda: InfraBlock lo hace con una copia local (`gui/theme.py`, `gui/status_bar.py`) que quita cuando
llegue. Medido por InfraBlock en Windows 11 (estilo `windows11`, pantalla al 150 %) con la 0.2.5; en la 0.2.6 la hoja
es la misma en lo que toca. Criterio de WCAG 2.1: 3:1 para un elemento gráfico o un estado (1.4.11), 4,5:1 para un
texto (1.4.3).

1. **Las flechas de `QSpinBox` y `QDoubleSpinBox` no se dibujan**, en los dos temas. La hoja da borde y relleno a la
   caja y nada a sus botones; Qt dibuja la caja por la hoja y pide las flechas al estilo de debajo
   (`PE_IndicatorSpinUp` y `PE_IndicatorSpinDown`). `windows11` no las dibuja así y `Fusion` deja un punto (0 y 3
   píxeles a 3:1 dentro del botón; `windowsvista`, 30). Se ve solo el borde de los botones.
2. **La fila elegida de una lista casi no se ve**, en los dos temas. Con `windows11`, Qt pinta su fondo con el estilo
   (un gris casi igual al de la lista), no con `selection-background-color` de la hoja: 1,03 en oscuro y 1,09 en
   claro. Con `Fusion` sale el color de la hoja, 2,93 en oscuro.
3. **La pestaña activa solo cambia de fondo**: 1,24 frente a la de al lado en oscuro, 1,27 en claro.
4. **Los rótulos apagados de la barra de dibujo** (ORTHO, OSNAP… apagados): texto `toggle_off` sin borde, 4,04 sobre
   la barra oscura y 4,08 sobre la clara (bajo 4,5), y con el aspecto de un botón deshabilitado.

InfraBlock probó lo que se pide aquí: un `QProxyStyle` sobre el estilo de la plataforma que dibuja las flechas y la
fila elegida (con `windows11`, `windowsvista`, `Windows` y `Fusion`); la marca de la pestaña en la hoja; y los rótulos
con colores a 4,5:1 y un borde. Los colores son una propuesta: lo que importa es el contraste.

## Usuarios / actores

- OGR SupraBlock y OGR InfraBlock, que lo reciben por la etiqueta de OGR-CoreBlock que fijan; OGR-CoreBlock sube la
  fijación de su extra `[gui]`.
- OGR FEM2D, cuando fije una versión que lo traiga; OGR Slip2D y OGR Data, si lo adoptan.
- El ingeniero que cambia un número con las flechas, que elige una fila, que mira en qué pestaña está o si ORTHO está
  encendido.

## Historias de usuario

- H1: Como ingeniero quiero ver las flechas de un campo numérico para saber que puedo subirlo o bajarlo.
- H2: Como ingeniero quiero ver qué fila de una lista o de una tabla está elegida, en los dos temas.
- H3: Como ingeniero quiero ver qué pestaña está activa sin comparar dos grises.
- H4: Como ingeniero quiero leer ORTHO u OSNAP apagados y no confundirlos con un botón deshabilitado.

## Requisitos funcionales (EARS)

- **RF-1** (estado): MIENTRAS esté puesto el estilo de la suite (RF-6), EL SISTEMA dibujará las flechas de un campo
  numérico (arriba y abajo, y los «+» y «−» de un estilo que los pida) como un triángulo del color del texto del campo,
  con un contraste de al menos 3:1 con su botón, con los estilos `windows11`, `windowsvista`, `Windows` y `Fusion` y en
  los dos temas.
- **RF-2** (estado): MIENTRAS un campo no pueda ir en una dirección (en su máximo o en su mínimo) o esté deshabilitado,
  EL SISTEMA dibujará esa flecha con el color del texto deshabilitado.
- **RF-3** (estado): MIENTRAS esté puesto el estilo de la suite, EL SISTEMA pintará la fila elegida de una vista de
  elementos (lista, árbol o tabla) con el color de selección del tema y una barra de 3 px a su izquierda, una por fila
  (en la primera celda de una fila de tabla), con un contraste de al menos 3:1 con la lista en los dos temas, también
  con `windows11`, que pinta la fila él mismo; y el texto de la fila, con el color del texto elegido.
- **RF-4** (estado): MIENTRAS esté aplicado un tema, EL SISTEMA marcará la pestaña activa con una línea de 2 px en su
  borde de arriba, con un contraste de al menos 3:1 con la pestaña de al lado, sin cambiar el alto de la pestaña.
- **RF-5** (estado): MIENTRAS esté aplicado un tema, EL SISTEMA escribirá un rótulo apagado de la barra de dibujo con
  un contraste de al menos 4,5:1 con la barra y con un borde de 1 px de su color; y uno encendido, con un borde del
  color de su fondo, de modo que los dos tengan el mismo marco (lo único que cambia de tamaño es el texto, en
  negrita media cuando está encendido, como antes).
- **RF-6** (ubicuo): EL SISTEMA dará una forma de poner el estilo de la suite sobre el de la aplicación, una vez (otra
  llamada no lo pone dos veces), y otra de quitarlo y volver al de la plataforma, para los tests (regla 5).
- **RF-7** (ubicuo): EL SISTEMA dibujará con el estilo de debajo todo lo que no sea una flecha de un campo numérico ni
  una fila elegida.

## Requisitos no funcionales

- Linux, Windows y macOS. Los contrastes se miden en `offscreen` con `Fusion` y, en Windows, en un proceso aparte con
  la plataforma `windows` y los estilos que tenga; donde un estilo no existe, el test lo dice.
- Capas: sin el núcleo ni ningún programa.
- Ningún test deja el estilo, la hoja ni la paleta cambiados (regla 5).

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-10**: contraste de 3:1 para un control o un estado (RF-1 a RF-4) y de 4,5:1 para un texto (RF-5).
- **D-2**: una sola apariencia: el tema manda también en lo que dibuja el estilo (RF-1, RF-3).
- **D-4**: un rótulo apagado no parece deshabilitado (RF-5).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [ ] No importa el núcleo ni ningún programa.
- [ ] No añade textos.
- [ ] Sus colores salen de `theme_color()` o de la hoja del tema; probada en los dos temas.
- [ ] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5); las medidas de Windows, en un proceso aparte.

**Color, tema o icono**
- [ ] 3:1 de las flechas con su botón, de la marca de la fila con la lista y de la marca de la pestaña con la de al
      lado, en los dos temas (RF-1, RF-3, RF-4).
- [ ] 4,5:1 del texto de un rótulo apagado con la barra, en los dos temas (RF-5).

**Y siempre**
- [ ] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.7). Sin hacer nada, un programa ve la marca de la pestaña activa y los
rótulos apagados nuevos; las flechas y la fila elegida, cuando pone el estilo de la suite (RF-6) al arrancar.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]`.
- **OGR InfraBlock**: con esa etiqueta, borra `gui/theme.py` en lo que toca (`ProgramStyle`, `install_style`,
  `remove_style`, `platform_style`, `window_sheet`) y llama a la forma de RF-6; en `gui/status_bar.py`, borra `OFF`,
  `ON_BACKGROUND` y `_restyle`.
- **OGR SupraBlock**: pone el estilo de la suite al arrancar, con la forma de RF-6.
- **OGR FEM2D** (fija la `v0.2.0`), **OGR Slip2D, OGR Data**: nada hasta que fijen una versión que lo traiga.
- El color `toggle_off` de `theme_color` cambia en los dos temas (RF-5): un programa que lo use para otra cosa lo ve más
  oscuro en claro y más claro en oscuro.

## Casos límite

- Un campo deshabilitado: las dos flechas en gris (RF-2).
- Un campo en su máximo: la de arriba en gris y la de abajo no (RF-2).
- Una fila elegida en una tabla de varias columnas: una sola barra, en su primera celda (RF-3).
- Una lista sin foco: la fila elegida se sigue viendo (RF-3).
- Del tema oscuro al claro en vivo: las flechas, la barra de la fila y la pestaña siguen al tema (RF-1, RF-3, RF-4).
- Poner el estilo de la suite dos veces, o después de aplicar un tema: un solo estilo (RF-6).

## Fuera de alcance

- Subir a 4,5:1 `warning` y `accent` del tema claro (candidata de `roadmap.md`; esta spec hace `toggle_off`).
- Dibujar con la hoja los botones de un campo numérico (su borde y su fondo).
- Los estilos de macOS y de Linux distintos de `Fusion`.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- En este PC (Windows 11): las medidas de RF-1, RF-3 y RF-4 con `windows11`, `windowsvista`, `Windows` y `Fusion`.
- La suite entera de OGR-CoreBlock en verde contra este árbol.
- La lista de diseño marcada.
- El changelog de la versión dice qué se encontró y qué tiene que cambiar cada programa.

## Dudas abiertas

- Ninguna. Resuelta el 2026-12-21 por la propietaria: el estilo de la suite (RF-6) lo pone el programa con una llamada
  propia al arrancar, no `apply_theme`; así el estilo de la aplicación no cambia con el primer tema y los runners de
  los programas no necesitan otra entrada en su lista blanca de fugas.

## Validación

2026-12-21, en la rama `dev/014-015-entrada-xy-y-contraste` (Windows 11 al 150 %, PySide6 6.12.0 del `.venv`). La
suite entera, sin filtrar y sin fugas, da **769 casos y 769 en verde**, en serie y con `--jobs 4`. La suite de OGR-CoreBlock (`0d1aa3f`, su `v0.1.24`, en una copia exportada) contra este árbol, con su `.venv` y este árbol por delante en el `PYTHONPATH` (`ogr_ui` 0.2.7 de aquí): 1275 en verde y 8 en rojo, ninguno de `ogr_ui`: 1 por ser una copia exportada (sin git, `test_rule9::test_the_listing_uses_git_and_falls_back_to_the_tree`) y 7 de tiempos (`test_geometry_batches` 2, `test_strength_batches`, `test_ui_editors_timing` 2, `test_ui_stereonet_output`, `test_rule9` el de los 3 s), los mismos que fallaban con la 0.2.6 en la validación de la spec 013.

Medido en el proceso con la plataforma `windows` (`TestOnWindows`), con los cuatro estilos y en los dos temas: las
flechas, de 12,63 (oscuro) a 21 (claro) con su botón, y la del extremo del rango en `disabled` (3,19 en claro, 3,88
en oscuro); la marca de la fila elegida con la lista, 5,06 (claro) y 6,77 (oscuro) con los cuatro (sin el estilo de
la suite, en el mismo sitio, entre 1,00 y 2,93: con `windows11` la barra no está y el fondo es 1,09 y 1,19); la
pestaña activa, 3,98 (claro) y 4,70 (oscuro) con la de al
lado, con el mismo alto. Los rótulos apagados, 8,02 y 6,80 sobre la barra.

La CI de la PR #19, en verde en Linux, Windows y macOS (769 de 769 en cada una); en el Windows de la CI,
`TestOnWindows` midió los cuatro estilos. La primera corrida falló en las medidas, no en la pieza: el fondo de la
pestaña de al lado se leía en su centro, donde Ubuntu y el Windows de la CI pintan el texto suavizado en color, y en
macOS la letra más grande del sistema agranda el campo y el punto de `Fusion` sin el estilo de la suite (9 píxeles a
3:1, tantos como la flecha): el fondo se lee ahora en el relleno de la pestaña, el color de la flecha se compara con
el del texto del campo, y el control de las flechas se queda en Linux y Windows.

Encontrado al medir: `windowsvista` pasa las dos flechas como habilitadas en el extremo del rango, y la hoja oscura
pone el color del campo en todos los grupos de la paleta (la flecha del extremo salía igual que la otra). El estilo
pregunta al campo mismo y usa `theme_color("disabled")` (RF-2). En este PC, al contrario que en la medida de
InfraBlock, `windows11` sí dibuja flechas bajo la hoja; `Fusion` no.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_suite_style_v027`: `TestTheArrows.test_both_drawn_at_3_to_1_in_both_themes` (con su control, `Fusion`); `TestOnWindows` | verde |
| RF-2 | `TestTheArrows.test_grey_where_the_field_cannot_go`; `TestOnWindows` | verde |
| RF-3 | `TestTheChosenRow` (3, con su control); `TestOnWindows` (con su control, `windows11`) | verde |
| RF-4 | `TestTheActiveTab` (2); `TestOnWindows` | verde |
| RF-5 | `TestAnIndicatorThatIsOff` (2); `test_themes_icons_v010.TestTheRoles` | verde |
| RF-6 | `TestPuttingItOn.test_once_and_off_again`, `test_under_a_sheet_it_finds_the_style_beneath` | verde |
| RF-7 | `TestPuttingItOn.test_everything_else_is_drawn_as_beneath` | verde |

**Lista de diseño:**

**Toda pieza**
- [x] No importa el núcleo ni ningún programa (`test_layering_v010`).
- [x] No añade textos.
- [x] Sus colores salen de `theme_color()` (`toggle_off`, `selection_mark`, `disabled`) o de la hoja del tema (la
      marca de la pestaña); probada en los dos temas.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado: los tests quitan el estilo (`remove_style`) y devuelven
      la hoja, la paleta y el esquema; las medidas de Windows, en un proceso aparte.

**Color, tema o icono**
- [x] 3:1 de las flechas con su botón, de la marca de la fila con la lista y de la marca de la pestaña con la de al
      lado, en los dos temas (RF-1, RF-3, RF-4).
- [x] 4,5:1 del texto de un rótulo apagado con la barra, en los dos temas (RF-5).

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».
