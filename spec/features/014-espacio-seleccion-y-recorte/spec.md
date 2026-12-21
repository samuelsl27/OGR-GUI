# Spec 014 — En la entrada X,Y el espacio separa; lo rechazado, seleccionado; el mensaje, recortado cuando cambia su sitio

> Estado: hecha (2026-12-21, v0.2.7). Aprobada el 2026-12-21. La propietaria aprobó la spec y que el plan, las tareas, la implementación y la
> versión sigan sin parar en cada puerta, salvo que algo choque con la spec o con una regla.

## Contexto y objetivo

OGR InfraBlock lo pide el 2026-12-21 (`Block/Promps/2026_12_21_infrablock_pide_ogr_gui_espacio_seleccion_y_recorte.md`,
R01-09 de su revisión 01, «dibujar por coordenadas», prioridad media), con copia a OGR-CoreBlock, OGR SupraBlock y los
programas que usan la entrada X,Y. Es blanda: InfraBlock lo hace con una copia local (`gui/point_entry.py` y
`gui/status_bar.py`) que quita cuando llegue.

Tres cosas:

1. **El espacio separa x e y.** Decisión de la propietaria del 2026-12-21, que enmienda la spec 006 y D-7: los
   tutoriales del programa de referencia de InfraBlock dan los vértices en columnas «X Y» («264.5 303») y dicen que x e
   y se separan «con un espacio o una coma». El decimal sigue siendo **siempre el punto** (spec 005): la coma decimal y
   el punto y coma se siguen rechazando. Compatible hacia atrás: todo lo que hoy se lee da el mismo punto.
2. **Lo rechazado, seleccionado.** Hoy un texto rechazado se queda en la entrada (D-7) sin seleccionar, y lo siguiente
   que se teclea se pega detrás («6277.5 306277.5 317a» en la revisión de InfraBlock).
3. **El mensaje de la barra, recortado cuando cambia su sitio.** Dos defectos de `ElidingStatusBar`:
   - `message_room` busca los indicadores con `findChildren(QWidget, "", Qt.FindDirectChildrenOnly)`, y en PySide6 un
     nombre vacío filtra **por nombre vacío**: solo da los hijos sin `objectName`. Comprobado aquí el 2026-12-21
     (PySide6 6.12.0): con un rótulo sin nombre y otro con él, la búsqueda da 1 y `findChildren(QWidget,
     options=Qt.FindDirectChildrenOnly)` da 2. Los rótulos permanentes de InfraBlock tienen nombre, y el mensaje corría
     por debajo de ellos, cortado por Qt sin «…»;
   - el mensaje solo se recorta al mostrarse y al cambiar la barra de tamaño. Cuando un widget permanente crece, se
     mueve, se enseña o se oculta (la petición de una orden que admite más letras), el mensaje se queda recortado para
     el sitio que tenía.

## Usuarios / actores

- OGR SupraBlock y OGR InfraBlock, que lo reciben por la etiqueta de OGR-CoreBlock que fijan; OGR-CoreBlock sube la
  fijación de su extra `[gui]`.
- OGR FEM2D (fija la `v0.2.0`), cuando fije una versión que lo traiga; OGR Slip2D y OGR Data, si lo adoptan.
- El ingeniero que copia vértices de una tabla «X Y» o los teclea con un espacio, y el que lee la barra de estado.

## Historias de usuario

- H1: Como ingeniero quiero escribir «264.5 303» en la entrada X,Y, como en una tabla de vértices, y que sea el punto.
- H2: Como ingeniero quiero que, si me equivoco, lo siguiente que teclee sustituya lo rechazado en vez de pegarse
  detrás.
- H3: Como ingeniero quiero leer el final de un mensaje de la barra, con «…» si no cabe, también cuando a su derecha
  aparece o crece un rótulo con nombre.

## Requisitos funcionales (EARS)

- **RF-1** (evento): CUANDO se lea un punto sin coma ni «<» y su cuerpo (lo que sigue a «@», si lo hay) sean dos
  números separados por blancos (uno o más espacios, o un tabulador), EL SISTEMA los leerá como x e y: «264.5 303»,
  «  264.5    303 », «264.5\t303», y «@13 0» desde el punto de referencia.
