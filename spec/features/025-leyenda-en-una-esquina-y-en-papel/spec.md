# Spec 025 — La leyenda sobre una esquina de la vista, y en papel

> Estado: hecha (2027-01-02, v0.2.13)

## Contexto y objetivo

Lo pide la sesión de OGR Slip2D (2027-01-01, punto 2 de `_traspaso_ogr_gui_0.1.654`; su spec 014, paso 5): sin esto no puede
adoptar la leyenda. La suya flota en una esquina del dibujo y se imprime; la de `ogr_ui` solo va en un panel. Quedó fuera de la
0.2.12 porque nadie la pedía.

Al probar la de Slip2D (`0bf3e634`, 2027-01-02) salieron dos defectos que no se traen:

- **En una vista baja se sale.** La leyenda mide 180 px como poco. En una vista de 300 × 170, abajo, empieza 35 px por encima
  del borde y pierde el título; arriba, pierde el final de la escala.
- **Al destruirse la vista escribe un error en la consola** (`'ColourScaleLegend' object has no attribute '_view'`).

## Usuarios / actores

- El ingeniero que quiere la escala junto al dibujo, en pantalla y en la figura impresa.
- El programa que coloca la leyenda en su ventana y compone la figura.

## Historias de usuario

- H1: Como ingeniero quiero la leyenda en la esquina que menos tape el dibujo.
- H2: Como ingeniero quiero la misma leyenda en el papel, legible aunque trabaje con el tema oscuro.

## Requisitos funcionales (EARS)

- **RF-1**: EL SISTEMA dejará colocar la leyenda sobre cualquiera de las cuatro esquinas de una vista con desplazamiento, separada de
  los márgenes izquierdo e inferior que el programa diga (sus reglas), y dirá en qué esquina está.
- **RF-2**: CUANDO cambie el tamaño de la vista, EL SISTEMA mantendrá la leyenda en su esquina.
- **RF-3**: MIENTRAS esté sobre una vista, EL SISTEMA dejará pasar el ratón a la vista.
- **RF-4**: CUANDO el programa lo pida, EL SISTEMA devolverá la leyenda a ser una pieza que se pone en un panel, como si nunca hubiera
  estado sobre la vista.
- **RF-5**: DONDE el programa lo pida, EL SISTEMA pintará un fondo con borde detrás de la leyenda que está sobre una vista; si no,
  se verá el dibujo.
- **RF-6**: EL SISTEMA dará la leyenda como imagen para papel, con los píxeles que se le pidan por cada uno de la pantalla: texto
  negro con cualquier tema, sobre blanco si tiene fondo y transparente si no.
- **RF-7**: SI la leyenda no cabe en la vista, ENTONCES EL SISTEMA dejará a la vista su principio, con el título entero si su ancho cabe.
- **RF-8**: SI la esquina no existe, ENTONCES EL SISTEMA lo rechazará nombrándola.
- **RF-9**: CUANDO se destruya la vista o la leyenda, en cualquier orden, EL SISTEMA no escribirá ningún error.
- **RF-10**: MIENTRAS nadie la ponga sobre una vista, EL SISTEMA pintará la leyenda como la 0.2.12, píxel a píxel.

## Requisitos no funcionales

Linux, Windows y macOS; tema claro y oscuro. Sin textos nuevos.

## Diseño

- D-10 (se lee en los dos temas y en papel) y D-12 (la misma función pinta el dibujo, la leyenda y la imagen para papel).

## Qué cambia para los programas

Compatible: quien la tenga en un panel no nota nada.

- **OGR Slip2D**: los mismos nombres y argumentos que usa hoy. Donde la leyenda cabe, el mismo dibujo; cambia en una vista más baja
  que ella. El título por defecto, aquí, está vacío: lo pone el programa.
- **OGR InfraBlock** coloca hoy una sobre su vista con código suyo y puede pasar a esta cuando quiera.

## Casos límite

- Pasar de una vista a otra, o a otra esquina de la misma.
- Una imagen para papel de una leyenda que está en un panel: tinta negra, sin fondo nuevo.
- Dos leyendas en la misma esquina se tapan: lo evita el programa.

## Fuera de alcance

- El diálogo que elige la esquina y el fondo, y componer la página: son del programa.
- Arrastrar la leyenda con el ratón.

## Criterios de finalización

- Todos los RF con su test y la suite entera en verde en las tres plataformas.
- En cada esquina, con y sin fondo, y en papel: el mismo dibujo que la de Slip2D 0.1.654, píxel a píxel, donde cabe.
- Mirada en una captura, en los dos temas.

## Dudas abiertas

Ninguna.

## Validación

2027-01-02, en la rama `dev/024-026-slip2d-pasos-4-y-5`. Suite entera sin filtrar, con `--jobs 8`: 943 de 943, sin fugas. Los
tests son de `tests/test_legend_corner_v0213.py`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestItsPlace.test_each_corner_clear_of_the_edges` | verde |
| RF-2 | `TestItsPlace.test_it_keeps_it_when_the_view_changes`, `test_from_one_corner_or_view_to_another` | verde |
| RF-3 | `TestItsPlace.test_the_mouse_goes_through_to_the_view` | verde |
| RF-4 | `TestWhatItPaints.test_back_in_a_panel_it_is_as_if_it_never_left` | verde |
| RF-5 | `TestWhatItPaints.test_the_background_covers_the_view_or_not` | verde |
| RF-6 | `TestWhatItPaints.test_on_paper_it_is_black_in_any_theme`, `test_on_paper_it_has_the_pixels_asked_for`, `test_on_paper_from_a_panel` | verde |
| RF-7 | `TestItsPlace.test_a_view_smaller_than_it_shows_its_beginning` | verde |
| RF-8 | `TestItsPlace.test_an_unknown_corner_is_refused_naming_it` | verde |
| RF-9 | `TestTakenApart.test_no_error_in_any_order`; falla sin la guarda | verde |
| RF-10 | `TestWhatItPaints.test_back_in_a_panel_it_is_as_if_it_never_left`, y la comparación de abajo | verde |

**El dibujo, píxel a píxel** (plataforma `windows`, las mismas bibliotecas): en un panel, igual que la 0.2.12 en los dos temas, por bandas y
continua; en las cuatro esquinas, con y sin fondo, y en papel, igual que la de Slip2D 0.1.655.

Lista de diseño:

- [x] No importa el núcleo ni ningún programa; sin textos nuevos.
- [x] Sus colores, los de la paleta del tema; en papel, negro sobre blanco.
- [x] Mirada en capturas con la plataforma `windows`, en los dos temas y en papel.
- [x] Probada sin pantalla y sin dejar estado.
- [x] La leyenda lleva números y lo que representa.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.13.md`, §5.
