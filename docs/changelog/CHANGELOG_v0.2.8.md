# OGR GUI 0.2.8 — 2026-12-23

Un cambio compatible que pide OGR Slip2D: [spec 016](../../spec/features/016-casilla-que-dice-lo-que-vale/spec.md), **la
casilla numérica dice por qué rechaza una coma, y lo que muestra es siempre lo que vale**. Es una decisión de la
propietaria del 2026-12-22, y Slip2D lo tiene desde sus 0.1.592 a 0.1.597
(`Slip2D/referencias/_traspaso_ogr_gui_number_box.md`).

**Se nota al teclear**, sin cambiar nada en el programa: los avisos, lo que ya no entra y lo que hace Intro.

## 1. Qué cambia

| Pieza | 0.2.7 | 0.2.8 |
|---|---|---|
| `NumberBox`, una coma | no entra, sin decirlo: «1,2» queda en 12 | no entra, emite `comma_refused` y enseña bajo la casilla «El separador decimal es el punto: escribe 1.2, no 1,2.» |
| `NumberBox`, una cifra fuera del rango | se ve, y la casilla vale lo anterior: 150 con máximo 100 valía 15 | no entra y se dice el rango. Sí entra lo que con más cifras puede caber (`5` con mínimo 10) |
| `NumberBox`, un decimal de más | entra, se deja de ver y se conserva: 1.239 se veía 1.24 | no entra y se dice cuántos admite |
| `NumberBox`, Intro sobre lo que no vale (`-`, `1e`, `5` con mínimo 10) | lo corrige y acepta el diálogo | lo corrige, lo selecciona, emite `editingFinished` y **no** acepta el diálogo; el segundo Intro sí. Si estaba fuera del rango lo dice, también al salir de la casilla |
| `NumberBox(scientific=True)` | `decimals()` redondea a decimales absolutos: 0.00012345 con 3 quedaba en 0 | son los de la mantisa, en lo que se teclea y en lo que pone el programa; el rango no se redondea; un número fuera de él entra mientras un exponente pueda devolverlo |
| `PreciseNumberBox` | — | nueva: muestra y conserva todas las cifras, y admite `4.54e-5` con máximo 1 |
| `keep_value(box, stored, shown=None)`, `kept_value(box)` | — | nuevas: el valor exacto vuelve mientras nadie edite la casilla (también `QSpinBox`) |
| `NumberCellDelegate`, `number_columns(table, *columns)` | — | nuevos: la regla de la coma en las celdas cuyo número es texto; se pueden dejar vacías |
| `ogr_ui.dialogs.number_prompt.ask_number` | — | nueva, en lugar de `QInputDialog.getDouble`, con los mismos argumentos en el mismo orden (`step`, por nombre) |
| `ogr_ui.numbers.exact_text` | — | nueva: el texto más corto que se lee como el mismo número |
| Los diálogos de contornos y de enganche | al aceptar redondeaban y recortaban | lo que no se toca vuelve igual; «Fit to results» usa el rango exacto |
| `ogr_ui.testing.texts` | — | revisa el título y la etiqueta de `ask_number` |

`NumberBox()` se construye y se usa igual. Cuatro textos nuevos, con su español.

## 2. Qué se encontró

- **Los dos diálogos de `ogr_ui` cambiaban números al abrir y aceptar.** Contornos: 0.123456 volvía como 0.1235 y 50
  intervalos como 40. Enganche: 150 px volvían como 100 y un espaciado de 0.00004 como 0. Con resultados de 1e-6 a 3e-6,
  «Fit to results» daba el rango 0–0.
- **Tres diferencias con la casilla de Slip2D**, medidas en su 0.1.597 y anotadas en `docs/consumidores.md`: su
  tolerancia deja pasar decimales en números grandes (`123456789.0001` con 3 decimales); mira el signo en el valor, y en
  un rango de −0.5 a −0.01 `-0.02` acaba en −0.2; y no dice el decimal que sobra ni el rango de un `5` con mínimo 10.
