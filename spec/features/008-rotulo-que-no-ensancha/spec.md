# Spec 008 — Un rótulo de la barra que no ensancha la ventana

> Estado: aprobada (2026-12-14).

## Contexto y objetivo

`ElidingStatusBar` corta con «…» su mensaje temporal, pero no lo que un programa pone a la derecha
de la barra como permanente. Un rótulo corriente pide su texto entero como ancho mínimo, y la suma
de los permanentes es el ancho mínimo de la ventana. Lo avisa la sesión de OGR SupraBlock el
2026-12-14 (`Block/Promps/2026_12_14_suprablock_avisa_ogr_gui_y_coreblock_barra_que_ensancha_y_procesos_huerfanos.md`,
defecto R01-36 de su revisión 01, el más grave: el programa se cerraba solo y perdía el trabajo).
Su barra juntaba los avisos del vuelco, uno por muestra de un análisis probabilista. Con 10 000
muestras la ventana pedía 2 247 240 px de ancho. Windows no pudo crear la superficie
(`CreateDIBSection failed`) y el proceso abortó (0xC0000409). Con cinco juntas, sin probabilista,
ya pedía 3 084 px. Pasa lo mismo con cualquier rótulo largo: el nombre de un filtro, las ayudas de
datos en «Máximo», un FS con su nota.

El defecto se ha reproducido en `ogr_ui` (2026-12-14, sin pantalla). Una ventana con
`ElidingStatusBar` y un rótulo permanente pide de ancho mínimo 230 px con 10 caracteres, 12 062 px
con 1 000 y 1 200 158 px con 100 000. Si solo se fija el ancho mínimo del rótulo, como hace
SupraBlock, el mínimo de la ventana se queda en 66 px, pero su tamaño preferido sigue en 524 311 px
con 10 000 avisos. Eso agranda la ventana por otro camino: cuando se ajusta a su contenido.

SupraBlock ya lo ha arreglado con un rótulo suyo. Lo necesita también OGR InfraBlock, que tiene la
misma barra, y lo puede necesitar cualquier programa: entra en `ogr_ui` y se mueve, no se copia.
SupraBlock no depende del cambio para seguir. Cuando llegue en una etiqueta, quita su copia.

## Usuarios / actores

- El programa que pone en la barra de estado un rótulo cuyo texto puede crecer sin límite (OGR
  SupraBlock y OGR InfraBlock, por el `[gui]` de OGR-CoreBlock; cualquier otro que lo quiera).
- El ingeniero que usa ese programa: ve el principio del texto, puede leerlo entero, y la ventana
  no se ensancha ni se cae por un texto largo.

## Historias de usuario

- H1: Como ingeniero quiero que un texto largo de la barra no ensanche la ventana ni la cierre, para
  no perder el trabajo.
- H2: Como ingeniero quiero leer entero lo que la barra enseña cortado, para no perder el aviso.
- H3: Como programa quiero un rótulo que se usa como uno corriente, para cambiar el mío por este
  sin rehacer cómo le doy el texto, el color o la ayuda.

## Requisitos funcionales (EARS)

- **RF-1** (ubicuo): EL SISTEMA dará un rótulo de una línea que el programa usa como uno
  corriente: le da un texto, lo cambia, lo lee, le pone una ayuda emergente y un estilo.
- **RF-2** (ubicuo): EL SISTEMA hará que el ancho mínimo del rótulo sea el de 6 caracteres medios
  de su letra, sea cual sea su texto.
- **RF-3** (ubicuo): EL SISTEMA hará que el ancho preferido del rótulo sea el de su texto entero,
  hasta un máximo de 60 caracteres medios de su letra.
- **RF-4** (ubicuo): EL SISTEMA hará que el alto del rótulo sea el de una línea de su letra, sea
  cual sea su texto.
- **RF-5** (evento): CUANDO el programa cambie el texto del rótulo, EL SISTEMA no cambiará el ancho
  mínimo ni el tamaño de la ventana que lo contiene.
