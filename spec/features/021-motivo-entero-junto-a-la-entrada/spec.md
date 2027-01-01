# Spec 021 — El motivo de una entrada en gris se lee entero

> Estado: hecha (2027-01-01, v0.2.12)

## Contexto y objetivo

`DisabledReasonFilter` escribe en la barra de estado el motivo de la entrada de menú en gris que está bajo el ratón. En
una ventana estrecha la barra lo corta con «…», y el mensaje se borra al salir del menú para ir a leer su ayuda. Lo
avisa la sesión de OGR Slip2D (punto A2 de su traspaso del 2027-01-01; su D519, 0.1.613). Medido aquí en `b50f006`, sin
pantalla: con la ventana a 500 px un motivo de 97 letras sale cortado, y dejar el ratón sobre la entrada no enseña nada.

## Usuarios / actores

- El ingeniero que quiere saber qué le falta para usar una orden.
- Los programas que llaman a `disabled_reasons.install`, que no tienen que cambiar nada.

## Historias de usuario

- H1: Como ingeniero quiero leer entero por qué una orden está en gris, con cualquier ancho de ventana.

## Requisitos funcionales (EARS)

- **RF-1**: CUANDO el ratón se quede quieto sobre una entrada en gris con motivo, EL SISTEMA lo enseñará entero en una
  ayuda junto a ella, con cualquier ancho de ventana, también en un submenú.
- **RF-2**: EL SISTEMA partirá el motivo en líneas y lo enseñará letra por letra, también si lleva `<`, `>` o `&`.
- **RF-3**: EL SISTEMA no enseñará ninguna ayuda nueva sobre una entrada activa ni sobre una en gris sin motivo.
- **RF-4**: EL SISTEMA seguirá escribiendo el motivo en la barra de estado como hasta ahora.

## Requisitos no funcionales

Las tres plataformas; ningún texto nuevo.

## Diseño

- D-4 (lo que no aplica, con su porqué) y, de la lista, «lo que no cabe se corta con «…» y se puede leer entero».

## Qué cambia para los programas

Compatible: va en la **0.2.12**. Nada que cambiar en ninguno. Se nota al dejar el ratón sobre una entrada en gris.

## Casos límite

- Un menú al que el programa puso `setToolTipsVisible(True)`: sus entradas activas siguen enseñando su ayuda.
- Una acción en gris de una barra de herramientas no pasa por el filtro: enseña su ayuda de siempre.

## Fuera de alcance

- Los menús contextuales: `install` solo cubre los de la barra de menús, como hasta ahora.

## Criterios de finalización

- Todos los RF con su test, que falla en la 0.2.11 donde el RF cambia algo, y la suite entera en verde en las tres
  plataformas.

## Dudas abiertas

Ninguna.

## Validación

2027-01-01, en la rama `dev/020-022-traspaso-slip2d`. Suite entera sin filtrar, con `--jobs 4`: 914 de 914, sin fugas. Los
tests son de `tests/test_reason_tooltip_v0212.py`, clase `TestTheWholeReason`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_it_is_beside_the_entry_where_the_bar_cuts_it`, a 500 y a 1366 px, también en un submenú | verde |
| RF-2 | `test_its_signs_are_not_read_as_markup` y el de RF-1, que compara el texto entero | verde |
| RF-3 | `test_other_entries_show_nothing_new` | verde, también en la 0.2.11 |
| RF-4 | `test_the_bar_goes_on_saying_it` | verde, también en la 0.2.11 |

Contra la 0.2.11 fallan dos de los cuatro; los otros dos vigilan lo que no cambia.

Lista de diseño:

- [x] No importa el núcleo ni ningún programa.
- [x] Sus textos: ninguno nuevo.
- [x] Sus colores, los de la ayuda de Qt con el tema; una ayuda igual, mirada en los dos temas (spec 020).
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado.
- [x] Lo que no cabe se corta con «…» y se puede leer entero.

Las suites de los programas contra este árbol, en `docs/changelog/CHANGELOG_v0.2.12.md`, §5.
