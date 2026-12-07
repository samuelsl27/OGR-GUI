# Spec 007 — El buscador de órdenes

> Estado: hecha (2026-12-07, v0.2.1). Aprobada el 2026-12-07. La propietaria aprobó la spec y que el plan, las tareas, la
> implementación y la versión sigan sin parar en cada puerta, salvo que algo choque con la spec o
> con una regla.

## Contexto y objetivo

Ningún programa de la suite tiene un buscador de órdenes: ni OGR Slip2D, ni OGR FEM2D, ni OGR Data.
Para llegar a una orden hay que saber en qué menú está. La sesión de OGR SupraBlock lo pide por
escrito el 2026-12-07 (`Block/Promps/2026_12_07_suprablock_pide_ogr_gui_buscador_de_ordenes.md`),
para la RF-28 y la RF-29 de su spec S-001 (decisión 36, aprobada por la propietaria ese día). Es
dependencia **dura** de su RF-28, y OGR InfraBlock pide lo mismo en su I-001 (RF-28).

La evidencia del escrito: en el programa de referencia de los programas de bloques, la cinta dejaba
de responder y el buscador era lo único que funcionaba (su B7: «una orden, un sitio fiable»). Lo
usarían todos los programas, no solo los de bloques, así que es una pieza de `ogr_ui` y no de
`ogr_coreblock.ui`: se mueve, no se copia.

La sesión de OGR InfraBlock se suma el mismo día con su propio escrito
(`Block/Promps/2026_12_07_infrablock_pide_ogr_gui_buscador_de_ordenes.md`, I-001, RF-28, RF-29 y
RF-34, tarea T31): la misma pieza, y lo que encontró al conectarla. La propietaria pide tratar las
dos peticiones juntas (2026-12-07). Lo que añade, y esta spec recoge (cambio de la spec, fase 7,
del mismo día):

- su `gate` deja en el *status tip* de una acción **habilitada** lo que hace (su propiedad `tip`),
  así que un *status tip* no vacío no quiere decir «deshabilitada»: el motivo se lee solo de una
  acción deshabilitada (RF-30);
- crea sus acciones desde una tabla con la clave inglesa de `tr()` y las rehace al cambiar de
  idioma sin reiniciar: el inglés puede viajar en una propiedad de la acción, `tr_key`, y el
  diccionario queda para las que no la tienen (RF-28);
- sus tests (T31) necesitan una forma pequeña y estable de abrirlo, escribir, leer lo que muestra
  y ejecutar sin ratón, mejor en `ogr_ui.testing`, que usarían los dos programas (RF-29);
- los dos escritos esperan que «calculo» encuentre «Calcular» (T31 de S-001 y de I-001): con «lo
  escrito está en el nombre» no lo encuentra, porque «calculo» no está en «calcular». Se añade una
  búsqueda que tolera la última letra de una palabra larga, después de las exactas (RF-27).

Lo que el escrito fija y la propietaria ya decidió:

- el atajo es **Ctrl+K** (propietaria, 2026-12-06): libre en OGR Slip2D y OGR FEM2D, y Ctrl+Q sigue
  siendo «Salir»;
- el texto de la entrada de menú es «Find Command...» / «Buscar orden...» (RF-28 de S-001); el menú
  en el que va lo pone cada programa;
- la etiqueta de OGR-GUI la fija solo OGR-CoreBlock, en su extra `[gui]` (propietaria,
  2026-12-06), y los programas de Block la reciben con la etiqueta siguiente de OGR-CoreBlock.

Lo que se encontró al leer los programas, y que la spec recoge:

- **Los recientes no están en el menú hasta que se despliega.** En FEM2D, SupraBlock e InfraBlock,
  «Open Recent» se rellena al desplegarse (`aboutToShow`), igual que el menú «Window» de Slip2D,
  SupraBlock e InfraBlock. Un buscador que solo leyera el árbol del menú no los vería, o vería los
  de la última vez que se desplegó.
- **El texto inglés no está en la acción.** La acción solo guarda el texto ya traducido. Pero la
  clave de `tr()` es el texto inglés, así que el diccionario activo dice qué inglés da cada texto.

## Usuarios / actores

- OGR SupraBlock y OGR InfraBlock, que lo piden (S-001, RF-28; I-001, RF-28) y lo reciben por el
  `[gui]` de OGR-CoreBlock.