- **RF-6** (no deseado): SI el texto no cabe en el ancho que tiene el rótulo, ENTONCES EL SISTEMA
  enseñará todo lo que quepa desde el principio, terminado en «…».
- **RF-7** (evento): CUANDO cambien el texto, el ancho o la letra del rótulo, EL SISTEMA volverá a
  cortar el texto con lo que haya entonces, y lo enseñará entero si ya cabe.
- **RF-8** (estado): MIENTRAS el texto se vea cortado, la ayuda emergente del rótulo dará el texto
  entero y, debajo, la ayuda que le haya puesto el programa, si le puso alguna.
- **RF-9** (estado): MIENTRAS el texto se vea entero, la ayuda emergente del rótulo será la que le
  haya puesto el programa, o ninguna.
- **RF-10** (evento): CUANDO el programa lea el texto del rótulo, EL SISTEMA le devolverá
  exactamente el que le dio, con sus marcas y sus saltos de línea, se vea cortado o no.
- **RF-11** (no deseado): SI el texto tiene saltos de línea, ENTONCES EL SISTEMA lo enseñará en una
  sola línea, con « · » en el lugar de cada salto. La ayuda emergente conserva los saltos.
- **RF-12** (no deseado): SI el texto tiene marcas de formato (como `<b>FS 1.05</b>`), ENTONCES EL
  SISTEMA enseñará el texto sin ellas («FS 1.05»), en el rótulo y en la ayuda emergente. Un texto
  tiene marcas cuando un rótulo corriente lo pintaría con formato.
- **RF-13** (ubicuo): EL SISTEMA pintará el rótulo con el color y la letra que le den el tema y su
  hoja de estilo, igual que a un rótulo corriente. Por ejemplo, un aviso en el color `warning` sigue
  en ese color.
- **RF-14** (ubicuo): EL SISTEMA dará al rótulo como nombre accesible su texto entero sin marcas,
  salvo que el programa le dé otro.
- **RF-15** (no deseado): SI el texto entero de la ayuda emergente de RF-8 tiene más de 20 líneas
  o una línea más ancha que la pantalla, ENTONCES EL SISTEMA dará en ella sus primeras 20 líneas,
  cada una cortada con «…» al ancho de la pantalla en la que está el rótulo, y, si quedan más, una
  línea más con «…»; debajo, la ayuda del programa, entera.

## Requisitos no funcionales

- **Rendimiento**: con un texto de 1 000 000 de caracteres, darlo al rótulo y que se pinte cortado
  tarda menos de 400 ms (D-5, el umbral de Doherty). SupraBlock llegó a unos 300 000.
- **Plataformas**: Linux, Windows y macOS, en la CI.
- **Idiomas**: el rótulo no tiene textos suyos. El texto lo da y lo traduce el programa; «…» y « · »
  son signos, no textos.
- **Temas**: claro y oscuro, sin colores propios.
- **Capas**: sin el núcleo ni ningún programa.

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-1**: se usa como un rótulo corriente, con el mismo texto, ayuda y estilo (RF-1, RF-10,
  RF-13).
- **D-2**: no tiene color propio; lo pintan el tema y la hoja de estilo (RF-13).
- **D-6**: el texto es del programa, que lo traduce; el rótulo no añade ninguno.
- **D-10**: los anchos se miden en caracteres de su letra, así que crecen con la letra grande del
  sistema (RF-2, RF-3, RF-7); el lector de pantalla lee el texto entero (RF-14).
- La decisión de la suite «la barra de estado corta con «…» lo que no cabe y lo da entero en su
  *tooltip*» (D325, D355), que hoy cumple solo el mensaje, llega a lo permanente (RF-6, RF-8).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [ ] No importa el núcleo ni ningún programa; lo que es de un programa llega como argumento.
- [ ] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; ningún texto queda fuera del
      censo (`testing/texts`) sin una excepción con su porqué.
- [ ] Sus colores salen de `theme_color()`; probada en los dos temas.
- [ ] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).

