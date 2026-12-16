# Spec 009 — Columnas de tabla que se leen enteras

> Estado: aprobada (2026-12-16). La propietaria pasó la petición de SupraBlock y pidió el encargo
> entero, hasta cerrar la petición, sin parar en cada puerta.

## Contexto y objetivo

Qt tiene tres maneras de dar ancho a las columnas de una tabla (`ResizeToContents`,
`resizeColumnsToContents` y `Stretch`, con `setStretchLastSection`), y las tres cortan lo que la
tabla enseña aunque sobre sitio. Lo pide la sesión de OGR SupraBlock el 2026-12-16
(`Block/Promps/2026_12_16_suprablock_pide_ogr_gui_columnas_que_caben.md`, corrección R01-14 de su
revisión 01, «columnas y cabeceras que no se leen», prioridad media), con copia a OGR InfraBlock y a
OGR-CoreBlock, cuyas tablas usan los mismos modos de Qt. Lo midió en Windows (Segoe UI 9), tabla a
tabla:

- Una casilla numérica puesta en una celda (`setCellWidget`) enseñaba solo las flechas o cortaba el
  número («0 kF»). Qt mide la casilla por lo que pide, no por el texto que enseña. No vuelve a
  medir cuando ese texto cambia, porque la casilla lo escribe con las señales de su línea
  bloqueadas. Y la casilla recibe el rectángulo del texto de la celda (`SE_ItemViewItemText`), unos
  7 px menos que la columna.
- La columna `Stretch` se queda con lo que sobra aunque sea menos que su contenido («Facto…»,
  «Slidin…»), y la última estirada deja un tercio de la tabla vacío.
- La cabecera va en una línea: en una tabla de 19 columnas de números cortos, las columnas sumaban
  3 061 px porque sus cabeceras («Force to Prevent Toppling (kN/m)») eran tres veces más anchas que
  los números.
- Una ventana cuya tabla es lo principal se abría a un tamaño escrito a mano (900 × 360), y la
  tabla quedaba fuera.

El defecto se ha reproducido en `ogr_ui` el 2026-12-16 (sin pantalla, con Segoe UI 9 cargada y el
tema claro), solo con Qt:

- Una casilla numérica en una columna `ResizeToContents` cuyo rango, sufijo y valor cambian después
  de ponerla (como cuando el programa elige otra variable): la columna se queda en 67 px y la
  línea de la casilla tiene 48 px para «-123456.75 kPa», que pide 79.
- Una columna `Stretch` con «Factor of safety (critical)»: 89 px para 134.
- 19 columnas de «-422.44» con la cabecera «Force to Prevent Toppling (kN/m)» y
  `resizeColumnsToContents`: 3 895 px para 874 de números.
- Dos columnas cortas con la última estirada en una tabla de 573 px: la segunda se queda con 522.

SupraBlock ya lo ha arreglado con una pieza suya (`ogr_suprablock/gui/columns.py`) y un detector de
cortes en sus tests. Lo necesitan las tablas de InfraBlock y de OGR-CoreBlock, y lo puede necesitar
cualquier programa: entra en `ogr_ui` y se mueve, no se copia. SupraBlock no depende del cambio para
seguir; cuando llegue en una etiqueta, quita su copia.

## Usuarios / actores

- El programa que enseña tablas (OGR SupraBlock y OGR InfraBlock, por el `[gui]` de OGR-CoreBlock;
  OGR-CoreBlock en sus editores; cualquier otro que lo quiera).
- El ingeniero que lee esas tablas: cada número, cada cabecera y cada lista de una celda, enteros.
- Los tests de cada programa, que comprueban que sus tablas no cortan nada.

## Historias de usuario

- H1: Como ingeniero quiero leer enteros los números, las listas y las cabeceras de una tabla, para
  no confundir un valor cortado con otro.
- H2: Como ingeniero quiero que una tabla con sitio de sobra no deje columnas vacías ni corte otras,
  y que una ventana de una tabla se abra con la tabla a la vista.
- H3: Como programa quiero dar a una tabla su ajuste con una línea, y elegir qué columnas se quedan
  con lo que sobra y si la cabecera puede ir en dos líneas.
- H4: Como test de un programa quiero saber qué corta una tabla, medido con Qt y no con el código
  que la ajusta.

## Requisitos funcionales (EARS)

**El ancho de cada columna**

- **RF-1** (ubicuo): EL SISTEMA dará una función con la que el programa ajusta las columnas de una
  tabla (`QTableView` o `QTableWidget`) desde ese momento, con una sola llamada.
- **RF-2** (ubicuo): EL SISTEMA dará a cada columna visible el ancho de su contenido y de su
  cabecera, el mayor de los dos, y nunca menos que el mínimo de sección de la cabecera.
