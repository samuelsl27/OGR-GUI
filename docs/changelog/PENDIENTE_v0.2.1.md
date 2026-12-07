# OGR GUI 0.2.1 — 2026-12-07

Un cambio compatible, la [spec 007](../../spec/features/007-buscador-de-ordenes/spec.md): **el
buscador de órdenes**. Lo pidieron el 2026-12-07 OGR SupraBlock (S-001, RF-28 y RF-29, decisión 36)
y OGR InfraBlock (I-001, RF-28, RF-29 y RF-34), cada uno con su escrito en `Block/Promps/`; la
propietaria pidió tratar los dos juntos. Ningún programa de la suite tenía uno.

## 1. Qué cambia

| Pieza | 0.2.0 | 0.2.1 |
|---|---|---|
| `ogr_ui/command_search.py` | — | nuevo: `install(window)` pone el buscador en una ventana principal y devuelve `CommandSearch`, cuyo `action` es «Find Command...» / «Buscar orden...» con Ctrl+K (`Qt.WindowShortcut`, añadida a la ventana) y el icono `find_command`. Sin widget: `entries(window, exclude=())` (lo que ofrece, `CommandEntry`) y `matching(entries, texto)` (lo que encuentra, ordenado); `fold`, `plain`, `TR_KEY` |
| `ogr_ui/testing/commands.py` | — | nuevo: el buscador con el teclado y sin pantalla para los tests de los programas: `find`, `names`, `open_search`, `type_in`, `shown`, `choose`, `escape`, `press_ctrl_k` |
| `ogr_ui.i18n.english_keys(lang=None)` | — | nueva: `{traducción: [claves inglesas]}` del idioma activo |
| `ogr_ui.resources.icons` | — | la clave `find_command` (`fa6s.magnifying-glass`, Font Awesome Free, ya atribuido en `THIRD_PARTY.md`) |
| `i18n/es.py` | — | seis textos nuevos: «Find Command...», su *tooltip*, el texto guía, el estado vacío, «Not available now.» y «Commands» (el nombre accesible de la lista) |

Lo que hace el buscador:

- **Lee la barra de menús real al abrirse**, después de pedir a cada menú, submenús incluidos, que
  se rellene como al desplegarse (`aboutToShow`): los recientes y la lista de ventanas están. Deja
  fuera lo invisible, un menú invisible entero, las acciones sin texto y la suya; una acción en dos
  menús sale una vez. Una acción de un menú deshabilitado sale deshabilitada, con el motivo del menú
  si no tiene uno.
- **Encuentra** las acciones cuyo nombre en el idioma activo o en inglés contiene cada palabra
  escrita, en cualquier orden, sin mayúsculas, tildes ni `&`. El inglés es la propiedad `tr_key` de
  la acción si la tiene, y si no, las claves de `tr()` que dan su texto. Una palabra de cinco
  letras o más se busca también sin su última letra («calculo» encuentra «Calcular»).
- **Ordena**: primero los nombres que empiezan por lo escrito, luego los que tienen una palabra que
  empieza por ello, luego el resto, y al final lo encontrado recortando una letra; en cada grupo, en
  el orden de los menús.
- **Cada fila** dice el nombre, la ruta («File › Open Recent»), el atajo y una ✓ si está marcada.
  Una deshabilitada sale en el color de lo deshabilitado y con su motivo debajo (el *status tip*,
  solo si está deshabilitada; sin él, «Not available now.»). Lo que no cabe se corta con «…» y el
  *tooltip* lo da entero.
- **Intro o un clic** cierran el buscador y después ejecutan la acción, como desde su menú; una
  deshabilitada no se ejecuta y el buscador se queda. Las flechas y las páginas mueven la
  selección sin sacar el cursor del campo. **Escape** cierra solo el buscador; un clic fuera, o la
  aplicación en segundo plano, también. El foco vuelve al widget que lo tenía.
- Es una ventana emergente, no un diálogo: no es modal y no bloquea los tests.

## 2. Qué se encontró

- **Los recientes no están en el menú hasta que se despliega.** FEM2D, SupraBlock e InfraBlock los
  ponen en `aboutToShow`, igual que la lista de «Window» de Slip2D, SupraBlock e InfraBlock. Un
  buscador que leyera solo el árbol no los vería. Por eso el buscador emite `aboutToShow` de cada
  menú antes de leerlo. **Un programa que haga algo caro o con efectos al desplegar un menú lo hará
  también al abrir el buscador**; ninguno lo hace hoy.
- **«calculo» no está en «Calcular».** Los dos escritos dan ese ejemplo para sus T31 y la spec,
  como se escribió primero, no lo encontraba. Con la petición de InfraBlock se añadió la tolerancia
  de la última letra (RF-27), y lo encontrado así va después de lo exacto.
- **Un *status tip* no quiere decir «deshabilitada».** El `gate` de InfraBlock deja en una acción
  habilitada lo que hace. El buscador lee el motivo solo de una acción deshabilitada.
- **Sin pantalla, una emergente cerrada deja activa una ventana oculta.** Ni el foco volvía al
  widget de antes, ni Ctrl+K respondía después. El buscador vuelve a activar la ventana al cerrarse
  y antes de ejecutar, si no quedó activa otra cosa. En la misma plataforma, cerrar un diálogo no
  devuelve la activación a la ventana (Windows sí lo hace), y `activateWindow()` no basta porque el
  diálogo oculto aún cuenta como activo: el test de «después de un diálogo» la pide con
  `windowHandle().requestActivate()`, que es lo que hace la plataforma, y lo dice.
