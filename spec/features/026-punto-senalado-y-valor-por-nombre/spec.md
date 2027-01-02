# Spec 026 — Un punto señalado en una gráfica, y un valor por nombre

> Estado: hecha (2027-01-02, v0.2.13)

## Contexto y objetivo

Lo pide la sesión de OGR Slip2D (2027-01-01, punto 3 de `_traspaso_ogr_gui_0.1.654`; su spec 014, paso 5): sin esto no puede
adoptar las gráficas. Usa dos cosas que `ogr_ui.xy_chart` no tiene: señalar el punto que es el resultado de una curva, y
comparar el valor de varios nombres, como el factor de cada método. Quedaron fuera de la 0.2.12 porque nadie las pedía.

Al probar las de Slip2D (`0bf3e634`, 2027-01-02) salieron dos defectos que no se traen:

- **La etiqueta del punto se pierde** si la gráfica tiene una sola serie sin nombre: no hay leyenda donde leerla.
- **Un valor que no es un número** (NaN) deja su línea sin punto y sin explicación.

## Usuarios / actores

- El ingeniero que lee una gráfica de resultados.
- El programa que da los datos y los textos.

## Historias de usuario

- H1: Como ingeniero quiero ver en la curva qué punto es el resultado.
- H2: Como ingeniero quiero comparar el valor de cada método, y saber cuál no lo tiene y por qué.

## Requisitos funcionales (EARS)

- **RF-1**: DONDE el programa dé un punto señalado, EL SISTEMA lo marcará sobre las series, con una línea hasta cada eje.
- **RF-2**: DONDE ese punto lleve etiqueta, EL SISTEMA la enseñará, tengan nombre las series o no.
- **RF-3**: MIENTRAS el programa no dé ningún punto, EL SISTEMA dibujará la gráfica como la 0.2.12.
- **RF-4**: EL SISTEMA dará una gráfica de un valor por nombre, en el orden recibido y con el primero arriba, con un punto en
  cada valor y su texto al lado, sobre un solo eje.
- **RF-5**: SI un nombre no tiene valor, o su valor no es un número finito, ENTONCES EL SISTEMA conservará su línea y escribirá en ella
  el texto que dio el programa.
- **RF-6**: EL SISTEMA abrirá la gráfica de valores sin bloquear el programa, la guardará con su ventana como las demás y escribirá los
  números de su eje con punto decimal.

## Requisitos no funcionales

Los textos los da y los traduce el programa. Sin dependencias nuevas.

## Diseño

- D-12: puntos y no barras. Los factores de los métodos se diferencian en centésimas: unas barras desde cero no lo enseñan, y desde
  otro sitio lo exageran.
- Un gráfico informativo es no modal (lista de diseño).

## Qué cambia para los programas

Compatible. **OGR Slip2D**: los mismos nombres y argumentos que usa hoy; señala puntos solo con dos series con nombre, donde la etiqueta ya
se veía. OGR FEM2D dibuja con las
suyas y no nota nada.

## Casos límite

- Ningún nombre con valor, o ninguna fila: la ventana se abre igual.
- Un punto señalado fuera del rango de las series: el eje se amplía.

## Fuera de alcance

- Exportar la gráfica o sus datos.

## Criterios de finalización

- Todos los RF con su test y la suite entera en verde en las tres plataformas.
- Miradas en una captura, en los dos temas.

## Dudas abiertas

Ninguna.

## Validación

2027-01-02, en la rama `dev/024-026-slip2d-pasos-4-y-5`. Suite entera sin filtrar, con `--jobs 4`: 943 de 943, sin fugas. Los
tests son de `tests/test_value_chart_v0213.py`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestAPointSingledOut.test_it_is_there_with_a_line_to_each_axis`, `test_one_out_of_the_series_is_seen` | verde |
| RF-2 | `TestAPointSingledOut.test_its_label_is_read_with_a_series_without_a_name` | verde |
| RF-3 | `TestAPointSingledOut.test_without_one_it_is_the_chart_of_always`, y la comparación de abajo | verde |
| RF-4 | `TestOneValueForEachName.test_the_order_the_dots_and_the_texts` | verde |
| RF-5 | `TestOneValueForEachName.test_the_order_the_dots_and_the_texts`, `test_no_value_or_no_row_opens_the_same` | verde |
| RF-6 | `TestOneValueForEachName.test_it_is_not_modal_and_is_kept`, `test_its_axis_does_not_take_the_locale` | verde |

**El dibujo, píxel a píxel** (las mismas bibliotecas): sin punto, igual que la 0.2.12; con punto y por nombre, igual que Slip2D 0.1.655.

Lista de diseño:

- [x] No importa el núcleo ni ningún programa; los textos los da y los traduce el programa.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado; miradas en capturas, en los dos temas.
- [x] Un gráfico informativo es no modal.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.13.md`, §5.