- **RF-3** (ubicuo): EL SISTEMA medirá el contenido de una columna con el delegado de la tabla, en
  cada fila hasta 500. Con más filas, en 500 repartidas por la tabla, la última y las que el modelo
  nombre en `widest_rows()`, si lo tiene.
- **RF-4** (ubicuo): EL SISTEMA medirá una casilla puesta en una celda por lo que enseña, más lo que
  el estilo deja alrededor del texto de la celda: una lista, su entrada más larga (con su icono); una
  casilla numérica, el texto de su línea más su marco y sus flechas; un rótulo, su texto; otra
  casilla, lo que pide.
- **RF-5** (opcional): DONDE el programa dé el ancho de la casilla de una columna antes de que tenga
  filas, EL SISTEMA no dará a esa columna menos que ese ancho.

**El sitio que sobra o que falta**

- **RF-6** (estado): MIENTRAS la tabla tenga más sitio que la suma de sus columnas, EL SISTEMA
  repartirá lo que sobra a partes iguales entre las columnas que el programa nombre (todas, si no
  nombra ninguna; ninguna, si nombra una lista vacía).
- **RF-7** (no deseado): SI la tabla tiene menos sitio que la suma de sus columnas, ENTONCES EL
  SISTEMA conservará el ancho de cada columna y la tabla se desplazará; no recortará ninguna.

**Cuándo vuelve a medir**

- **RF-8** (evento): CUANDO cambien las filas, las columnas, los datos o las cabeceras del modelo, o
  la tabla reciba otro modelo, EL SISTEMA volverá a medir, una vez, al volver al bucle de eventos.
- **RF-9** (evento): CUANDO se ponga o se quite una casilla de una celda, o una casilla de una celda
  cambie lo que enseña (su entrada elegida o sus entradas, el texto de su línea aunque se escriba con
  las señales bloqueadas, el texto de un rótulo), EL SISTEMA volverá a medir.
- **RF-10** (evento): CUANDO cambien la letra, el estilo o el idioma de la tabla, o su tamaño, EL
  SISTEMA volverá a medir o a repartir.
- **RF-11** (evento): CUANDO el usuario arrastre el borde de una columna, EL SISTEMA conservará el
  ancho que le dio hasta que cambien las columnas de la tabla (otras cabeceras o otro número).

**La cabecera**

- **RF-12** (opcional): DONDE la cabecera pueda ir en dos líneas (de partida, sí), SI la cabecera de
  una columna es más ancha que su contenido y tiene espacios, ENTONCES EL SISTEMA la pintará en dos
  líneas, partida por el espacio que deja las dos más parecidas de ancho, y el alto de la cabecera
  será el de las dos líneas.
- **RF-13** (ubicuo): EL SISTEMA no cambiará el texto de la cabecera en el modelo: el salto solo se
  pinta y se mide.
- **RF-14** (no deseado): SI la cabecera de una columna no cabe en su ancho (una columna estrechada a
  mano), ENTONCES EL SISTEMA cortará con «…» cada una de sus líneas y su ayuda emergente dará la
  cabecera entera, salvo que el modelo dé una ayuda propia.
- **RF-15** (no deseado): SI la tabla tiene una cabecera de una clase propia del programa, ENTONCES
  EL SISTEMA la conservará, con la cabecera en una línea.

**La ventana de una tabla y las listas**

- **RF-16** (opcional): DONDE el programa lo pida, EL SISTEMA hará que la tabla pida como tamaño el
  de su contenido, y dará una función que abre una ventana a ese tamaño, nunca menor que un mínimo,
  dentro de la pantalla y centrada en la ventana de la que sale.
- **RF-17** (ubicuo): EL SISTEMA dará una función con la que una lista (`QListView` o `QListWidget`)
  es tan ancha como su entrada más larga y da cada entrada entera en su ayuda emergente.

**El detector de los tests**

- **RF-18** (ubicuo): EL SISTEMA dará a los tests de cada programa una función que dice lo que una
  tabla o una lista no enseña entero: una cabecera (cada una de sus líneas) o su alto, una celda (lo
  que pide su delegado), una lista, una casilla numérica o un rótulo de una celda, una entrada de una
  lista. Lo mide con las piezas de Qt, no con el ajuste.
- **RF-19** (ubicuo): EL SISTEMA dará a los tests una manera de medir con la letra de la interfaz
  de Windows sin pantalla, donde Qt no tiene letras, y de dejar la letra como estaba después.

## Requisitos no funcionales

- **Rendimiento**: ajustar una tabla de 100 000 filas y 10 columnas tarda menos de 400 ms (D-5).
- **Plataformas**: Linux, Windows y macOS, en la CI.
- **Idiomas**: la pieza no tiene textos suyos. Las cabeceras y las celdas las da y las traduce el
  programa; «…» es un signo.
