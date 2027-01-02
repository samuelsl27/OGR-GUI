# Quién usa OGR GUI

Qué programas de la suite usan este paquete, qué versión fija cada uno, qué cambios están en curso
y para quién, y cómo se pide y se adopta un cambio. Las reglas están en
[`AGENTS.md`](../AGENTS.md); esto es el estado.

Es la tabla equivalente a la de `docs/consumidores.md` de OGR-Core, aquí y no allí: `ogr-gui` no
depende del núcleo (decisión de la propietaria del 2026-11-24), así que no es un consumidor suyo
más que para su runner de tests, que entra por el extra `[test]`.

## Programas

| Programa | Repositorio | `ogr-gui` que fija | Desde | Suite entera |
|---|---|---|---|---|
| OGR FEM2D | `samuelsl27/OGR-FEM2D` | `v0.2.0` | 2026-11-28 (`7f44ad4`; antes, la `v0.1.3` desde el 2026-11-27, `41a6c5d`, y la `v0.1.0` desde el 2026-11-24, `c49831d`) | `python tests/_runner.py` |
| OGR-CoreBlock | `samuelsl27/OGR-CoreBlock` | `v0.2.11`, en su extra `[gui]` | su `v0.1.30` (`8da6bcf`, 2026-12-25; antes, la `v0.2.8` desde su `v0.1.27`, `16b8097`; la `v0.2.7` desde su `v0.1.25`, `9729b63`; la `v0.2.6` desde su `v0.1.22`, `c242135`; la `v0.2.5` desde su `v0.1.19`, `18242e7`; la `v0.2.4` desde su `v0.1.15`, `5c4c8b2`; la `v0.2.3` desde su `v0.1.13`, `47dc172`; la `v0.2.2` desde su `v0.1.9`, `2a47814`, y la `v0.2.1` desde su `v0.1.1`, `76021c7`) | `python tests/_runner.py` |
| OGR Slip2D | `samuelsl27/OGR-Slip2D` | `v0.2.12` | su `0.1.654` (`0bf3e634`, 2027-01-01) | `python tests/_runner.py --jobs 4` |
| OGR Core3D | `samuelsl27/OGR-Core3D` | `v0.2.11`, en `gui/pyproject.toml` | su `v0.1.0` (`70c5852`) | `python tests/_runner.py` |

- **La verdad es el `pyproject.toml` de cada programa**
  (`ogr-gui @ git+https://github.com/samuelsl27/OGR-GUI@vX.Y.Z`). Esta tabla la repite para que se
  vea quién se queda atrás, y se corrige aquí cuando un programa sube su fijación.
- **OGR Slip2D** lo adopta por pasos (su spec 014), del 2027-01-01 en adelante. Lo que aún no ha cambiado sigue siendo su
  original.
- **OGR Data** no lo usa: lleva una copia a mano de los temas, de `tr()` y del patrón de operaciones en
  `ogr_data/gui/`. Lo adopta cuando su sesión lo decida; nada de esto le obliga. Cuando lo fije, entra en la tabla.
- **OGR Core3D** es de los programas 3D, que lo reciben con su etiqueta: por eso OGR Slip3D no lleva fila.
- **OGR-CoreBlock** fija `ogr-gui` en su extra `[gui]` (los widgets de `ogr_coreblock.ui`), y
  **es el único de los programas de bloques que la fija**: OGR SupraBlock y OGR InfraBlock la
  reciben con la etiqueta de OGR-CoreBlock que fijan (decisión de la propietaria del 2026-12-06).
  Entró en esta tabla el 2026-12-07, con la spec 007; ya fijaba la `v0.2.0`. Subió a la `v0.2.1`
  con su `v0.1.1` (2026-12-08), a la `v0.2.2` con su `v0.1.9` (2026-12-15) y a la `v0.2.3` con su `v0.1.13`
  (2026-12-16; su `v0.1.14` sigue en ella), a la `v0.2.4` con su `v0.1.15`, a la `v0.2.5` con su `v0.1.19`
  (2026-12-19; sus `v0.1.20` y `v0.1.21` siguen en ella), a la `v0.2.6` con su `v0.1.22` (2026-12-20; sus
  `v0.1.23` y `v0.1.24` siguen en ella), a la `v0.2.7` con su `v0.1.25` (2026-12-22; su `v0.1.26` sigue en
  ella), a la `v0.2.8` con su `v0.1.27` (2026-12-23) y a la `v0.2.11` con su `v0.1.30` (2026-12-25; sus `v0.1.31` y
  `v0.1.32` siguen en ella).
  SupraBlock e InfraBlock la reciben cuando fijen esa etiqueta (comprobado el 2027-01-01 en su copia local de `main`,
  `4912d19` y `8043979`: los dos fijan la `v0.1.32`, es decir, la `v0.2.11`). La tabla decía la `v0.2.3` hasta el 2026-12-20:
  se corrigió al publicar la 0.2.6.
