# Spec 010 — El buscador de órdenes: palabras de búsqueda y la lupa que sigue al tema

> Estado: hecha (2026-12-17, para la 0.2.4, sin etiquetar). Aprobada el 2026-12-17. La propietaria aprobó la spec y que el plan, las tareas, la implementación y la
> versión sigan sin parar en cada puerta, salvo que algo choque con la spec o con una regla.

## Contexto y objetivo

Dos avisos de los programas de bloques sobre el buscador de órdenes de la spec 007
(`ogr_ui.command_search`, 0.2.1), los dos abiertos en `Block/Promps/`:

1. **Buscar por más que el nombre.** OGR SupraBlock lo pide el 2026-12-16
   (`2026_12_16_suprablock_pide_ogr_gui_buscar_por_mas_que_el_nombre.md`, R01-19 de su revisión 01, prioridad
   media), con copia a OGR InfraBlock. El buscador compara lo escrito solo con el nombre de la acción, en el idioma
   activo y en inglés. Su orden «Juntas › Importar juntas…» lee tablas CSV y proyectos de un programa de redes
   estereográficas, y su ayuda lo dice, pero quien escribe «CSV», «stereonet» o «estereográfica» en Ctrl+K no la
   encuentra; en la revisión se tardó en descubrir que leía esos proyectos. SupraBlock pide una forma de dar a una
   acción palabras con las que encontrarla, comparadas después del nombre y sin enseñarlas en la lista. Propone dos
   caminos (una propiedad de la acción, como `tr_key`, o buscar en el *status tip* de las habilitadas) y prefiere el
   primero: el *status tip* de una deshabilitada es su motivo, y uno largo encontraría demasiado («the», «de»). Es
   blanda: SupraBlock ya cambió el nombre de la orden y no necesita nada para seguir.
2. **La lupa no sigue al tema cambiado en vivo.** OGR InfraBlock lo avisa el 2026-12-08
   (`2026_12_08_infrablock_avisa_ogr_gui_icono_del_buscador_y_tema.md`, al validar su I-001, T33). La acción del
   buscador toma su icono al crearse, con el color del tema de ese momento; si el programa cambia el tema con la
   ventana abierta (I-001 RF-33, S-001 igual), la lupa conserva el color del anterior: del claro al oscuro queda negra
   sobre la barra oscura. Medido por InfraBlock (`tests/test_i18n.py::test_the_icons_follow_a_theme_changed_live`):
   la luminosidad media de los píxeles opacos del icono de 32 × 32 sigue por debajo de 128 después de
   `apply_theme(app, "dark")`, y pasa de 128 si se crea ya en oscuro. InfraBlock lo rodea rehaciendo el icono en su
   ventana (`MainWindow.follow_theme`, una línea que quita cuando esto llegue); SupraBlock no, así que allí el fallo
   sigue vivo. Comprobado el 2026-12-17 en `main` (0.2.3): el buscador no atiende el cambio de paleta.

## Usuarios / actores

- OGR SupraBlock y OGR InfraBlock, que lo piden y lo reciben por la etiqueta de OGR-CoreBlock que fijan.
- Cualquier programa que instale el buscador (OGR FEM2D, OGR Slip2D, OGR Data, cuando lo hagan).
- El ingeniero que busca una orden por lo que hace, no por cómo se llama, y que cambia el tema sin reiniciar.

## Historias de usuario

- H1: Como ingeniero quiero encontrar «Importar juntas…» escribiendo «CSV» o «estereográfica» para no tener que saber
  cómo se llama la orden que lee ese archivo.
- H2: Como programa quiero dar a una acción sus palabras de búsqueda en inglés, como su nombre, para que el buscador
  las encuentre en los dos idiomas sin que el programa repita la lógica.
- H3: Como ingeniero quiero que la lupa del buscador se vea con el tema oscuro aunque lo haya elegido con el programa
  abierto.

## Requisitos funcionales (EARS)

**Palabras de búsqueda**

- **RF-1** (opcional): DONDE una acción tenga la propiedad `search_words` con un texto, EL SISTEMA tomará ese texto,
  en inglés, como sus palabras de búsqueda.
- **RF-2** (opcional): DONDE una acción tenga la propiedad `search_words` con una lista de textos, EL SISTEMA tomará
  cada texto de la lista, en inglés, como palabras de búsqueda de esa acción.
- **RF-3** (ubicuo): EL SISTEMA comparará lo escrito con las palabras de búsqueda en inglés y con su traducción al
  idioma activo por `tr()`, plegadas como el nombre (sin mayúsculas ni tildes, spec 007).
- **RF-4** (evento): CUANDO todas las palabras escritas estén en el nombre de una acción o en sus palabras de búsqueda,
  y no todas en el nombre, EL SISTEMA ofrecerá esa acción.
- **RF-5** (ubicuo): EL SISTEMA pondrá las acciones encontradas por RF-4 después de todas las encontradas por el
  nombre, también de las de RF-27 de la spec 007, y entre ellas en el orden de los menús.
- **RF-6** (no deseado): SI una palabra escrita de cinco letras o más no está en el nombre ni en las palabras de
  búsqueda, ENTONCES EL SISTEMA no la buscará sin su última letra entre las palabras de búsqueda.
- **RF-7** (ubicuo): EL SISTEMA no enseñará las palabras de búsqueda en la lista, ni en la ayuda de una fila, ni en
  lo que `ogr_ui.testing.commands` devuelve como nombre de una entrada.
- **RF-8** (estado): MIENTRAS una acción encontrada por RF-4 esté deshabilitada, EL SISTEMA la enseñará igual que una
  encontrada por su nombre: deshabilitada, con su motivo y sin ejecutarla (spec 007).