- **Temas**: claro y oscuro; mide con la hoja de estilo de cada uno.
- **Capas**: sin el núcleo ni ningún programa.
- **Memoria**: la pieza vive como hija de la tabla y no guarda una referencia de Python a ella
  (como `dialog_size`), así que se va con la tabla.

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-1**: se pone con una llamada sobre la tabla del programa, que sigue siendo suya; el modelo, la
  cabecera del modelo y la ordenación no cambian (RF-1, RF-13, RF-15).
- **D-2**: no tiene colores propios; la cabecera la pinta la hoja del tema (RF-12).
- **D-6**: no tiene textos propios; el idioma lo cambia el programa, y la tabla se vuelve a medir
  (RF-10).
- **D-10**: los anchos salen de la letra de la tabla y del estilo, así que crecen con la letra
  grande del sistema; nada se corta (RF-2, RF-4, RF-7, RF-14).
- La decisión de la suite «lo que no cabe se corta con «…» y se lee entero en su ayuda» (D325, D355)
  llega a las cabeceras (RF-14) y a las listas (RF-17).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [ ] No importa el núcleo ni ningún programa; lo que es de un programa llega como argumento.
- [ ] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; ningún texto queda fuera del
      censo (`testing/texts`) sin una excepción con su porqué.
- [ ] Sus colores salen de `theme_color()`; probada en los dos temas.
- [ ] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).

**Tabla, lista**
- [ ] Lo que no cabe se corta con «…» y se puede leer entero.
- [ ] Una ventana no cambia de tamaño mientras se usa (la tabla se desplaza).

**Y siempre**
- [ ] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.3). Nada de lo que hay cambia. La pieza es nueva, y un
programa que no la usa no nota nada.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la etiqueta que la traiga, y puede
  ajustar con ella las tablas de sus editores (`ogr_coreblock/ui/editors/`: `bolts.py`,
  `orientations.py`, `standards.py`).
- **OGR SupraBlock**: con la etiqueta siguiente de OGR-CoreBlock, cambia
  `ogr_suprablock.gui.columns` por `ogr_ui.columns` y su detector de `tests/_columns.py` por
  `ogr_ui.testing.columns`, y quita las dos copias.
- **OGR InfraBlock**: lo mismo con sus tablas (`ogr_infrablock/gui/`: `automation_dialog.py`,
  `coordinate_table.py`, `statistics_dialog.py` y las demás).
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada. Lo pueden usar en cualquier tabla.

## Casos límite

- Una tabla sin modelo, o sin filas: las columnas miden su cabecera (o el ancho de RF-5).
- Una columna oculta: no se mide ni se toca; se conserva oculta al cambiar la cabecera.
- Una cabecera sin espacios más ancha que su contenido: va en una línea y la columna toma su ancho.
- Una cabecera de una línea que no cabe en una columna estrechada a mano: «…» y su ayuda, entera.
- Una cabecera vacía o una tabla con la cabecera oculta: se mide el contenido; la cabecera sigue
  oculta.
- 100 000 filas: se mide la muestra de RF-3; una fila larga que el modelo no nombra puede quedar
  cortada (es lo que `widest_rows()` evita).
- La tabla se destruye con su ajuste pendiente: no pasa nada.
- `fit_columns` dos veces sobre la misma tabla: devuelve el mismo ajuste, sin cambiar sus opciones.
- La tabla con la ordenación activa: la cabecera nueva conserva el indicador y la ordenación.
- Una ventana de una tabla más ancha que la pantalla: se abre al ancho de la pantalla y la tabla se
  desplaza.

## Fuera de alcance

- El alto de las filas y la cabecera vertical.
- `QTreeView` y otras vistas con cabecera: la función acepta tablas.
- Cabeceras de más de dos líneas, o partidas por otra cosa que un espacio.
- Que la pieza se ponga sola en todas las tablas de un programa: cada programa la llama en las
  suyas (SupraBlock tiene un censo en sus tests que lo comprueba).
- Cambiar el ancho que da Qt a una tabla que no la usa.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- Cada defecto de «Contexto» tiene su control: el mismo caso con el modo de Qt corta, y con la
  pieza no.
- La lista de diseño marcada.
- El changelog de la 0.2.3 dice qué se encontró (las cifras de arriba) y qué tiene que cambiar cada
  programa; `docs/consumidores.md` al día.

## Validación

(Se escribe al validar.)

## Dudas abiertas

Ninguna. Lo que la petición dejaba abierto («conviene que la cabecera de dos líneas y el reparto
sean opcionales») está en RF-6 y RF-12.