- OGR-CoreBlock, que sube su fijación de `ogr-gui`.
- OGR FEM2D, OGR Slip2D y OGR Data, cuando quieran ponerlo en su ventana.
- El ingeniero que sabe cómo se llama una orden y no en qué menú está, o que trabaja con el teclado.

## Historias de usuario

- H1: Como ingeniero quiero escribir parte del nombre de una orden y ejecutarla con Intro, para no
  tener que saber en qué menú está.
- H2: Como ingeniero que usa el programa en español quiero encontrar una orden también por su nombre
  inglés, y sin escribir las tildes, para encontrarla como la recuerde.
- H3: Como ingeniero quiero ver por qué una orden no se puede usar ahora, para saber qué hacer
  antes.
- H4: Como ingeniero quiero que Ctrl+K responda siempre, esté donde esté el foco y aunque acabe de
  cerrar un diálogo, para tener un camino a las órdenes que no falla.
- H5: Como programa de la suite quiero ponerlo en mi ventana con una llamada, sin darle la lista de
  mis acciones, para que encuentre lo mismo que mis menús.

## Requisitos funcionales (EARS)

La orden que lo abre:

- **RF-1** (ubicuo): EL SISTEMA dará a los programas una forma de poner el buscador en una ventana
  principal con una llamada, que devuelve la acción «Find Command...» / «Buscar orden...», con el
  atajo Ctrl+K y su icono, para que el programa la añada al menú que elija y, si quiere, a una barra.
- **RF-2** (evento): CUANDO se pulse Ctrl+K con el foco en cualquier widget de la ventana, EL
  SISTEMA abrirá el buscador con el cursor en su campo de texto.
- **RF-3** (evento): CUANDO se cierre un diálogo de la ventana (aceptado, cancelado o con Escape) y
  se pulse Ctrl+K, EL SISTEMA abrirá el buscador.
- **RF-4** (evento): CUANDO se elija la acción desde un menú o desde una barra, EL SISTEMA abrirá el
  buscador igual que con Ctrl+K.

Lo que encuentra:

- **RF-5** (evento): CUANDO se abra el buscador, EL SISTEMA pedirá a cada menú de la barra de menús
  de la ventana, submenús incluidos, que se rellene como cuando se despliega, y leerá en ese momento
  sus acciones (las dinámicas, como los recientes, también).
- **RF-6** (ubicuo): EL SISTEMA ofrecerá las mismas acciones que `ogr_ui.testing.menus.menu_actions`
  da de esa ventana, menos las que no tienen texto, las invisibles, las que están en un menú
  invisible y la propia acción del buscador; una acción que está en dos menús, una vez.
- **RF-7** (ubicuo): EL SISTEMA mostrará de cada acción su nombre en el idioma activo, sin la marca
  `&` de su tecla de acceso, la ruta de menús por la que se llega a ella («File › Open Recent») y su
  atajo, si tiene.
- **RF-8** (evento): CUANDO se escriba en el buscador, EL SISTEMA mostrará solo las acciones cuyo
  nombre en el idioma activo o en inglés contenga cada una de las palabras escritas, en cualquier
  orden, sin distinguir mayúsculas, tildes ni la marca `&`.
- **RF-9** (ubicuo): EL SISTEMA tomará como nombre inglés de una acción el de RF-28 si lo tiene, y
  si no, la clave de `tr()` cuya traducción en el idioma activo es su nombre; una acción sin
  ninguno de los dos (el nombre de un archivo reciente) se busca por su nombre tal como se ve.
- **RF-10** (ubicuo): EL SISTEMA ordenará los resultados así: primero los nombres que empiezan por
  lo escrito, luego los que tienen una palabra que empieza por ello y luego el resto; dentro de cada
  grupo, en el orden de los menús. Sin nada escrito, todas las acciones en el orden de los menús.
- **RF-11** (ubicuo): EL SISTEMA dejará seleccionado el primer resultado cada vez que cambie la
  lista.

Lo que dice de cada una:

- **RF-12** (estado): MIENTRAS una acción esté deshabilitada, EL SISTEMA la mostrará en el buscador
  con el aspecto de lo deshabilitado y con su motivo escrito (el que le da
  `ogr_ui.disabled_reasons.gate`).
- **RF-13** (no deseado): SI una acción deshabilitada no tiene motivo, ENTONCES EL SISTEMA escribirá
  «Not available now.» / «No disponible ahora.» en su lugar.
- **RF-14** (estado): MIENTRAS una acción marcable esté marcada, EL SISTEMA lo mostrará en su fila
  con una marca, no solo con un color.

