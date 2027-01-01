# Spec 022 — Una tabla de números aceptada sin tocarla no cambia ninguno

> Estado: hecha (2027-01-01, v0.2.12)

## Contexto y objetivo

Una tabla enseña sus números recortados y el diálogo los lee del texto al aceptar: abrirla y aceptarla cambia los
números. La spec 016 lo arregló para las casillas (`keep_value`, `kept_value`); faltan las celdas. Lo avisa la sesión de
OGR Slip2D (punto B2 de su traspaso del 2027-01-01; su D559, 0.1.617), sin haber mirado los programas. Mirados el
2027-01-01, les pasa a los cuatro:

| Programa | Tabla | Antes → después de aceptar |
|---|---|---|
| OGR FEM2D | «Edit Coordinates» | 4171234.5 → 4171230 (abriendo y aceptando el diálogo) |
| OGR-CoreBlock | el bulón definido por el usuario | 1/3 → 0.33333333 (cargando y leyendo la tabla) |
| OGR InfraBlock | los puntos del trazado | 123.4567 → 123.457 (por el formato de su código) |
| OGR SupraBlock | la superficie de agua y las cargas | 1/3 → 0.3333333333 (por el formato de su código) |

OGR InfraBlock, en su tabla de coordenadas, y OGR FEM2D, en otros diálogos, tienen cada uno su propio arreglo.

## Usuarios / actores

- El ingeniero que abre una tabla para mirar y pulsa «OK».
- El programa que llena y lee una tabla de números.

## Historias de usuario

- H1: Como ingeniero quiero que mirar una tabla no mueva mi modelo.
- H2: Como ingeniero quiero corregir una cifra de un número sin perder las que la tabla no enseña.

## Requisitos funcionales (EARS)

- **RF-1**: EL SISTEMA dará una celda que enseña un texto y guarda un número, y devolverá ese número, hasta el último
  bit, mientras nadie escriba en ella.
- **RF-2**: CUANDO el usuario escriba en la celda, EL SISTEMA devolverá el número escrito, también si es el mismo texto
  que se veía.
- **RF-3**: CUANDO el programa cambie el texto de la celda, EL SISTEMA devolverá el número del texto nuevo.
- **RF-4**: CUANDO se abra la celda para escribir en ella, EL SISTEMA enseñará el número entero, y si se deja sin tocar
  la celda no cambiará.
- **RF-5**: DONDE el programa guarde el número en otra unidad que la que enseña, EL SISTEMA devolverá el guardado sin
  convertir mientras nadie escriba, y el escrito convertido por el programa.
- **RF-6**: SI la celda no existe, está vacía o no tiene un número escrito con punto decimal, ENTONCES EL SISTEMA lo dirá
  con `ValueError`; y también si el programa le da a guardar algo que no es un número finito.
- **RF-7**: EL SISTEMA dejará como estaban las celdas que no se hacen así, y los datos propios que un programa guarde en
  una celda.

## Requisitos no funcionales

Ningún texto nuevo. Los números, con `read_number` y `exact_text` (spec 005).

## Diseño

- D-7: lo que se enseña y lo que vale. La celda en reposo se ve como antes; el número entero sale al abrirla.

## Qué cambia para los programas

Compatible: va en la **0.2.12**. Un programa no gana nada hasta que llena y lee sus tablas con las funciones nuevas: las
cuatro de arriba. OGR FEM2D fija la `v0.2.0`, así que antes tiene que subir.

## Casos límite

- Quien escribe y luego deja el número entero como estaba ha escrito: el valor es el mismo y la celda enseña todas sus
  cifras.
- Una celda movida de fila conserva su número; un programa que mueve solo los textos lo pierde.
- La coma decimal se rechaza (spec 005). En Slip2D se lee como punto.

## Fuera de alcance

- Cambiar las tablas de los programas.
- Una tabla sobre un modelo propio (`QAbstractTableModel`): ahí el número ya lo tiene el modelo.

## Criterios de finalización

- Todos los RF con su test, y la suite entera en verde en las tres plataformas.
- El changelog, `consumidores.md` y los avisos a los programas.

## Dudas abiertas

Ninguna.

## Validación

2027-01-01, en la rama `dev/020-022-traspaso-slip2d`. Suite entera sin filtrar, con `--jobs 4`: 914 de 914, sin fugas. Los
tests son de `tests/test_number_cells_v0212.py`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheCell.test_untouched_it_gives_its_number_back`, `test_writing_in_one_changes_that_one`, `test_moved_to_another_row_it_keeps_its_number` | verde |
| RF-2 | `TestTheCell.test_what_the_user_writes_is_the_users`, `test_in_a_real_view` | verde |
| RF-3 | `TestTheCell.test_a_text_the_program_sets_counts` | verde |
| RF-4 | `TestTheCell.test_it_opens_with_its_whole_number_and_left_alone_it_stays`, `test_in_a_real_view` | verde |
| RF-5 | `TestAnotherUnit`, los dos | verde |
| RF-6 | `TestWithoutANumber`, los dos | verde |
| RF-7 | `TestWhatDoesNotChange`, los dos | verde |

Las funciones son nuevas: contra la 0.2.11 fallan los 13 porque no existen.

Lista de diseño:

- [x] No importa el núcleo ni ningún programa.
- [x] Sus textos: ninguno nuevo; la coma se dice como en la spec 016.
- [x] Sus colores: no aplica.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado.
- [x] Lo que la celda enseña al abrirse es lo que vale.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.12.md`, §5.