- **«Suite entera»** es el comando que el `AGENTS.md` del programa da para publicar, con el Python
  de su `.venv` y desde su carpeta.

## Lo que un programa hace al adoptarlo

Lo que en OGR Slip2D estaba atado al programa o al núcleo y aquí se recibe:

| Pieza | En Slip2D | Aquí |
|---|---|---|
| Enganche | `resolve(cursor, boundaries)`, con los `Boundary` y `Vertex` del núcleo | `resolve(cursor, shapes)`, con `SnapShape` (`SnapShape.polyline(puntos, cerrado)`) y `SnapPoint` |
| Tareas | el progreso y las fases de `ogr_core.progress` | `install_progress(watching, phase, phase_texts)` una vez, al arrancar |
| Diálogo de progreso | `ogr_gui/dialogs/misc_dialogs.py`, con la fase `OPTIMIZE` | `ogr_ui.dialogs.progress_dialog`, con los textos de fase del programa |
| Preferencias | funciones de módulo con `"OGR Slip2D"` dentro | `Preferences("Nombre del programa", "nombre-de-archivo")` |
| Contornos | `SCALAR_FIELDS`, `available_fields`, `ContourSettings.for_field` (el 0–6 del factor de seguridad) | `ContourField` y `RangePreset`, que da el programa al diálogo; desde la 0.1.1, `ContourField.fit_percentile` (0,98 por defecto; 1 para el rango entero), que el programa pasa también a `fit_to` cuando ajusta el rango al dibujar |
| Leyenda | título por defecto «Factor of safety» | título vacío: lo pone el programa |
| Modo de los *data tips* | `ogr_gui.data_tips.DataTipMode` | `ogr_ui.data_tip_mode.DataTipMode` (los *data tips* siguen en el programa) |
| Entrada X,Y | solo absolutos con punto decimal; la ayuda habla de la polilínea de Slip2D | desde la 0.1.3, relativos (`@dx, dy`) y polares (`@d<a`), desde el punto que el programa da con `set_point_reference`; lo que no se puede leer se queda con su motivo en la barra. Desde la 0.2.0, `x.x,x.x`: solo la coma separa y el decimal es el punto. Desde la 0.2.7, también `x.x x.x` (sin coma, el espacio separa), y lo rechazado se queda seleccionado |
| Números en pantalla | f-strings y `QDoubleSpinBox` con la configuración de la máquina | desde la 0.1.4, siempre con punto: `ogr_ui.numbers.format_number` para escribir y `ogr_ui.widgets.NumberBox` para las casillas, en las que la coma no se escribe |
| Casillas y celdas numéricas | `ogr_gui/widgets/number_box.py` | desde la 0.2.12, también `number_cell` y `cell_number`: con los mismos argumentos que las de Slip2D, y dos más para las unidades; la coma se rechaza en vez de leerse como punto. Desde la 0.2.8, las mismas piezas: `NumberBox`, `PreciseNumberBox`, `NumberCellDelegate`, `number_columns`, `keep_value` y `kept_value` en `ogr_ui.widgets`; `ask_number` en `ogr_ui.dialogs.number_prompt` (mismos argumentos y orden; no usa `QInputDialog` ni toca el idioma por defecto); `exact_text` y `read_number` en `ogr_ui.numbers` |
| Iconos | solo el catálogo | `register()` para las claves propias; una clave de la suite no se redefine |
| `tr()` | el diccionario entero del programa | el mecanismo y el español de estas piezas; desde la 0.1.2, también el de las plantillas de los mensajes con código del núcleo, que el programa ya no lleva; el programa añade el suyo con `add_translations()`, que devuelve las claves que cambió |
| Buscador de órdenes | no lo tiene | desde la 0.2.1, `command_search.install(window)` y su `action` (Ctrl+K) en un menú; `tr_key` en cada acción si se quiere; `ogr_ui.testing.commands` para sus tests |
| Columnas de tabla | `ResizeToContents`, `Stretch` y anchos a mano | desde la 0.2.3, `ogr_ui.columns.fit_columns(tabla)` (y `open_at_table_size`, `fit_list`); `ogr_ui.testing.columns.cuts` e `interface_fonts` para sus tests |
| Flechas de los campos numéricos y fila elegida | las del estilo de la plataforma (con la hoja, sin flechas en `windows11` y con un punto en `Fusion`; la fila elegida de `windows11`, casi del color de la lista) | desde la 0.2.7, `ogr_ui.themes.install_style(app)` una vez al arrancar; `remove_style(app)` en los tests que lo pongan |
| Palabras de búsqueda | — | desde la 0.2.4, `act.setProperty(command_search.SEARCH_WORDS, [...])`, en inglés, con su español en el diccionario del programa |
| Carpetas de los diálogos | `window.project.file_path`, sin documentar; la última carpeta, solo de la ventana | desde la 0.2.4, `file_folders.attach(window, preferences=…, project_path=…)`; `remember_folder` también al abrir o guardar un proyecto |
| Ventana de un proyecto nuevo | un `resize(…)` de cada programa | desde la 0.2.4, `window_places.place_project_window(window, used=…, preferences=…)` antes de enseñarla y `remember_project_window` al cerrarla |
| Reglas 2 y 3 | tests del programa | `ogr_ui.testing.texts` y `ogr_ui.testing.menus`, llamados por los tests del programa |

