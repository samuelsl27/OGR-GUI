# Plan 007 — El buscador de órdenes

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código

- **`ogr_ui.testing.menus.menu_actions(window)`** recorre la barra de menús real, submenús
  incluidos, en el orden de los menús, sin separadores ni entradas que abren un submenú. Es el
  árbol que pide RF-6; no dice la ruta ni mira la visibilidad, así que el buscador hace su propio
  recorrido con las mismas reglas y un test compara los dos.
- **Los menús que se rellenan al desplegarse**: FEM2D (`recent_menu.aboutToShow` → `fill_recent`),
  SupraBlock e InfraBlock (`_fill_recent`, `_fill_window_menu`) y Slip2D (`_rebuild_window_menu`).
  Todos borran y vuelven a añadir sus acciones; ninguno usa `aboutToHide`. Emitir `aboutToShow`
  sin desplegar el menú hace lo mismo que desplegarlo (RF-5).
- **`ogr_ui.i18n`** guarda un diccionario por idioma, `{inglés: traducción}`, y no da el camino de
  vuelta. Las traducciones de menú llevan su `&` (`"&File"` → `"&Archivo"`), igual que el texto de
  la acción, así que el camino de vuelta se busca con el texto tal cual (RF-9).
- **`disabled_reasons.gate`** deja el motivo en el *status tip* de la acción mientras está
  deshabilitada, y lo vacía al habilitarla. Es lo que el buscador lee (RF-12).
- **Los temas** dan estilo a `QLineEdit` y a `QListView` en las dos hojas, y el oscuro cambia la
  paleta: una lista y un campo de Qt ya se leen en los dos. Lo que el buscador pinte a mano (la
  ruta, el atajo, el motivo) sale de `theme_color()`.
- **El icono**: no hay clave de búsqueda en el catálogo (solo `zoom_in` y `zoom_out`, con la lupa
  con signo). Se añade `find_command`, `fa6s.magnifying-glass`, que ya cubre la atribución de
  `THIRD_PARTY.md`.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Un módulo nuevo, `ogr_ui/command_search.py`. `install(window)` crea el buscador como hijo de la ventana y devuelve el objeto `CommandSearch`; su atributo `action` es la `QAction` «Find Command...», con Ctrl+K, el icono `find_command` y su *status tip*, añadida a la ventana con `addAction` | Que el programa cree la acción y conecte una función: cada programa escribiría el atajo, el texto y el icono a su manera (D-1, «lo mismo se llama igual») | RF-1, RF-4 |
