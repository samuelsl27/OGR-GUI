# Spec 013 — El esquema de color del tema

> Estado: hecha (2026-12-20, v0.2.6). Aprobada el 2026-12-20. La propietaria aprobó la spec y que el plan, las tareas, la implementación y la
> versión sigan sin parar en cada puerta, salvo que algo choque con la spec o con una regla.

## Contexto y objetivo

OGR SupraBlock lo pide el 2026-12-18 (`Block/Promps/2026_12_18_suprablock_pide_ogr_gui_esquema_de_color_del_tema.md`,
R01-23 de su revisión 01, «tema oscuro y español»), con copia a OGR InfraBlock, que tiene el mismo defecto. Es blanda:
SupraBlock lo arregla con una copia local (`ogr_suprablock/gui/theme.py`) que quita cuando llegue.

Con Windows en claro y el tema oscuro del programa, las casillas sin marcar casi no se ven: el cuadro tiene un
contraste de **1,33** con su fondo, y WCAG 2.1 (1.4.11) pide 3 para un control. Los botones de opción, igual. El estilo
de Windows 11 de Qt (`windows11`, el que sale por defecto en Windows 11) dibuja el cuadro según el **esquema de color**
que Qt cree que tiene el sistema, no según la paleta, y `apply_theme` pone la paleta y la hoja del tema pero no dice el
esquema. SupraBlock probó uno a uno todos los papeles de la paleta: ninguno mueve el cuadro. Con Windows en oscuro y el
tema claro pasa lo contrario.

Medido por SupraBlock diciendo el esquema del tema antes de `apply_theme`: el cuadro pasa a **6,09** en oscuro y se
queda en **5,84** en claro; la paleta del tema no cambia. Comprobado aquí el 2026-12-20 (PySide6 6.12.0): en la
plataforma de Windows, fijar el esquema cambia la paleta de la plataforma en el acto (`#f3f3f3` ↔ `#1e1e1e`), y en la
offscreen no hace nada (el esquema sigue `Unknown`).

El esquema se dice **antes** de poner la paleta: `apply_theme` guarda la primera vez la paleta de la plataforma como
la del tema claro, y con el esquema ya dicho esa paleta es la clara aunque Windows esté en oscuro.

## Usuarios / actores

- OGR SupraBlock y OGR InfraBlock, que lo reciben por la etiqueta de OGR-CoreBlock que fijan.
- OGR-CoreBlock, que sube la fijación de su extra `[gui]`.
- OGR FEM2D, cuando fije una versión que lo traiga; OGR Slip2D y OGR Data, si lo adoptan.
- El ingeniero que usa el tema oscuro en un Windows claro, o el claro en un Windows oscuro.

## Historias de usuario

- H1: Como ingeniero con el tema oscuro en un Windows claro quiero ver si una casilla está marcada o no.
- H2: Como ingeniero con Windows en oscuro quiero que el tema claro del programa sea claro entero, también sus
  casillas.
- H3: Como programa quiero que los tests puedan devolver el esquema al del sistema para no dejar estado.

## Requisitos funcionales (EARS)

- **RF-1** (evento): CUANDO se aplique un tema, EL SISTEMA dirá a Qt el esquema de color de ese tema, oscuro para el
  tema oscuro y claro para cualquier otro (también para un nombre que no es de ningún tema), antes de poner su paleta y
  su hoja.
- **RF-2** (evento): CUANDO se aplique el primer tema con el sistema en oscuro, EL SISTEMA guardará como paleta del
  tema claro la de la plataforma en esquema claro.
- **RF-3** (estado): MIENTRAS esté el tema oscuro o el claro, con el estilo `windows11` y el sistema en claro o en
  oscuro, EL SISTEMA dibujará el cuadro de una casilla y de un botón de opción sin marcar con un contraste de al menos
  3:1 con su fondo.
- **RF-4** (ubicuo): EL SISTEMA no cambiará la paleta ni la hoja de ningún tema.
- **RF-5** (no deseado): SI la plataforma no tiene esquema de color (offscreen, un Linux sin tema), ENTONCES EL SISTEMA
  aplicará el tema igual, sin fallar.
- **RF-6** (no deseado): SI la versión de Qt no permite fijar el esquema (antes de la 6.8; el paquete admite PySide6
  desde la 6.6), ENTONCES EL SISTEMA aplicará el tema como en la 0.2.5, sin fallar.
- **RF-7** (ubicuo): EL SISTEMA dará una forma de devolver el esquema al del sistema, para los tests (regla 5) y para
  un programa que lo necesite.

## Requisitos no funcionales

- Linux, Windows y macOS. El contraste de RF-3 se mide donde está el defecto: en un proceso aparte con la plataforma
  de Windows; en otra plataforma, o en un Windows sin el estilo `windows11`, no hay nada que medir y se dice.
- Capas: sin el núcleo ni ningún programa.
- Ningún test deja el esquema cambiado (regla 5).

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-10**: contraste de 3:1 para los controles frente a lo que tienen al lado (RF-3).
- **D-2**: una sola apariencia: el tema del programa manda también en lo que dibuja el estilo, no solo en la paleta
  (RF-1, RF-2).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [ ] No importa el núcleo ni ningún programa.
- [ ] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; no añade textos.
- [ ] Sus colores salen de `theme_color()`; no añade colores (RF-4), probada en los dos temas.
- [ ] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5); la medida de RF-3, en un proceso aparte.

**Color, tema o icono**
- [ ] Contraste 3:1 de un control (la casilla y el botón de opción) en los dos temas (RF-3).