Lo que el runner del programa añade a su lista blanca de fugas por estas piezas: las mismas
entradas que tiene `tests/_runner.py` de este repositorio (la caché de iconos, la guarda de la
rueda, el suelo de los botones, la paleta original, el recolector, `backend_fallback` de
Matplotlib), con `ogr_ui` en lugar de `ogr_gui`.

## Cambios en curso

| Cambio | Para quién | Estado |
|---|---|---|
| Spec 002: el percentil del ajuste, por campo | OGR FEM2D | Hecha en la 0.1.1; adoptada por FEM2D con la `v0.1.3` (`41a6c5d`) |
| Spec 003: el español de los mensajes del núcleo | OGR FEM2D (y Slip2D al adoptar) | Hecha en la 0.1.2; adoptada por FEM2D con la `v0.1.3` (`41a6c5d`) |
| Spec 004: la entrada X,Y con relativos, polares y coma decimal | OGR FEM2D | Hecha en la 0.1.3; adoptada por FEM2D con la `v0.1.3` (`41a6c5d`) |
| Spec 005: los números en pantalla, siempre con punto decimal | OGR FEM2D (y OGR Data al adoptar) | Hecha en la 0.1.4; adoptada por FEM2D con la `v0.2.0` (`7f44ad4`) |
| Spec 006: en la entrada X,Y, la coma separa y el punto es el decimal | OGR FEM2D (y Slip2D y OGR Data al adoptar) | Hecha en la 0.2.0, **incompatible**; adoptada por FEM2D con la `v0.2.0` (`7f44ad4`), avisado antes de la etiqueta |
| Spec 007: el buscador de órdenes | OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); cualquier programa que lo quiera | Hecha en la 0.2.1; compatible. OGR-CoreBlock la fija en su `[gui]` desde su `v0.1.1` (`Block/Promps/2026_12_07_ogr_gui_avisa_coreblock_buscador_de_ordenes.md`); SupraBlock e InfraBlock la reciben al fijar esa etiqueta (su T31) |
| Spec 008: un rótulo de la barra que no ensancha la ventana | OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); cualquier programa que lo quiera | Hecha en la 0.2.2; compatible. Lo avisa SupraBlock (`Block/Promps/2026_12_14_suprablock_avisa_ogr_gui_y_coreblock_barra_que_ensancha_y_procesos_huerfanos.md`), que tiene su copia hasta entonces. OGR-CoreBlock sube su `[gui]` a la `v0.2.2` en su rama `gui-v0.2.2` (`fcd5ab7`, 2026-12-14; su suite, 1215 de 1215), y la publica en su `v0.1.9`, con su spec 018 (`Block/Promps/2026_12_14_ogr_gui_avisa_coreblock_rotulo_que_no_ensancha.md`). Después, SupraBlock quita su copia e InfraBlock cambia sus rótulos al fijar esa etiqueta (`docs/changelog/CHANGELOG_v0.2.2.md`, §4) |
| Spec 009: columnas de tabla que se leen enteras | OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); OGR-CoreBlock en sus editores; cualquier programa que lo quiera | Hecha en la 0.2.3; compatible. Lo pide SupraBlock (`Block/Promps/2026_12_16_suprablock_pide_ogr_gui_columnas_que_caben.md`, su R01-14), que tiene su copia hasta entonces. OGR-CoreBlock sube su `[gui]` a la `v0.2.3` (`Block/Promps/2026_12_16_ogr_gui_avisa_coreblock_columnas_que_caben.md`); después, SupraBlock quita su copia e InfraBlock lo pone en sus tablas al fijar esa etiqueta (`docs/changelog/CHANGELOG_v0.2.3.md`, §4). OGR-CoreBlock la fija desde su `v0.1.13` |
| Spec 010: el buscador encuentra por `search_words`; la lupa sigue al tema | OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); cualquier programa con el buscador | Hecha en la 0.2.4; compatible. Lo piden SupraBlock (R01-19) e InfraBlock (I-001 T33), en `Block/Promps/`. Después, SupraBlock da palabras a sus órdenes e InfraBlock quita la línea de `follow_theme` (`docs/changelog/CHANGELOG_v0.2.4.md`, §4) |
| Spec 011: la última carpeta del programa y la ventana de un proyecto nuevo | OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); cualquier programa con ventanas de proyecto | Hecha en la 0.2.4; compatible. Lo pide SupraBlock (R01-15), que tiene su copia hasta entonces; después quita su `_last_folder`, su `ProjectFile` y la parte de proyecto de su `window_places.py` (`docs/changelog/CHANGELOG_v0.2.4.md`, §4) |
| Spec 009, cambio del 2026-12-19: las fuentes de iconos no son letras para `interface_fonts()` | OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); cualquier programa cuyos tests midan con `interface_fonts()` | Hecho en la 0.2.5; compatible. Lo encontró la sesión de SupraBlock (un fallo de orden de su `test_columns` en serie). Nada que cambiar en los programas: dejan de tener ese fallo de orden al fijar la etiqueta (`docs/changelog/CHANGELOG_v0.2.5.md`, §4) |
| Specs 014 y 015: en la entrada X,Y el espacio separa, lo rechazado seleccionado y el mensaje recortado cuando cambia su sitio; las flechas de un campo numérico, la fila elegida, la pestaña activa y los rótulos apagados | OGR InfraBlock y OGR SupraBlock (por el `[gui]` de OGR-CoreBlock); cualquier programa con la barra de estado, campos numéricos, listas o pestañas | Hechas en la 0.2.7; compatibles. Las pide InfraBlock (R01-09 y R01-28), en `Block/Promps/`, que tiene su copia hasta entonces. Después, InfraBlock quita `gui/point_entry.py`, lo copiado de `gui/status_bar.py` y de `gui/theme.py`, y llama a `install_style`; SupraBlock llama a `install_style` (`docs/changelog/CHANGELOG_v0.2.7.md`, §4). OGR-CoreBlock la fija desde su `v0.1.25` (`9729b63`, 2026-12-22; `Block/Promps/_completados/coreblock/2026_12_21_ogr_gui_avisa_coreblock_v0.2.7.md`); los programas, con su aviso de la `v0.1.25` |
| Specs 012 y 013: diálogos que no cambian de tamaño; el esquema de color del tema | OGR-CoreBlock (`EditorDialog`), OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); cualquier programa que lo quiera | Hechas en la 0.2.6; compatibles. Las piden SupraBlock (R01-39 y R01-23) e InfraBlock (R01-27), en `Block/Promps/`; los dos tienen su copia hasta entonces. OGR-CoreBlock la fija desde su `v0.1.22` (`c242135`, 2026-12-20), con el editor de `EditorDialog` en `hold_buttons` (su spec 016, RF-38); después, SupraBlock e InfraBlock quitan sus `steady_dialogs.py` y SupraBlock su `theme.py` (`docs/changelog/CHANGELOG_v0.2.6.md`, §4) |
| Spec 016: la casilla numérica dice por qué rechaza, y lo que muestra es lo que vale | OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock), OGR FEM2D; OGR Slip2D, que la pide, al adoptar | Hecha en la 0.2.8; compatible, pero **se nota al teclear**: la coma se avisa, no entra la cifra que se sale del rango o de los decimales, e Intro sobre un número que no vale lo corrige sin aceptar el diálogo. OGR-CoreBlock la fija desde su `v0.1.27` (`16b8097`, 2026-12-23), sin cambios en su código; SupraBlock e InfraBlock la reciben al fijar esa etiqueta (`Block/Promps/2026_12_23_coreblock_avisa_suprablock_e_infrablock_v0.1.27.md`), y SupraBlock cambia dos tests de `test_typed_cells.py` que teclean `-3` en un campo de 0 a 360. OGR FEM2D, cuando suba: el `s` de Hoek-Brown a `PreciseNumberBox` (en `NumberBox`, con máximo 1, `4.54e-5` deja de poderse teclear) y el `getDouble` de Interpretar a `ask_number` (`docs/changelog/CHANGELOG_v0.2.8.md`, §4) |
| Spec 017: un botón de texto se ve como un botón | OGR InfraBlock, que la pide, y OGR SupraBlock (por el `[gui]` de OGR-CoreBlock); los editores de OGR-CoreBlock | Hecha en la 0.2.9; compatible, **se nota al mirar**: un `QToolButton` con texto fuera de una barra lleva borde. La pide InfraBlock (R01-11; `Block/Promps/_completados/ogr_gui/2026_12_22_infrablock_pide_ogr_gui_y_coreblock_botones_de_texto_y_fila_de_estadistica.md`). OGR-CoreBlock sube su `[gui]`; después InfraBlock quita `gui/text_buttons.py` (`docs/changelog/CHANGELOG_v0.2.9.md`, §4) |
| Spec 018: el borde de los botones y de los campos se ve | Todos los que tienen una versión de `ogr-gui`: OGR-CoreBlock, OGR SupraBlock, OGR InfraBlock y OGR FEM2D | Hecha en la 0.2.10; compatible, **se nota al mirar en todos los diálogos**: el borde pasa de 1,9:1 a 3,61 (claro) y 4,10 (oscuro), y los del botón por defecto y del foco cambian de color. La pide la propietaria. OGR-CoreBlock sube su `[gui]`; nada que cambiar en ningún programa (`docs/changelog/CHANGELOG_v0.2.10.md`, §4) |
| Spec 019: más paletas, el intervalo por su tamaño y una tabla de colores propia | OGR SupraBlock, que la pide, y OGR InfraBlock (por el `[gui]` de OGR-CoreBlock); OGR FEM2D al subir | Hecha en la 0.2.11; compatible. Lo pide SupraBlock (R02-28; `Block/Promps/2026_12_24_suprablock_pide_ogr_gui_paletas_e_intervalos.md`). OGR-CoreBlock sube su `[gui]`; FEM2D llama a `apply_interval_size()` donde pone los límites a mano (`docs/changelog/CHANGELOG_v0.2.11.md`, §4). OGR-CoreBlock la fija desde su `v0.1.30` |
| Spec 020: un campo constante, de un color, y solo los modos que se dibujan | Todos los que dibujan contornos; lo avisa OGR Slip2D (D570 y D572) | Hecha en la 0.2.12; compatible. OGR-CoreBlock sube su `[gui]`; OGR SupraBlock y OGR InfraBlock declaran en su `ContourField` los modos que la vista 3D no dibuja (`docs/changelog/CHANGELOG_v0.2.12.md`, §4). OGR FEM2D ajusta su rango por su cuenta y tiene que mirarlo |
| Spec 021: el motivo de una entrada en gris se lee entero | Todos los que llaman a `disabled_reasons.install`; lo avisa OGR Slip2D (D519) | Hecha en la 0.2.12; compatible, **se nota al dejar el ratón sobre una entrada en gris**. Nada que cambiar en ningún programa |
| Spec 022: una tabla de números aceptada sin tocarla no cambia ninguno | OGR FEM2D, OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock, que pierden cifras en alguna tabla; lo avisa OGR Slip2D (D559) | Hecha en la 0.2.12; compatible. Cada programa llena esas tablas con `number_cell` y las lee con `cell_number` (`docs/changelog/CHANGELOG_v0.2.12.md`, §2 y §4). OGR FEM2D fija la `v0.2.0` y antes tiene que subir |
| Spec 024: un rango de un clic que no aplica, en gris con su motivo | OGR Slip2D, que la pide (paso 4 de su spec 014) | Hecha en la 0.2.13; compatible. Slip2D la usa al adoptar los contornos |
| Spec 025: la leyenda sobre una esquina de la vista, y en papel | OGR Slip2D, que la pide (paso 5); OGR InfraBlock, si quiere dejar la suya | Hecha en la 0.2.13; compatible |
| Spec 026: un punto señalado en una gráfica, y un valor por nombre | OGR Slip2D, que la pide (paso 5) | Hecha en la 0.2.13; compatible |
| Spec 003, cambio del 2027-01-02: las comillas de cuatro mensajes del núcleo | OGR Slip2D, que lo pide; todos los que enseñan los avisos de importar propiedades | Hecho en la 0.2.13; compatible. Slip2D quita de su diccionario las cuatro |