**Barra de estado, leyenda, gráfico**
- [ ] El color nunca va solo; la leyenda lleva números, unidad y lo que representa.
- [ ] Lo que no cabe se corta con «…» y se puede leer entero.
- [ ] Un gráfico informativo es no modal.

**Y siempre**
- [ ] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.2). Nada de lo que hay cambia. La pieza es nueva, y un
programa que no la usa no nota nada.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la etiqueta que la traiga.
- **OGR SupraBlock**: con la etiqueta siguiente de OGR-CoreBlock, cambia su `StatusLabel` por el
  rótulo de `ogr_ui` y quita su copia. `NotesLabel` («N avisos», pulsable) se queda en SupraBlock;
  puede apoyarse en el rótulo de `ogr_ui`.
- **OGR InfraBlock**: lo mismo con los rótulos de su barra que crecen
  (`ogr_infrablock/gui/main_window.py`).
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada. Lo pueden usar en cualquier rótulo de su barra cuyo
  texto crezca.

## Casos límite

- Texto vacío: no enseña nada, no tiene ayuda emergente propia y mide lo mismo de mínimo.
- Un texto que cabe justo: se ve entero, sin «…» y sin el texto en la ayuda.
- La barra le deja menos de 6 caracteres (otro permanente más ancho, una ventana estrecha): enseña
  lo que quepa con «…»; si no cabe ni eso, solo «…».
- Un texto que es solo marcas (`<b></b>`): se trata como vacío.
- Un texto con «<» que no es formato («a < b»): se ve tal cual (RF-12: un rótulo corriente tampoco
  lo pinta con formato).
- Saltos seguidos o al final («a\n\nb\n»): un solo « · » por cada tanda de saltos dentro del texto,
  y ninguno al principio ni al final («a · b»).
- El programa cambia su ayuda emergente mientras el texto se ve cortado: la ayuda pasa a ser el
  texto entero y, debajo, la nueva.
- Cambia el tema o el tamaño de letra: el mínimo, el preferido y el corte se recalculan (RF-7).
- El rótulo, puesto como permanente en `ElidingStatusBar`: el mensaje temporal sigue cortándose
  donde empieza el rótulo.
- Un texto de 1 000 000 de caracteres: dentro del tiempo de los requisitos no funcionales; su
  ayuda emergente, con el límite de RF-15.
- Un texto de 20 líneas justas, cada una más estrecha que la pantalla: la ayuda lo da entero, sin
  la línea «…».

## Fuera de alcance

- `NotesLabel` y su «N avisos» pulsable: se queda en SupraBlock. Si InfraBlock lo necesita igual,
  se mueve aquí en otra spec.
- Que `ElidingStatusBar` limite el ancho de todo lo que se le añade como permanente: cambiaría cómo
  se dimensiona lo que ya está en la barra de cada programa.
- Cambiar los rótulos que la barra ya trae (SNAP, GRID, ORTHO, OSNAP, las coordenadas, «Enter X,Y:»,
  `StatusIndicators` de la leyenda): sus textos son cortos y fijos.
- Formato dentro del rótulo (negrita, colores por palabras), enlaces, varias líneas, texto
  seleccionable.
- Los procesos de cálculo que sobreviven a un programa que termina de golpe (punto 2 del mismo
  aviso): son de OGR-CoreBlock; `ogr_ui` no lanza procesos.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- Un test en el que un texto de 1 000 000 de caracteres no cambia el ancho mínimo de la ventana ni
  su tamaño preferido.
- La lista de diseño marcada.
- El changelog de la 0.2.2 dice qué se encontró (las cifras de arriba) y qué tiene que cambiar cada
  programa; `docs/consumidores.md` al día.

## Dudas abiertas

Ninguna. La que quedaba la resolvió la propietaria el 2026-12-14: con un texto enorme (los 10 000
avisos de SupraBlock), la ayuda emergente con el texto entero ocupaba más que la pantalla; se limita
a 20 líneas y al ancho de la pantalla (RF-15). Quien tenga textos así ofrece otro sitio donde
leerlos enteros, como el «N avisos» pulsable de SupraBlock, y `text()` los sigue dando enteros
(RF-10).