**Y siempre**
- [ ] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.6). Un programa que no hace nada ve sus casillas con el contraste del tema;
en una plataforma sin esquema, nada cambia.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la `v0.2.6`.
- **OGR SupraBlock**: con esa etiqueta, borra `gui/theme.py` y llama a `ogr_ui.themes.apply_theme`; sus tests devuelven
  el esquema con la forma de RF-7 en lugar de su `forget_scheme`. En
  `tests/test_theme_r01_23.py::test_on_windows_a_check_box_reads_in_both_themes_and_the_spanish_panel_fits`, la línea
  que espera el defecto con OGR-GUI solo (`ogr_gui_dark < 3.0`) se quita o pasa a esperar 3.
- **OGR InfraBlock**: nada propio; el arreglo le llega con la etiqueta.
- **OGR FEM2D** (fija la `v0.2.0`), **OGR Slip2D, OGR Data**: nada.

## Casos límite

- El primer tema aplicado es el oscuro: la paleta guardada para el claro es la clara de la plataforma (RF-2).
- Del oscuro al claro y otra vez al oscuro en vivo: el esquema sigue al tema cada vez (RF-1).
- Un nombre de tema que no existe: se aplica el claro, con el esquema claro (RF-1).
- Un programa que devuelve el esquema al sistema y vuelve a aplicar un tema: el tema vuelve a decirlo (RF-1, RF-7).

## Fuera de alcance

- Que el programa siga al sistema («tema automático»): es una preferencia nueva de cada programa.
- Los demás estilos (Fusion, macOS): se dibujan por la paleta, que ya pone el tema.
- Subir a 4,5:1 los colores de texto del tema claro (candidata de `roadmap.md`).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- En este PC (Windows 11, estilo `windows11`): el cuadro de una casilla sin marcar, al menos 3:1 en los dos temas, con
  el sistema en claro y simulando el sistema en oscuro.
- La suite entera de OGR-CoreBlock en verde contra este árbol.
- La lista de diseño marcada.
- El changelog de la versión dice qué se encontró y qué tiene que cambiar cada programa.

## Dudas abiertas

- Ninguna.

## Validación

2026-12-20, en la rama `dev/012-013-dialogos-firmes-y-esquema-de-color` (Windows 11, estilo `windows11`, PySide6
6.12.0 del `.venv`). La suite entera, sin filtrar y sin fugas, da **730 casos y 730 en verde**, en serie y con
`--jobs 4`; la de OGR-CoreBlock contra este árbol, 1263 en verde y 8 en rojo, ninguno de `ogr_ui`: 2 por correr una copia exportada (sin git, `test_rule9::test_the_listing_uses_git_and_falls_back_to_the_tree`; la versión instalada, 0.1.21, frente a la exportada, 0.1.20, en `test_package`) y 6 de tiempos (`test_geometry_batches`, `test_strength_batches`, `test_ui_editors_timing`, `test_ui_stereonet_output`, `test_rule9`), que fallan igual con la `ogr-gui` 0.2.5 instalada corridos aparte en este PC. Los tests nuevos están en
`tests/test_color_scheme_v026.py` (7 casos).

Medido en el proceso con la plataforma `windows`, el contraste del cuadro de una casilla y de un botón de opción sin
marcar con su fondo (con la 0.2.5, entre paréntesis): sistema claro, tema claro 5,84 (5,84) y oscuro 6,09 (**1,33**);
sistema oscuro simulado, tema claro 5,84 (6,77, sobre la paleta oscura guardada como la clara) y oscuro 6,09 (6,09).
La paleta guardada para el claro con el sistema oscuro tiene luminosidad 243 (30 con la 0.2.5).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheSchemeOfTheTheme.test_each_theme_tells_its_scheme`, `test_it_is_told_before_the_light_palette_is_kept` | verde |
| RF-2 | `TestTheSchemeOfTheTheme.test_it_is_told_before_the_light_palette_is_kept`; `TestOnWindows.test_and_on_a_dark_system_the_light_theme_is_light` | verde |
| RF-3 | `TestOnWindows.test_a_check_box_reads_in_both_themes_on_a_light_system` (con su control, por debajo de 3), `test_and_on_a_dark_system_the_light_theme_is_light` | verde |
| RF-4 | `TestTheSchemeOfTheTheme.test_the_palette_and_the_sheet_of_each_theme_are_as_they_were`; `test_themes_icons_v010` | verde |
| RF-5 | `TestTheSchemeOfTheTheme.test_a_qt_without_schemes_applies_the_theme_as_before` (offscreen: `Unknown`) | verde |
| RF-6 | `TestTheSchemeOfTheTheme.test_a_qt_without_schemes_applies_the_theme_as_before` (sin `setColorScheme`) | verde |
| RF-7 | `TestTheSchemeOfTheTheme.test_the_scheme_goes_back_to_the_system` | verde |

En la CI, Linux y macOS no miden RF-3 (lo dicen); el Windows de la CI lo mide si allí el estilo es `windows11`, y si
la plataforma `windows` no arranca, lo dice.

**Lista de diseño:**

**Toda pieza**
- [x] No importa el núcleo ni ningún programa (`test_layering_v010`).
- [x] No añade textos.
- [x] No añade colores: la paleta y las hojas, iguales (RF-4), probada en los dos temas.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado: los ayudantes de los tests devuelven el esquema
      (`forget_color_scheme`); la medida de RF-3, en un proceso aparte.

**Color, tema o icono**
- [x] Contraste de al menos 3:1 de la casilla y del botón de opción en los dos temas (RF-3): 5,84 y 6,09.

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».