| El atajo, en la acción, con el contexto de ventana (`Qt.WindowShortcut`) y la acción añadida a la propia ventana: responde con el foco en cualquier widget de la ventana, esté o no la acción en un menú visible, y vuelve a responder en cuanto la ventana vuelve a ser la activa al cerrarse un diálogo | Un `QShortcut` aparte: si el programa pone además la acción en un menú, habría dos atajos iguales y Qt no ejecutaría ninguno. El contexto de aplicación: abriría el buscador desde un diálogo de la ventana | RF-2, RF-3 |
| El buscador es un marco con la marca de ventana emergente de Qt (`Qt.Popup`): un campo de texto y una lista debajo. Una emergente se queda con el teclado mientras está abierta (los atajos de la ventana no se disparan y el Escape no llega a ella), Qt la cierra al hacer clic fuera, y no es modal | Un widget superpuesto dentro de la ventana: habría que filtrar a mano el teclado y los clics de toda la ventana. Un `QDialog`: sería un diálogo, con su barra de título | RF-18, RF-19, RF-25 |
| Al abrirse se guarda el widget que tenía el foco; al cerrarse sin ejecutar, se le devuelve si sigue vivo y visible, y si no, a la ventana | Dejar que Qt decida: con una emergente, el foco vuelve a la ventana activa, no siempre al widget de antes | RF-20 |
| El campo de texto recibe todo el teclado; un filtro de eventos manda las flechas, Re Pág y Av Pág a la lista, Intro a ejecutar, Escape a cerrar, y Ctrl+K a seleccionar lo escrito (con la emergente abierta, el atajo de la ventana no se dispara) | Dar el foco a la lista: el cursor saldría del campo y lo que se escribe no iría a él | RF-11, RF-15, RF-17, RF-18, RF-21 |
| La acción elegida se ejecuta con `trigger()` en el ciclo siguiente del bucle de eventos (`QTimer.singleShot(0, …)`), después de cerrar el buscador; antes de ejecutarla se comprueba que sigue viva y habilitada | Ejecutarla dentro del evento de tecla: un diálogo que abra la acción quedaría dentro del evento de la emergente que se está cerrando, y el foco no volvería bien a la ventana al cerrarlo (B7) | RF-15, casos límite |
| La lectura, en dos funciones sin ventana a la vista: `entries(window, exclude=())` devuelve una lista de `CommandEntry` (la acción, el nombre, los nombres ingleses, la ruta, el atajo, si está habilitada, su motivo, si es marcable y si está marcada) y `matching(entries, text)` los que encuentra, ya ordenados. El buscador usa las dos | Que solo el widget sepa buscar: un programa no podría probar sus órdenes sin abrirlo, y la búsqueda no se probaría sin Qt | RF-5–RF-10, RF-26 |
| `entries` emite `aboutToShow` de cada menú antes de leerlo, y baja a sus submenús después (un menú puede crear submenús al rellenarse). Se salta lo invisible y un menú invisible entero; en un menú deshabilitado, sus acciones salen deshabilitadas, con el motivo del menú si no tienen uno | Leer el árbol sin rellenar: los recientes no estarían o serían viejos. Desplegar el menú de verdad: abriría ventanas emergentes | RF-5, RF-6, casos límite |
| Una acción que está en dos sitios sale una vez, en el primero. La del buscador se excluye siempre | Repetirla: dos filas que hacen lo mismo | RF-6 |
| El nombre es el texto de la acción hasta el primer tabulador, con `&x` → `x` y `&&` → `&`; la ruta, los títulos de los menús con la misma limpieza, unidos por « › »; el atajo, el de la acción en el texto nativo de la plataforma | El texto tal cual: la `&` se vería | RF-7, casos límite |
| El camino de vuelta del diccionario, en `ogr_ui.i18n.english_keys(lang=None)`: `{traducción: [claves inglesas]}` del idioma activo (vacío en inglés). `entries` lo lee una vez por apertura y busca el texto de la acción tal cual (con su `&`), y si no está, el nombre limpio | Pedir a los programas que guarden el inglés en la acción: es lo que el escrito quería evitar, y todos los programas tendrían que tocar cada acción | RF-9 |
| Para comparar, cada texto se pliega: sin `&`, en forma NFKD sin marcas diacríticas y con `casefold()`, y los espacios seguidos como uno. Lo escrito se parte en palabras; una acción coincide si alguno de sus nombres (el activo o uno inglés) contiene todas | Buscar letras sueltas en orden: fuera de alcance. Mirar cada palabra en un nombre distinto: «abrir file» encontraría cosas que no se llaman así en ningún idioma | RF-8 |
| El orden, por tres grupos, con el mejor de los nombres de la acción: 0 si el nombre plegado empieza por lo escrito plegado, 1 si lo escrito empieza en una palabra del nombre, 2 el resto; dentro de cada grupo, el orden de los menús (ordenación estable) | Un orden por puntuación: no se explica a la persona y cambia entre versiones | RF-10, RF-11 |
| La lista es una `QListWidget` con un delegado que pinta cada fila: la marca de lo marcado (✓) a la izquierda, el nombre, la ruta y el atajo a la derecha en el papel `muted`, y debajo, si está deshabilitada, su motivo; el nombre deshabilitado en el papel `disabled`. Cada texto se corta con «…» por la métrica de la fuente; el *tooltip* de la fila lo lleva entero (nombre, ruta, atajo y motivo) | Un widget por fila: crear cientos de widgets en cada apertura. El texto de la fila sin delegado: no se pueden dar dos colores ni cortar por partes | RF-7, RF-12, RF-14, RF-24 |
| El estado vacío, una etiqueta en lugar de la lista cuando no hay resultados, en el papel `muted` | Una fila falsa en la lista: se podría seleccionar y ejecutar | RF-22 |
| El tamaño: el ancho, 640 px o el de la ventana menos 32 si es menor, y nunca menos de 320; la lista, hasta 12 filas, y menos si la ventana no da para ello. Arriba, centrado sobre la ventana, bajo la barra de menús, y dentro de la pantalla disponible | Un tamaño fijo: no cabría en una ventana pequeña | RF-24 |
| Los textos se leen con `tr()` cada vez que se abre: el texto guía, el estado vacío, el motivo por defecto y los nombres accesibles. El texto de la acción se pone al instalarla, como el resto de acciones de un programa (los programas se reinician al cambiar de idioma) | Escuchar el cambio de idioma: el buscador tendría que quitarse de la lista de oyentes al cerrarse la ventana (regla 5), para nada | RF-23, NF idiomas |
| El buscador se cierra también si la aplicación deja de estar activa (`applicationStateChanged`) | Fiarlo a la emergente: en algunas plataformas una emergente sobrevive a un cambio de aplicación | RF-19 |
| Al cerrarse, y antes de ejecutar, el buscador vuelve a activar la ventana si no quedó activa otra (ni un modal, ni otra aplicación). Se encontró al probarlo: sin pantalla, una emergente cerrada deja activa una ventana oculta y el foco no vuelve | Fiarlo a la plataforma: en Windows lo hace, pero no se puede probar, y si una plataforma no lo hace Ctrl+K dejaría de responder justo después (B7) | RF-3, RF-20 |
| El sitio, con `setGeometry` y no con `move`: `move` coloca el marco, y la plataforma sin pantalla dibuja uno de 2 px también alrededor de una emergente, que la sacaba de la pantalla | `move` con el marco calculado: depende de la plataforma | RF-24 |