## Pendiente de OGR Slip2D, para cuando lo adopte

Cambios de Slip2D en piezas con gemela aquí que **no** piden código en `ogr_ui`, sino una forma de
escribirlos al adoptarlo. Se anotan al recibirlos; se tachan cuando Slip2D fije una versión.

- **Slip2D 0.1.500 (`99b66f6`, D438), `ContourSettings.for_reported(caption)`.** La escala de
  partida del campo del factor cuando la corrida informa de un Ky o de un desplazamiento de
  Newmark. Es de dominio y no entra aquí: con `ogr_ui` 0.1.3 es un `ContourField` por magnitud,
  que el programa da al diálogo según lo que informe la corrida
  (comprobado el 2026-11-27 con `defaults()` y `fit_to(values, field.fit_percentile)`):
  - Ky: `start=ContourSettings(palette="Viridis", intervals=8, auto_range=True, decimals=4)`,
    con el `fit_percentile` de 0,98 por defecto. Oscuro en el valor bajo;
  - Newmark: lo mismo con `decimals=3, reverse=True` y `fit_percentile=1.0`. Oscuro en el valor
    alto, y el extremo no se recorta;

  (Corregido con la 0.2.0: era «Hot to cold», rojo en el extremo crítico, hasta Slip2D 0.1.506.)
  - factor: el `ContourField` del factor de siempre (0–6 en 24 bandas).

  La marca de la leyenda (`ColourScaleLegend.configure(mark=...)`) no cambia: recibe el Ky o el
  desplazamiento de la crítica en lugar del factor.