- **`ask_number` no usa `QInputDialog`.** Slip2D cambia un momento el idioma por defecto de Qt; aquí lo prohíbe la spec
  005 (RF-12). Con un diálogo propio, el número sigue además todas las reglas de la casilla.
- **Un aviso enseñado mientras se sale de la casilla no se llegaba a ver**: Qt lo cierra cuando otro widget recibe el foco
  o se suelta el ratón. Sale cuando el cambio de foco ha terminado; medido también con la plataforma `windows`.
- **`4.54e-5` no se puede teclear en una `NumberBox` con máximo 1**: el 4 se sale del rango. En la 0.2.7 sí se podía. Esos
  campos van en `PreciseNumberBox`.

## 3. Tests

- `tests/test_number_box_v028.py` (39 casos) y `tests/test_keep_values_v028.py` (12), adaptados de los dos de Slip2D: en
  máquinas de España, Estados Unidos y Alemania, en los dos idiomas, tecla a tecla. Devuelven el idioma, el locale por
  defecto y el portapapeles.
- Contra la 0.2.7 fallan todos menos `TestTheContourDialog.test_every_box_still_writes`, que vigila la regla 7: que
  conservar el valor no deje muerta una casilla.
- La suite entera de este repositorio, sin filtrar: 820 de 820 en cuatro procesos aquí, y en serie en la CI de la PR #21,
  en verde en Linux, Windows y macOS. (Corregido el 2026-12-23, con la 0.2.9: decía que aquí también fue en serie; esa
  corrida dio 819, por la versión `.dev0` sin su changelog, y no se repitió.)
- Las suites de los programas, en copias exportadas, contra este árbol y contra la 0.2.7:
  - **OGR-CoreBlock** (`6b4cc12`, su `v0.1.26`): 1297 en verde y 14 en rojo; 13 de tiempos y uno porque la copia no tiene
    git. Con la 0.2.7 eran 10, de los mismos dos tipos. Los de tiempos cambian de una corrida a otra: repetidos solos,
    fallan 5 con la 0.2.7 y 6 con esta, por márgenes de pocos ms;
  - **OGR InfraBlock** (`6088c7e`): 1508 en verde y 5 en rojo, de tiempos, que también fallan con la 0.2.7;
  - **OGR SupraBlock** (`2d2b592`): 1653 en verde y 6 en rojo: 4 de tiempos, que también fallan con la 0.2.7, y **2 por
    este cambio** (§4);
  - **OGR FEM2D** (`5a0ac34`): los 2968 casos han corrido, los que dependen de su motor compilado en una segunda pasada.
    Fallan 6: 2 porque la copia no tiene git, el de la versión instalada, el del espacio en la entrada X,Y (cambiado en
    la 0.2.7) y 2 de tiempos (`test_the_default_grace_stops_between_stages`, que repetido solo pasa, y `test_case_005`,
    que da 1,3 s con las dos versiones).

## 4. Qué tiene que hacer un programa

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.8`. Nada más.
- **OGR SupraBlock**: la recibe con la etiqueta de OGR-CoreBlock que la traiga. Tiene que cambiar dos tests de
  `tests/test_typed_cells.py` (los de un clic y de doble clic en el panel): teclean `-3` en la dirección de buzamiento,
  de 0 a 360, y esperan verlo escrito. En la 0.2.7 se veía `-3` y la casilla valía lo anterior; ahora queda `-` y se dice
  el rango. Con números dentro del rango pasan.
- **OGR InfraBlock**: la recibe igual, sin nada que cambiar.
- Los dos, si quieren la misma regla en las casillas que aún son `QDoubleSpinBox`, las cambian por `NumberBox`.
- **OGR FEM2D** (fija la `v0.2.0`), cuando suba: el `s` de Hoek-Brown de `dialogs/materials.py` a `PreciseNumberBox`, y el
  `QInputDialog.getDouble` de `interpret/window.py` a `ask_number`. Puede sustituir su `Number.shown` por `keep_value` y
  `kept_value`; no es necesario.
- **OGR Slip2D y OGR Data**: nada; no lo usan. Cuando Slip2D lo adopte, sus nombres son los mismos.