- **RF-2** (ubicuo): EL SISTEMA leerá un punto con coma con la regla de la 0.2.0, sin cambios: «264.5, 303»,
  «264.5,303», «1,5» (= (1, 5)).
- **RF-3** (no deseado): SI el texto tiene una coma decimal («264,5 303»: la coma separa «264» de «5 303», que no es un
  número; «264,5, 303»), un punto y coma («1.5;2.5», «1.5; 2.5»), uno o tres números separados por blancos, o
  cualquier otra cosa que hoy se rechaza, ENTONCES EL SISTEMA lo rechazará con su motivo, como hoy.
- **RF-4** (ubicuo): EL SISTEMA dirá en el motivo de un punto no leído las dos formas: «Write a point as x, y or x y
  with a decimal point (1.5, 2.5 or 1.5 2.5), @dx, dy or @distance<angle.», y en español «Escribe un punto como x, y o
  x y con punto decimal (1.5, 2.5 o 1.5 2.5), @dx, dy o @distancia<ángulo.»; y la ayuda de la entrada también («x, y
  or x y with a decimal point»). El texto guía `x, y · @dx, dy · @d<a` no cambia.
- **RF-5** (evento): CUANDO la entrada X,Y rechace un texto, EL SISTEMA lo dejará en ella seleccionado entero y con el
  foco: la tecla siguiente lo sustituye, y una flecha o un clic quitan la selección para corregirlo.
- **RF-6** (ubicuo): EL SISTEMA contará, para el sitio del mensaje, todos los widgets de la barra a su derecha, tengan
  o no nombre.
- **RF-7** (evento): CUANDO un widget de la barra (también uno añadido después de construirla) se mueva, cambie de
  tamaño, se enseñe o se oculte mientras dura un mensaje que la barra ha recortado, EL SISTEMA lo recortará otra vez al
  sitio que queda, con el tiempo que le queda, y solo si el recorte cambia.
- **RF-8** (no deseado): SI no hay mensaje, la barra no se ve o el mensaje es uno que Qt puso y ya no está, ENTONCES
  EL SISTEMA no lo tocará.

## Requisitos no funcionales

- Linux, Windows y macOS.
- Capas: sin el núcleo ni ningún programa.
- Ningún test deja estado (regla 5).

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-7** (enmendado por esta spec): se acepta `12.5, 3.2`, `12.5,3.2` y `12.5 3.2` en la entrada X,Y; el decimal es
  siempre el punto; lo ambiguo se rechaza con un mensaje que dice qué falta, y lo rechazado se queda para corregirlo
  (RF-1 a RF-5).
- **D-10**: el texto de un mensaje se lee entero o se ve que está cortado (RF-6, RF-7).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [ ] No importa el núcleo ni ningún programa.
- [ ] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; ningún texto queda fuera del censo.
- [ ] No añade colores; probada en los dos temas donde se dibuja.
- [ ] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).

**Entrada o barra de estado**
- [ ] Lo rechazado se queda con su motivo y se corrige sin borrarlo a mano (RF-5).
- [ ] El mensaje acaba en «…» donde empieza el primer widget de la derecha, con nombre o sin él (RF-6, RF-7).