- **Slip2D 0.1.502 (`344d9ce`), `ContourSettings.fit_percentile_for(caption)`.** Arregla en Slip2D
  lo que esta sesión le avisó de su diálogo de contornos en la 0.1.500, confirmado allí en vivo
  (Newmark de su D437 en la 0.1.501: la ventana dibujaba 0–31,083 cm y el diálogo proponía
  0–17,862 al abrir, en la casilla y en *Fit*; *Restore Defaults* daba el 0–6 en 24 bandas, también
  con Ky). Ahora el diálogo recibe la magnitud de la corrida y usa su escala (`for_reported`) y su
  percentil (1,0 para Newmark, 0,98 para el resto) en los cuatro caminos; la ventana usa la misma
  regla. No pide nada aquí: en `ogr_ui` es el `fit_percentile` y el `start` del `ContourField` de
  cada magnitud (spec 002, 0.1.1), y `fit_percentile_for` desaparece al adoptarlo. El tercer
  punto del aviso, 24 intervalos al tocar la casilla del rango automático, **no se reprodujo**:
  esa línea es del botón «0 a 6», que en una corrida sísmica pasa a deshabilitarse; la lectura de
  esta sesión estaba equivocada.
- **Slip2D 0.1.503 (`fa73de8`, D442), el conmutador *Critical Probabilistic Surface* de
  Interpretar.** Su changelog dejaba la gemela aquí «sin comprobar»; comprobado el 2026-11-27,
  **no la hay**. Lo que toca es de Slip2D: `interpret_window.py`, `canvas/canvas_view.py`
  (`PROBABILISTIC_SURFACE_COLOUR`, `#f77f00`), `probabilistic.py` (`user_defined`) y dos textos
  de su `i18n`. En `ogr_ui` no hay ventana de Interpretar ni lienzo, ninguna clave de
  `ROLE_COLORS` es un color de superficie, y los dos textos no son del núcleo, así que no van a
  `core_es.py`. Lo único compartido que usa el camino es `disabled_reasons.gate`, idéntica en los
  dos repositorios y sin cambios: desmarcar una entrada que se queda gris lo hace Slip2D por su
  cuenta (`refresh_statistics_gates`), no `gate`.