Lo que añadió la petición de OGR InfraBlock (cambio de la spec del 2026-12-07):

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| La tolerancia, solo por la última letra y solo en palabras de cinco letras o más; lo encontrado así va en un cuarto grupo, después de los otros tres | Raíces del español (quitar «-ar», «-o», «-ado»...): depende del idioma y del inglés no sirve. Una distancia de edición: encuentra demasiado con palabras cortas y es la búsqueda difusa que queda fuera | RF-27 |
| `tr_key` es una propiedad de Qt de la acción (`setProperty("tr_key", "Compute")`), con el nombre en `command_search.TR_KEY`. Si la tiene, es su único nombre inglés; si no, el diccionario | Una clase de acción propia de `ogr_ui`: obligaría a los programas a crear sus acciones con ella. Juntar los dos: la propiedad ya dice cuál es | RF-28 |
| El motivo, del *status tip* solo de una acción deshabilitada (ya era así desde T1); un test con el `gate` de InfraBlock lo fija | Una propiedad `reason` aparte: los dos `gate` ya dejan el motivo en el *status tip* | RF-30 |
| La ayuda de los tests, `ogr_ui/testing/commands.py`: funciones sobre la ventana del programa (`find`, `names`, `open_search`, `type_in`, `shown`, `choose`, `escape`, `press_ctrl_k`) que usan el teclado de `QTest` y dan las vueltas al bucle de eventos que el buscador necesita | Que cada programa escriba la suya: dos copias de lo mismo, y cada una se rompería por su lado al cambiar el buscador | RF-29 |

## Módulos

Dentro de `ogr_ui`, sin importar el núcleo ni ningún programa:

- `ogr_ui/command_search.py` — nuevo: `CommandEntry`, `entries`, `matching`, `fold`, `plain`,
  `TR_KEY`, `RowDelegate`, `CommandSearch`, `install`.
- `ogr_ui/testing/commands.py` — nuevo: la ayuda de los tests (RF-29).
- `ogr_ui/i18n/__init__.py` — `english_keys(lang=None)`.
- `ogr_ui/i18n/es.py` — los textos nuevos (abajo).
- `ogr_ui/resources/icons.py` — la clave `find_command`.
- `tests/test_command_search_v021.py` — nuevo.
- `docs/changelog/PENDIENTE_v0.2.1.md` (renombrado a `CHANGELOG_v0.2.1.md` en el commit de la
  versión), `docs/consumidores.md`, `roadmap.md`, `AGENTS.md` (la fila de la estructura); la
  versión a `0.2.1.dev0` y `0.2.1` al etiquetar.

Textos nuevos, con su español:

| Inglés (la clave) | Español |
|---|---|
| Find Command... | Buscar orden... |
| Find a menu command by its name and run it. | Busca una orden de los menús por su nombre y la ejecuta. |
| Type the name of a command | Escribe el nombre de una orden |
| No command matches. Try fewer letters. | Ninguna orden coincide. Prueba con menos letras. |
| Not available now. | No disponible ahora. |
| Commands | Órdenes |