- **Un test de la leyenda dependía del orden** (regla 6; se cambia el test, no la pieza).
  `test_legend_v010::test_a_short_title_takes_one_line` comparaba la altura del título con
  `QFontMetrics.height()`, la de la fuente pedida. Sin pantalla y sin fuentes, en cuanto qtawesome
  carga sus fuentes de iconos, «FS» se dibuja con otra fuente de reserva y de otra altura: en una
  corrida en serie fallaba detrás de cualquier test que construyera un icono. Hasta ahora ninguno
  iba antes; `test_command_search_v021` sí (la acción lleva su icono). Ahora compara con el mismo
  título sin límite de anchura, que es lo que quiere decir «una línea». La leyenda no cambia.
- **PySide6 6.12.1 cambió lo que mide el control de la guarda del recolector** (regla 6, no es del
  buscador; decidido por la propietaria el 2026-12-07: el control, según la versión, en esta
  versión). La CI de la PR falló en las siete combinaciones en
  `test_gc_guard_v010::test_without_it_the_worker_destroys_it`, y también fallaba ya en `main`: la
  CI instala PySide6 6.12.1, publicado después de la última CI verde (2026-11-28). Desde esa versión,
  sin la guarda, shiboken ya no destruye en el hilo del trabajador el diálogo que el recolector
  encuentra allí: lo destruye en el hilo principal, y el receptor lo oye allí directamente. Con la
  6.12.0 sigue como antes. Los tests de la guarda en sí pasan con las dos. El control dice ahora lo
  que hace cada versión. Va a la hoja de ruta: con PySide6 6.12.1, ¿hace falta todavía la guarda?
  De paso, el primer intento de arreglo (antes de reproducirlo con Python 3.13 y PySide6 6.12.1)
  quitó un ciclo entre el delegado de la lista y el buscador, y hace que cada test del buscador
  recoja sus ciclos en el hilo principal. No era la causa, pero se queda: no deja basura de Qt para
  un recolector en otro hilo.
- **`move()` coloca el marco de una emergente**, que la plataforma sin pantalla dibuja de 2 px: el
  buscador se salía de la pantalla por esos 2 px. Se coloca con `setGeometry`.

## 3. Tests

`tests/test_command_search_v021.py`, 55 casos, con una ventana del test (menús, submenús, un reciente
que se rellena al desplegarse, una acción deshabilitada con `gate`, un menú deshabilitado, una
marcable, una invisible, un menú invisible, la misma acción en dos menús, dos claves con la misma
traducción):

- **Lo que lee**: lo mismo que `ogr_ui.testing.menus.menu_actions` menos lo que no se ve; el reciente
  sin desplegar el menú; nombre, ruta, atajo, motivo, marca; `english_keys`; `tr_key`.
- **Lo que encuentra**: «calculo», «CÁLCULO», «calculation», «calc run» en español; el orden de los
  cuatro grupos; una palabra en un nombre y otra en el otro idioma no encuentran nada.
- **Abierto, con el teclado de `QTest`**: Ctrl+K desde un campo y después de cerrar un diálogo
  (aceptado, cancelado y con Escape); la acción desde su menú; flechas y páginas; Ctrl+K con él
  abierto; Escape no llega a un atajo de la ventana ni al campo; un clic fuera; la aplicación
  inactiva; el foco de vuelta.
- **Ejecutar**: con Intro, una vez y ya cerrado; con un clic; una marcable cambia; una deshabilitada
  no, y el buscador se queda; una acción borrada antes de ejecutarse no se ejecuta.
- **El aspecto**: el motivo, el de por defecto en los dos idiomas, la ✓, el corte con «…» y el
  *tooltip*; los papeles `disabled` y `muted` en los dos temas; dentro de una ventana de 1366×768 en
  español, de una de 400×300 y de la pantalla.
- **300 acciones** en menos de 400 ms.
- **La ayuda de los tests**: el T31 de S-001 y de I-001 entero, con `ogr_ui.testing.commands`.

## 4. Qué tiene que hacer un programa

Nada, si no lo quiere. Para ponerlo:

```python
from ogr_ui import command_search

search = command_search.install(window)      # al crear la ventana principal
view_menu.addAction(search.action)           # «Find Command...» / «Buscar orden...», Ctrl+K (regla 3)
toolbar.addAction(search.action)             # si se quiere, con su icono
```

- **Ctrl+K no puede ser el atajo de otra acción suya**: Qt no ejecutaría ninguna de las dos.
- **El inglés**: si el programa tiene a mano la clave de cada acción, que la ponga en la propiedad
  `tr_key` (`action.setProperty(command_search.TR_KEY, "Compute")`); si no, el buscador la saca del
  diccionario de `tr()`.
- **El motivo** de una deshabilitada es su *status tip*, como lo deja `disabled_reasons.gate` (o el
  `gate` de InfraBlock, que no hace falta cambiar).
- **Un programa que rehace la ventana al cambiar de idioma** vuelve a llamar a `install` sobre la
  ventana nueva; la acción nace en el idioma nuevo.
- **Sus tests**: `ogr_ui.testing.commands` (`find`, `type_in`, `choose`, `escape`, `press_ctrl_k`...).
  Ver su docstring.
- **OGR-CoreBlock** sube la fijación de su extra `[gui]` a `v0.2.1`; **OGR SupraBlock y OGR
  InfraBlock** lo reciben con la etiqueta siguiente de OGR-CoreBlock (decisión de la propietaria
  del 2026-12-06). **OGR FEM2D**: nada, hasta que quiera ponerlo.