- **Slip2D 0.1.506 (`c4c46df`), Viridis en todo campo que no es el factor de seguridad.** La
  propuesta D5 de OGR FEM2D, con el alcance que eligió la propietaria el 2026-11-28: los campos
  hidráulicos, el Ky y el Newmark empiezan en Viridis (`FIELD_PALETTE`), de luminosidad creciente,
  oscuros en el extremo crítico. El factor sigue en Rainbow de 24 bandas, 0–6. **Tiene gemela
  aquí**: `ContourSettings.automatic(field)`, la partida de un `ContourField` sin `start`, decía
  «Hot to cold». Desde la 0.2.0 usa `FIELD_PALETTE = "Viridis"`, como Slip2D, con un test que
  calcula la L* de CIE 1976 de cada parada. FEM2D da su propio `start` a cada campo, así que no le
  cambia nada que no elija él.
- **Slip2D 0.1.497–0.1.501, `i18n`.** Las entradas nuevas son de catálogos del motor de Slip2D
  (`method.newmark_record_missing`, `method.seismic_static_unstable*`, `stat.sens_no_range`), dos
  *tooltips* del lienzo y la nota de la página Seismic. Ninguna es de `ogr_core`, así que nada va
  a `ogr_ui/i18n/core_es.py`: se quedan en el diccionario de Slip2D, que las añade con
  `add_translations()`. Tampoco iría allí la fila «Critical surface» del informe si OGR-Core la
  saca: es un `T("...")` del informe, no un mensaje con código.