Ejecutar y cerrar:

- **RF-15** (evento): CUANDO se pulse Intro, o se haga clic en un resultado, y la acción esté
  habilitada, EL SISTEMA cerrará el buscador y después la ejecutará igual que desde su menú.
- **RF-16** (no deseado): SI la acción elegida está deshabilitada, ENTONCES EL SISTEMA no la
  ejecutará y el buscador seguirá abierto, con lo escrito y la selección.
- **RF-17** (evento): CUANDO se pulsen las flechas arriba y abajo, Re Pág o Av Pág con el cursor en
  el campo de texto, EL SISTEMA moverá la selección sin sacar el cursor del campo.
- **RF-18** (evento): CUANDO se pulse Escape, EL SISTEMA cerrará el buscador y nada más: no
  ejecutará ninguna acción y ningún widget de la ventana recibirá el Escape.
- **RF-19** (evento): CUANDO se haga clic fuera del buscador o la ventana deje de estar activa, EL
  SISTEMA lo cerrará sin ejecutar nada.
- **RF-20** (evento): CUANDO el buscador se cierre sin ejecutar nada, EL SISTEMA devolverá el foco
  al widget que lo tenía al abrirlo, si sigue existiendo y visible, y si no, a la ventana.
- **RF-21** (evento): CUANDO se pulse Ctrl+K con el buscador abierto, EL SISTEMA lo dejará abierto
  y seleccionará todo lo escrito.

Estado vacío y espacio:

- **RF-22** (no deseado): SI ninguna acción coincide con lo escrito, ENTONCES EL SISTEMA lo dirá en
  el buscador, «No command matches. Try fewer letters.» / «Ninguna orden coincide. Prueba con menos
  letras.», en lugar de una lista vacía.
- **RF-23** (ubicuo): EL SISTEMA mostrará en el campo vacío el texto guía «Type the name of a
  command» / «Escribe el nombre de una orden».
- **RF-24** (ubicuo): EL SISTEMA dibujará el buscador dentro de la ventana y de su pantalla, también
  con la ventana a 1366×768 en español; un nombre o un motivo que no cabe se corta con «…» y se lee
  entero en su *tooltip*.

Para los programas y sus tests:

- **RF-25** (ubicuo): EL SISTEMA no abrirá nada modal: abrir, escribir, elegir y cerrar el buscador
  se hace desde un test sin pantalla y sin bloquearlo.
- **RF-26** (ubicuo): EL SISTEMA dará a los programas, sin ventana a la vista, la lista de lo que el
  buscador ofrece en una ventana y lo que encuentra para un texto, para que sus tests comprueben
  sus propias órdenes.

Lo que añade la petición de OGR InfraBlock (cambio del 2026-12-07):

- **RF-27** (no deseado): SI una palabra escrita de cinco letras o más no está en el nombre,
  ENTONCES EL SISTEMA la buscará también sin su última letra («calculo» encuentra «Calcular» y
  «Cálculo»), y pondrá las acciones encontradas así después de todas las demás.
- **RF-28** (opcional): DONDE una acción tenga la propiedad `tr_key` con un texto, EL SISTEMA tomará
  ese texto, sin la marca `&`, como su nombre inglés.
- **RF-29** (ubicuo): EL SISTEMA dará a los tests de los programas, en `ogr_ui.testing`, una forma
  de abrir el buscador de una ventana, escribir en él con el teclado, leer lo que muestra (nombre,
  si está habilitada, motivo), elegir una acción por su nombre con Intro y cerrarlo con Escape, sin
  ratón y sin pantalla.
- **RF-30** (estado): MIENTRAS una acción esté habilitada, EL SISTEMA no tomará su *status tip* como
  motivo, aunque lo tenga.

## Requisitos no funcionales

- Inglés y español: los textos de la pieza pasan por `tr()` con su español (regla 2); el buscador
  lee sus textos al abrirse, en el idioma activo.
- Los dos temas: los colores salen de `theme_color()` o de la hoja de estilo, y lo deshabilitado
  se lee en los dos.
- Capas: sin el núcleo ni ningún programa (regla 10). La pieza no sabe de qué programa es la
  ventana: no recibe la lista de acciones, lee su barra de menús.
- Rendimiento: abre en menos de 400 ms con 300 acciones en los menús (Doherty, D-5), medido en la
  CI.
- Las tres plataformas de la CI.

## Diseño