## Interfaces

```text
from ogr_ui import command_search

search = command_search.install(window)            # una vez, al crear la ventana principal
view_menu.addAction(search.action)                 # «Find Command...» / «Buscar orden...», Ctrl+K
toolbar.addAction(search.action)                   # si se quiere, con su icono

# En los tests del programa, sin abrir nada:
found = command_search.matching(command_search.entries(window), "calculo")
assert found[0].action is window.actions_by_key["compute"]
assert not found[0].enabled and found[0].reason    # deshabilitada, con su motivo

# El widget, para los tests que lo quieran abrir:
search.open(); search.text_box ...; search.shown() -> [CommandEntry, ...]; search.isVisible()

# El inglés en la acción, si el programa lo tiene a mano (RF-28):
action.setProperty(command_search.TR_KEY, "Compute")

# La ayuda de los tests (RF-29):
from ogr_ui.testing import commands
commands.find(window, "calculo")            # sin abrir nada
commands.type_in(window, "calculo")         # abierto, con el teclado: lo que muestra
commands.choose(window, "Calcular")         # Intro: True si se ejecutó
commands.escape(window); commands.press_ctrl_k(widget)
```

## Compatibilidad

**Compatible** (0.2.1). Nada de lo que hay cambia de forma ni de comportamiento; un programa que no
llama a `install` no nota nada. `english_keys` es nueva. La clave de icono `find_command` es de la
suite: un programa que tuviera una propia con ese nombre la perdería al registrarla (`register` no
redefine las de la suite); ninguno de los cuatro la tiene.

## Estrategia de tests

`tests/test_command_search_v021.py`, con un `QMainWindow` del test con menús, submenús, un reciente
que se rellena al desplegarse, acciones deshabilitadas con `gate`, una marcable, una invisible y un
diálogo:

- **La lectura sin abrir nada** (RF-5–RF-10, RF-26): las entradas son las de `menu_actions` menos lo
  excluido; el reciente aparece sin desplegar el menú, y el nuevo tras cambiar la lista; nombres,
  rutas, atajos y la limpieza de `&` y del tabulador; «calculo», «CÁLCULO» y «compute» encuentran la
  misma acción en español; el orden de los tres grupos; palabras en cualquier orden.
- **El inglés** (RF-9): `english_keys` en español y en inglés, dos claves con la misma traducción,
  un nombre sin clave.
- **El buscador abierto, con el teclado de `QTest`** (RF-2, RF-3, RF-11, RF-15–RF-23): Ctrl+K desde
  un campo de la ventana y desde la ventana; tras cerrar un diálogo; Intro ejecuta una vez y cierra;
  un clic ejecuta; una deshabilitada no se ejecuta y se queda abierto; flechas y páginas; Escape no
  llega a un widget de la ventana que lo escucha; el foco vuelve; Ctrl+K con él abierto; el estado
  vacío y el texto guía, en los dos idiomas.
- **El aspecto** (RF-12–RF-14, RF-24): lo que dice cada fila (su texto, su *tooltip* entero, la
  marca) y el papel de su color en los dos temas; el tamaño dentro de una ventana de 1366×768 y
  dentro de una de 400 px de ancho.
- **Plataformas**: lo que depende de la fuente (los cortes) se mide, no se fija; la CI en las tres.
- **Rendimiento** (NF): `entries` y la apertura con 300 acciones, en menos de 400 ms.
- **Regla 5**: el idioma y el tema se restauran; las ventanas son del test y se borran.
- **Las de siempre**: el censo de textos con los seis nuevos, `test_layering_v010` y las reglas
  de los iconos.

## Riesgos

- **Que la ventana no esté activa sin pantalla**: un atajo de ventana solo se dispara en la ventana
  activa. Si la plataforma sin pantalla no la activa, el test la activa a propósito y lo dice.
- **Que un programa haga algo caro o con efectos al desplegar un menú**: emitir `aboutToShow` lo
  hace también al abrir el buscador. Ninguno de los cuatro lo hace hoy; lo dice el changelog.
- **Que la emergente se comporte distinto en macOS**: la CI corre allí; si no, se cambia la marca
  de ventana y no la spec.