- **RF-9** (no deseado): SI `search_words` no es un texto ni una lista de textos, o está vacía, ENTONCES EL SISTEMA la
  ignorará y buscará esa acción solo por su nombre.
- **RF-10** (ubicuo): EL SISTEMA no buscará en el *status tip* de ninguna acción.

**La lupa y el tema**

- **RF-11** (evento): CUANDO cambie el tema de la aplicación con el buscador instalado, EL SISTEMA rehará el icono de
  la acción del buscador con el color del tema nuevo.
- **RF-12** (ubicuo): EL SISTEMA dejará la lupa, después de un cambio de tema en vivo, igual que si se hubiera creado
  ya con ese tema.

## Requisitos no funcionales

- Linux, Windows y macOS; inglés y español; temas claro y oscuro.
- Capas: sin el núcleo ni ningún programa (`test_layering_v010`).

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-1**: la acción y su menú siguen siendo del programa; la propiedad es opcional, como `tr_key` (RF-1, RF-9).
- **D-2**: la lupa toma su color del tema activo, siempre (RF-11, RF-12).
- **D-6**: las palabras no se ven; la lista enseña el nombre de la orden y su menú, como hasta ahora (RF-7).
- **D-7**: lo que se escribe encuentra más, sin cambiar el orden de lo que ya encontraba (RF-5).
- **D-10**: la lupa tiene contraste con la barra en los dos temas (RF-11).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [x] No importa el núcleo ni ningún programa; las palabras las da el programa en su acción.
- [x] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; no añade textos visibles.
- [x] Sus colores salen de `theme_color()`; probada en los dos temas y al pasar de uno a otro en vivo.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5).

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número). Una acción sin `search_words` se busca como antes, en el mismo orden.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la etiqueta que lo traiga.
- **OGR SupraBlock**: con la etiqueta siguiente de OGR-CoreBlock, da `search_words` a las órdenes cuyo nombre no dice
  todo lo que hacen («Import Joints…»: «CSV», «stereonet»), y su diccionario el español de esas palabras.
- **OGR InfraBlock**: lo mismo si quiere, y quita la línea de `MainWindow.follow_theme` que rehace la lupa.
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada.

## Casos límite

- «importar csv»: «importar» está en el nombre y «csv» en las palabras: se encuentra por RF-4, después de las que
  tienen las dos en el nombre.
- Una palabra de búsqueda que no está en el diccionario del programa: se busca en inglés en los dos idiomas (RF-3).
- La acción del buscador no está en sí misma (spec 007); sus palabras, si un programa le diera alguna, tampoco.
- Un programa que rehace sus acciones al cambiar de idioma (InfraBlock, RF-33 de I-001) les vuelve a dar sus
  palabras al crearlas; el buscador las lee cada vez que se abre.
- Cambiar de tema con el buscador abierto: la lupa del menú cambia; la lista abierta la repinta el tema.

## Fuera de alcance

- Buscar en el menú que contiene la acción (decisión de la 0.2.1, que SupraBlock no pide cambiar).
- Buscar en el *status tip* (RF-10, por lo que el aviso de SupraBlock explica).
- Rehacer en vivo los iconos de `ogr_ui` que un programa pone en sus propias acciones: son del programa, que los
  rehace al cambiar el tema. Si dos programas lo piden igual, entra como spec aparte.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- La lista de diseño marcada.
- El changelog de la versión dice qué se encontró y qué tiene que cambiar cada programa.

## Dudas abiertas

- Ninguna.

## Validación

2026-12-17, en la rama `dev/010-011-buscador-carpetas-y-ventanas` (Windows, PySide6 6.12.0 del `.venv`). La suite entera, sin filtrar y sin fugas, da **698 casos y 698 en verde**, en serie y con `--jobs 4`; la de OGR-CoreBlock (`main`, `2a3f9f6`) contra este árbol, **1250 de 1250**. Los
tests nuevos son las clases `TestSearchWords` (10 casos) y `TestTheIconFollowsTheTheme` (2) de
`tests/test_command_search_v021.py`. Con la línea que rehace la lupa quitada, los dos de la lupa fallan.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestSearchWords.test_one_text_with_several_words` | verde |
| RF-2 | `TestSearchWords.test_a_list_found_in_english_and_by_its_translation` | verde |
| RF-3 | `TestSearchWords.test_a_list_found_in_english_and_by_its_translation` (inglés, español, mayúsculas y tildes) | verde |
| RF-4 | `TestSearchWords.test_the_name_and_the_words_together` | verde |
| RF-5 | `TestSearchWords.test_after_everything_found_by_the_name`, `test_the_order_of_the_menus_among_them` | verde |
| RF-6 | `TestSearchWords.test_after_everything_found_by_the_name` («calculo» no encuentra «calcula») | verde |
| RF-7 | `TestSearchWords.test_never_shown`, `test_not_in_the_row_or_its_tooltip` | verde |
| RF-8 | `TestSearchWords.test_a_disabled_one_with_its_reason` | verde |
| RF-9 | `TestSearchWords.test_what_is_not_words_is_left_out` | verde |
| RF-10 | `TestSearchWords.test_never_the_status_tip` | verde |
| RF-11 | `TestTheIconFollowsTheTheme.test_with_the_window_shown`, `test_with_the_window_not_shown_yet` | verde |
| RF-12 | Los mismos: la imagen de la lupa es la de un icono creado en ese tema | verde |
| Compatibilidad | Los 55 casos de la 0.2.1 en el mismo archivo, sin cambios | verde |