- **D-1, lo conocido primero**: Ctrl+K y un campo con una lista debajo, como el buscador de órdenes
  de los editores habituales; Intro ejecuta, Escape cierra sin hacer nada, las flechas mueven la
  selección. La entrada de menú acaba en «...».
- **D-4, deshabilitado con su porqué, nunca oculto**: una orden que no se puede usar aparece, con su
  motivo, y no se ejecuta (RF-12, RF-13, RF-16).
- **D-6, el texto**: el nombre de la orden es el del menú, y el texto guía y el estado vacío son
  frases cortas en presente.
- **D-9, el color nunca va solo**: lo deshabilitado lleva su motivo escrito y lo marcado lleva una
  marca (RF-12, RF-14).
- **D-10, accesible**: todo con el teclado; el foco vuelve a donde estaba (RF-20); Ctrl+K responde
  con el foco en cualquier parte (RF-2, RF-3).
- **D-13, estado vacío**: «la búsqueda no encontró nada», con la salida para ampliarla (RF-22).
- **D-14, respeto**: no recomienda órdenes, no aprende de lo que se usa y no guarda nada.

Lista de comprobación (se marca al validar):

**Toda pieza**
- [x] No importa el núcleo ni ningún programa; lo que es de un programa llega como argumento.
- [x] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; ningún texto queda fuera del
      censo sin una excepción con su porqué.
- [x] Sus colores salen de `theme_color()` o de la hoja; probada en los dos temas.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).

**Acción y entrada de menú**
- [x] La acción del buscador la pone el programa en un menú (regla 3).
- [x] Las deshabilitadas, con su porqué, nunca ocultas.
- [x] El mismo icono y el mismo nombre en todos los programas.

**Barra de estado, leyenda, gráfico** (lo que aplica a una lista)
- [x] El color nunca va solo.
- [x] Lo que no cabe se corta con «…» y se puede leer entero.

**Color, tema o icono**
- [x] Un icono nuevo de Font Awesome Free, atribuido en `THIRD_PARTY.md`.

**Texto**
- [x] Corto, en presente, sin claves internas ni signos de exclamación.

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».

No aplica: diálogo (el buscador no es un diálogo: no tiene botones ni nada que aplicar), proceso
largo.

## Qué cambia para los programas

**Compatible** (sube el tercer número: 0.2.1). Nada de lo que hay cambia; la pieza es nueva y un
programa que no la llama no nota nada.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la etiqueta que lo traiga.
- **OGR SupraBlock y OGR InfraBlock**: con la etiqueta siguiente de OGR-CoreBlock, una llamada al
  crear la ventana, y la acción que devuelve en su menú («View» / «Ver», según S-001) y en su barra.
  Ctrl+K no puede ser el atajo de otra acción suya. Si dan a cada acción su `tr_key` (RF-28), el
  inglés no depende del diccionario. OGR InfraBlock puede quedarse con su `gate` (RF-30). Sus tests
  usan la ayuda de `ogr_ui.testing` (RF-29).
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada, hasta que quieran ponerlo.

## Casos límite

- Un menú que se rellena al desplegarse y que borra sus acciones viejas (`clear()`): las del
  buscador se leen al abrirlo (RF-5). Si el menú se rellena otra vez con el buscador abierto, la
  acción elegida que ya no existe no se ejecuta y el buscador se cierra.
- Dos acciones distintas con el mismo nombre en menús distintos («Options...» en dos menús): salen
  las dos, y la ruta las distingue (RF-7).
- Una acción en un submenú deshabilitado: aparece deshabilitada, con el motivo del submenú si ella
  no tiene uno.
- Un nombre que lleva su atajo tras un tabulador (`"Open\tCtrl+O"`): el nombre es lo de antes del
  tabulador.
- `&&` en un nombre es una `&` de verdad: se muestra una.
- La `ñ` se busca como `n`, igual que las vocales sin tilde: «ano» encuentra «Año». Se acepta: la
  búsqueda amplía, no cambia lo que se ejecuta.
- Un texto que un programa traduce con campos (`tr("Open %s") % nombre`) no tiene clave inglesa
  exacta: se encuentra por el nombre que se ve (RF-9).
- Dos claves inglesas con la misma traducción: el nombre se busca por las dos.
- Ctrl+K con un diálogo modal abierto: lo recibe el diálogo, no la ventana; el buscador no se abre
  (y el modal no se puede tapar).