- **Slip2D 0.1.592 a 0.1.597, la casilla numérica (D507, D511).** Traída con la spec 016 (0.2.8), con tres
  diferencias que Slip2D podía querer en la suya mientras no adoptara esta (medidas el 2026-12-23 en su 0.1.597). Las dos
  primeras las arregló en su 0.1.599 (`2a62fb84`; leído el 2027-01-01):
  - ~~los decimales se comparan con una tolerancia de `1e-12 · |valor|`: con 3 decimales, `123456789.0001` entra, se ve
    `123456789.000` y vale lo escrito. Aquí la comparación es exacta~~;
  - ~~el signo se mira en el valor, y `-0` vale 0: en una casilla de rango negativo (de −0.5 a −0.01), al teclear
    `-0.02` se rechazan los ceros y queda `-.2`, que vale −0.2. Aquí el signo es el escrito~~;
  - `4.54e-5` en una `NumberBox` de 0 a 1 deja escrito `.54e-` y vale 0.54. Es así en las dos: esos campos van en
    `PreciseNumberBox`.
- **Slip2D 0.1.598 a 0.1.653, su traspaso del 2027-01-01.** Entraron en la 0.2.12 el campo constante (D570), los modos que no se
  dibujan (D572), el motivo entero (D519) y las celdas (D559): specs 020 a 022. Al adoptarlo, `has_iso_lines` y
  `no_iso_lines_reason` son el `modes_not_drawn` del `ContourField` del factor. El resto no entra hoy:
  - **`clear_layout`** (0.1.614, D523; `50faf682`): vacía un *layout* escondiendo cada widget antes de borrarlo. Mirados los
    `deleteLater` de OGR FEM2D, OGR-CoreBlock, OGR SupraBlock y OGR InfraBlock, no se ha visto ninguno que rehaga editores antes de enseñar el
    diálogo. Si uno lo necesita, entra.
  - ~~**La leyenda en una esquina** (0.1.625, su spec 012, RF-12; `b7fb77e1`)~~: entró en la 0.2.13 (spec 025), al pedirla Slip2D.
  - ~~**Gráficas** (0.1.625, su spec 012, RF-7 a RF-9; `1a5be460`)~~: entraron en la 0.2.13 (spec 026), al pedirlas Slip2D.
  - **Los datos de usuario del agua** (0.1.650 y 0.1.651, D573; `f17e79a0` y `dae5e160`): `user_field`, `USER_FIELD` y
    `UserFieldError`, de Slip2D. Evalúan con `eval` lo que el usuario teclea en la sesión: si algún día se traen, **no pueden
    leer una expresión de un archivo** sin cambiar antes el evaluador, porque quitar las funciones incorporadas no lo hace
    seguro. Al adoptar, es un `ContourField` más, con la expresión por nombre, y ese nombre no se traduce.
  - **`background`** (0.1.636, D560; `87c33624`): el archivo de resultados se escribe desde `ogr_api`. De Slip2D.
  - **`user_prefs`** (0.1.623, D529; `6f5491ac`): quién firma los proyectos nuevos. De Slip2D.