**Y siempre**
- [ ] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.7). Todo lo que hoy se lee da el mismo punto; lo que antes se rechazaba
con un espacio ahora se lee. El motivo y la ayuda cambian de clave: un programa que compare el texto en sus tests lo
actualiza.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]`.
- **OGR InfraBlock**: con esa etiqueta, borra `gui/point_entry.py` y la parte de `gui/status_bar.py` que toma la
  entrada (`_take_entry`, `submit_point`) y la que recorta el mensaje (`message_room`, `fit_message`, `childEvent`,
  `eventFilter`).
- **OGR SupraBlock**: nada propio.
- **OGR FEM2D** (fija la `v0.2.0`), **OGR Slip2D, OGR Data**: nada hasta que fijen una versión que lo traiga; entonces,
  los tests que esperen que «1.5 2.5» se rechace.

## Casos límite

- «1.5 -2.5» es un punto; «1.5 - 2.5» son tres piezas y se rechaza (RF-1, RF-3).
- «@13 0» sin punto de referencia: el motivo de siempre, que pide un primer punto.
- «1 2@», «1 2 3», «1.5», «1.5;2.5»: se rechazan con el motivo (RF-3).
- Un mensaje que cabe entero y un rótulo que crece sin quitarle sitio: no se vuelve a poner (RF-7, «solo si cambia»).
- Un mensaje con tiempo que se recorta otra vez: conserva el que le queda; si ya se agotó, no vuelve (RF-7).
- El consejo de una acción que Qt pone desde C++: se sigue recortando como en la 0.2.6.

## Fuera de alcance

- La coma decimal en la entrada X,Y (spec 006): sigue rechazada.
- Otros separadores (punto y coma, barra).
- Que la barra cambie de forma o de orden.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- La suite entera de OGR-CoreBlock en verde contra este árbol.
- D-7 enmendado en `referencias-de-diseno.md`.
- La lista de diseño marcada.
- El changelog de la versión dice qué se encontró y qué tiene que cambiar cada programa.

## Dudas abiertas

- Ninguna.

## Validación

2026-12-21, en la rama `dev/014-015-entrada-xy-y-contraste` (Windows 11, PySide6 6.12.0 del `.venv`). La suite
entera, sin filtrar y sin fugas, da **769 casos y 769 en verde**, en serie y con `--jobs 4`. La suite de OGR-CoreBlock (`0d1aa3f`, su `v0.1.24`, en una copia exportada) contra este árbol, con su `.venv` y este árbol por delante en el `PYTHONPATH` (`ogr_ui` 0.2.7 de aquí): 1275 en verde y 8 en rojo, ninguno de `ogr_ui`: 1 por ser una copia exportada (sin git, `test_rule9::test_the_listing_uses_git_and_falls_back_to_the_tree`) y 7 de tiempos (`test_geometry_batches` 2, `test_strength_batches`, `test_ui_editors_timing` 2, `test_ui_stereonet_output`, `test_rule9` el de los 3 s), los mismos que fallaban con la 0.2.6 en la validación de la spec 013.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_space_separates_v027`: `TestWhatIsRead` (5), `TestTheEntryInTheBar.test_a_point_with_a_space_is_handed_over` | verde |
| RF-2 | `TestWhatIsRead.test_with_a_comma_as_in_0_2_0`, `test_the_space_and_the_comma_give_the_same_point_to_the_bit`; `test_coordinate_comma_v020`, `test_point_entry_v013` | verde |
| RF-3 | `TestWhatIsStillRefused` (4) | verde |
| RF-4 | `TestWhatIsSaid` (3) | verde |
| RF-5 | `TestTheEntryInTheBar.test_a_text_refused_is_left_chosen_whole`, `test_so_the_next_key_replaces_it`, `test_and_an_arrow_takes_the_choice_away_to_correct_it`, `test_it_keeps_the_focus` | verde |
| RF-6 | `test_eliding_bar_v027`: `TestTheRoomSeesEveryWidget` (2) | verde |
| RF-7 | `TestTheMessageIsCutAgain` (3) | verde |
| RF-8 | `TestNothingWhenNothingChanges` (4); `test_status_bar_v010.TestALongMessageIsNotHidden` | verde |

La CI de la PR #19, en verde en Linux, Windows y macOS (769 de 769 en cada una).

Sin el cambio, los tests nuevos fallaban: 11 de 17 de `test_space_separates_v027` y 4 de 9 de
`test_eliding_bar_v027` (la búsqueda de `findChildren` con un rótulo con nombre, y el mensaje que no se recortaba
otra vez).

**Lista de diseño:**

**Toda pieza**
- [x] No importa el núcleo ni ningún programa (`test_layering_v010`).
- [x] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py` (`test_i18n_v010`, `test_text_census_v010`);
      salen las dos claves de la 0.2.0.
- [x] No añade colores.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado.

**Entrada o barra de estado**
- [x] Lo rechazado se queda con su motivo y se corrige sin borrarlo a mano (RF-5).
- [x] El mensaje acaba en «…» donde empieza el primer widget de la derecha, con nombre o sin él (RF-6, RF-7).

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».