- Ctrl+K ya es el atajo de una acción del programa: Qt no ejecuta ninguna de las dos. Es un error
  del programa (arriba, «Qué cambia»), no de la pieza.
- El idioma cambia con el buscador cerrado: al abrirlo, sus textos y los nombres son los del idioma
  activo.
- Una ventana sin ninguna acción en sus menús: el buscador abre y dice el estado vacío.
- Un programa que rehace su ventana al cambiar de idioma (OGR InfraBlock, RF-33 de I-001) instala
  el buscador en la ventana nueva: su acción nace en el idioma nuevo.
- «calcula» (siete letras) encuentra también «Calcular» y «Cálculo» por RF-27; una palabra de
  cuatro letras o menos no se recorta («zoom» no encuentra «Zoo»).

## Fuera de alcance

- Buscar fuera de la barra de menús: barras de herramientas, menús contextuales, el lienzo, paneles,
  o acciones que no están en un menú (la regla 3 dice que no debería haberlas).
- Buscar por la ruta del menú («Archivo» no lista todo el menú Archivo) o por el *tooltip*.
- Una búsqueda difusa (letras sueltas en orden, errores de tecleo) y ordenar por lo más usado; la
  única tolerancia es la de RF-27.
- Recordar lo último que se buscó o lo último que se ejecutó entre aperturas.
- Ventanas que no son una ventana principal con barra de menús (un diálogo).
- Ejecutar una orden con argumentos o encadenar órdenes.
- Poner el buscador en los programas: lo hace cada uno en su repositorio.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- La lista de diseño marcada, con capturas del buscador en inglés y en español y en los dos temas,
  con una acción deshabilitada y el estado vacío a la vista.
- El changelog de la versión dice qué se encontró y qué tiene que hacer cada programa que lo quiera.
- La respuesta a OGR SupraBlock y a OGR InfraBlock en sus escritos, con la versión y los nombres
  finales; el aviso a OGR-CoreBlock para que suba su `[gui]`.
- `docs/consumidores.md` y `roadmap.md` al día.

## Dudas abiertas

- Ninguna.

## Validación