- **El censo de términos retirados de Slip2D** (`\bFoS\b` sobre los valores en castellano) tomó el
  campo `{fos:.4f}` por el término. Aquí no hay censo de términos; los que miran letras en un
  texto quitan antes los campos (`ogr_ui.testing.texts._letters` y `wordless` de
  `tests/test_core_messages_v012.py`). Si se añade uno, que haga lo mismo.

## Cómo pide un programa un cambio

El código de `ogr_ui` solo se cambia en este repositorio. La sesión de un programa que necesita
algo **no lo edita ni lo copia**: lo pide por escrito, con lo que encontró y la evidencia, y lo
lleva la propietaria a la sesión de OGR-GUI. El cambio va en una rama corta con su PR; antes de
etiquetar, la suite entera de este repositorio y la de cada programa de la tabla contra el árbol
que se etiqueta.

## Cómo sube un programa la versión que fija

En un commit suyo y a propósito; nunca fija una rama.

1. `pyproject.toml`: `ogr-gui @ git+https://github.com/samuelsl27/OGR-GUI@vX.Y.Z`.
2. Su entorno, que no se entera solo:

   ```bash
   .venv/Scripts/python -m pip install --no-deps --force-reinstall "ogr-gui @ git+https://github.com/samuelsl27/OGR-GUI@vX.Y.Z"
   ```

3. Lo que el changelog de esa versión le pida.
4. Su suite entera.
5. La fila de la tabla de arriba, que se corrige en este repositorio.