2026-12-07, en la rama `dev/007-buscador-de-ordenes`. Suite entera sin filtrar: **604 casos, 604 en
verde, sin fugas**, en serie y con `--jobs 4` (Windows). Los tests son de
`tests/test_command_search_v021.py` (55 casos).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheAction.test_its_text_shortcut_icon_and_tip`, `test_in_spanish` | verde |
| RF-2 | `TestCtrlK.test_from_a_field_of_the_window` | verde |
| RF-3 | `TestCtrlK.test_after_a_dialog_is_closed` (aceptado, cancelado y con Escape); `TestTheHelperForTests.test_the_t31_of_the_block_programs` | verde |
| RF-4 | `TestTheAction.test_chosen_from_its_menu_it_opens` | verde |
| RF-5 | `TestWhatTheSearchReads.test_the_recent_files_without_dropping_the_menu_down` | verde |
| RF-6 | `TestWhatTheSearchReads.test_the_menu_walk_less_what_cannot_be_seen`, `test_an_excluded_action_is_left_out`; `TestTheAction.test_it_is_not_one_of_the_commands_it_finds` | verde |
| RF-7 | `TestWhatTheSearchReads.test_name_path_and_shortcut`; `TestFold` | verde |
| RF-8 | `TestWhatItFinds.test_in_spanish_without_accents_or_case_and_in_english`, `test_a_word_must_be_in_one_name_not_spread_over_two`, `test_the_access_key_does_not_get_in_the_way`, `test_nothing_matches` | verde |
| RF-9 | `TestTheEnglishOfATranslation`; `TestWhatTheSearchReads.test_in_spanish_with_its_english_names`; `TestWhatItFinds.test_by_an_english_key_with_the_same_translation` | verde |
| RF-10 | `TestWhatItFinds.test_the_order_start_then_a_word_then_the_rest`, `test_nothing_typed_is_everything_in_menu_order` | verde |
| RF-11 | `TestTypingAndMoving.test_the_list_follows_what_is_typed_and_the_first_is_selected` | verde |
| RF-12 | `TestWhatTheSearchReads.test_disabled_with_its_reason_and_the_reason_of_its_menu`; `TestWhatEachRowSays.test_the_reason_of_a_disabled_one_and_its_tooltip`, `test_the_colours_come_from_the_theme_in_both` | verde |
| RF-13 | `TestWhatEachRowSays.test_a_disabled_one_without_a_reason_says_so` (los dos idiomas) | verde |
| RF-14 | `TestWhatTheSearchReads.test_checkable_and_checked`; `TestWhatEachRowSays.test_the_check_mark_of_a_checked_one` | verde |
| RF-15 | `TestRunning.test_enter_runs_once_after_closing`, `test_a_click_runs_it`, `test_a_checkable_one_changes_as_from_its_menu`, `test_an_action_gone_before_it_runs_is_not_run` | verde |
| RF-16 | `TestRunning.test_a_disabled_one_does_not_run_and_the_search_stays` | verde |
| RF-17 | `TestTypingAndMoving.test_arrows_and_pages_move_the_selection_not_the_cursor` | verde |
| RF-18 | `TestClosing.test_escape_closes_only_the_search` | verde |
| RF-19 | `TestClosing.test_a_click_outside_closes_it_without_running`, `test_the_application_going_inactive_closes_it` | verde |
| RF-20 | `TestClosing.test_escape_closes_only_the_search`, `test_the_focus_goes_to_the_window_if_its_widget_is_gone` | verde |
| RF-21 | `TestCtrlK.test_again_with_it_open_selects_what_is_typed` | verde |
| RF-22 | `TestTypingAndMoving.test_the_empty_state_and_the_hint_in_both_languages` | verde |
| RF-23 | `TestTypingAndMoving.test_the_empty_state_and_the_hint_in_both_languages` | verde |
| RF-24 | `TestTheRoomItTakes` (sus tres casos); `TestWhatEachRowSays.test_what_does_not_fit_is_cut_and_whole_in_the_tooltip` | verde |
| RF-25 | `TestClosing.test_nothing_is_modal`; ningún test llama a `exec()` | verde |
| RF-26 | `TestWhatTheSearchReads`, `TestWhatItFinds` (sin abrir nada) | verde |
| RF-27 | `TestALooseLastLetter` | verde |
| RF-28 | `TestTheEnglishKeyOfAnAction` | verde |
| RF-29 | `TestTheHelperForTests` | verde |
| RF-30 | `TestWhatEachRowSays.test_an_enabled_one_says_no_reason_even_with_a_status_tip` | verde |
| NF rendimiento | `TestQuickEnough.test_three_hundred_actions_in_under_400_ms` | verde |

Lista de diseño: marcada arriba, mirando la pieza. Capturas sin pantalla
(`QT_QPA_FONTDIR=C:/Windows/Fonts`), en una ventana de 1366×768, en inglés y en español y en los dos
temas: la lista entera con la selección en un reciente, la búsqueda «calcul» con la acción
deshabilitada y su motivo debajo, y el estado vacío. El nombre deshabilitado se lee en gris y el
motivo va escrito (D-9); la marca ✓ de «Show Toolbar»; la ruta y el atajo en el papel `muted`.
Ningún principio falla.

Con la ventana real de OGR InfraBlock (su `_gui.program()`, contra este árbol), sin tocar ese
repositorio: en español, «calculo» da «Cálculo automático» y después «Calcular» (deshabilitada, con
su motivo); «compute», «Calcular» y «Cálculo automático»; el reciente vacío sale con su motivo; en
inglés, «compute» da «Compute» y «Auto Compute».

CI de la [PR #10](https://github.com/samuelsl27/OGR-GUI/pull/10), commit `5f662bc`: en verde en Linux y
Windows (Python 3.11, 3.12 y 3.13), en macOS (3.12) y la licencia. Antes falló en las siete
combinaciones por el control de `test_gc_guard_v010` con PySide6 6.12.1, que fallaba también en
`main` (ver el changelog); reproducido aquí con Python 3.13 y PySide6 6.12.1, donde la suite entera
queda en 604 de 604 con el control según la versión.

Las suites de los programas que fijan `ogr-gui`, contra este árbol (por delante en el `PYTHONPATH`):

- **OGR FEM2D** (`42ce52c`), con `--jobs 4`: 1616 casos, 1615 en verde. Falla
  `test_the_installed_one`, como tiene que fallar contra otro árbol (fija la v0.2.0). Una primera
  corrida dio más fallos porque la sesión de FEM2D estaba cerrando su spec 013 a la vez (de
  `3eae416` a `42ce52c` durante la corrida); su suite con su fijación, después, 1616 de 1616.
- **OGR-CoreBlock** (`5f81f42`): 900 casos, 900 en verde, sus `test_ui_*` incluidos.

