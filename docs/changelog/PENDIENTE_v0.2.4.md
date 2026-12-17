# OGR GUI 0.2.4 — sin etiquetar (rama `dev/010-011-buscador-carpetas-y-ventanas`)

Dos cambios compatibles, los tres avisos a OGR-GUI que seguían abiertos en `Block/Promps/` el 2026-12-17
(comprobados contra la 0.2.3: ninguno estaba hecho):

- la [spec 010](../../spec/features/010-buscar-por-mas-que-el-nombre/spec.md): **palabras con las que encontrar
  una orden**, que pidió OGR SupraBlock (R01-19, `2026_12_16_suprablock_pide_ogr_gui_buscar_por_mas_que_el_nombre.md`),
  y **la lupa del buscador que sigue al tema cambiado en vivo**, que avisó OGR InfraBlock (I-001 T33,
  `2026_12_08_infrablock_avisa_ogr_gui_icono_del_buscador_y_tema.md`);
- la [spec 011](../../spec/features/011-carpeta-y-ventana-del-programa/spec.md): **la última carpeta del programa**
  y **la ventana de un proyecto nuevo**, que pidió OGR SupraBlock (R01-15,
  `2026_12_16_suprablock_pide_ogr_gui_carpeta_y_ventana_del_programa.md`), con copia a InfraBlock.

## 1. Qué cambia

| Pieza | 0.2.3 | 0.2.4 |
|---|---|---|
| `ogr_ui.command_search` | busca por el nombre, en el idioma activo y en inglés | también por `search_words`, después de todo lo que encuentra por el nombre; `CommandEntry.words`; la lupa se rehace al cambiar el tema |
| `ogr_ui.file_folders` | la carpeta de la ventana, la de `project.file_path` y Documentos | `attach(window, preferences, project_path)`; entre la del proyecto y Documentos, la última del programa (`LAST_FOLDER_KEY`, `"last_folder"`), y `remember_folder` la guarda |
| `ogr_ui.window_places` | — | nueva: `place_project_window`, `remember_project_window`, `cascaded`, `first_size`, `GEOMETRY_KEY`, `BASE_SIZE`, `SCREEN_SHARE`, `CASCADE` |

Nada más cambia. Una acción sin `search_words` se busca y se ordena como en la 0.2.3, y una ventana sin `attach`
empieza sus diálogos donde en la 0.2.3.

**El buscador.**

- `act.setProperty(SEARCH_WORDS, ["CSV", "stereonet"])`, o un texto: palabras en inglés, que se comparan también
  traducidas por `tr()`, sin mayúsculas ni tildes, como el nombre.
- Una acción se encuentra si cada palabra escrita está en uno de sus nombres o en esas palabras, y no todas en el
  nombre. «importar csv» encuentra «Importar juntas...».
- Va después de todo lo que se encuentra por el nombre, también de lo que se encuentra quitando la última letra
  (RF-27 de la spec 007), y entre ellas en el orden de los menús.
- Las palabras no se cortan por su última letra, no se ven en la lista ni en su ayuda, y no salen en `names` ni en
  `ogr_ui.testing.commands`. Una deshabilitada sale con su motivo, como siempre. El *status tip* no se busca nunca.
- Lo que no es un texto o una lista de textos no da palabras: la acción se busca solo por su nombre.
- **La lupa**: la acción del buscador rehace su icono cuando cambian la hoja o la paleta, una vez y al volver al
  bucle de eventos, enseñada la ventana o no. Queda igual que un icono creado ya con el tema nuevo.

**Las carpetas.**

```python
from ogr_ui import file_folders
file_folders.attach(window, preferences=prefs, project_path=lambda w: w.document.path)
file_folders.remember_folder(window, path)    # también al abrir o guardar un proyecto
```

- El orden: la última carpeta de la ventana, la del proyecto (por `project_path` si se dio, y si no
  `project.file_path` como antes), la última del programa y Documentos. Cada una solo si existe.
- Una carpeta del programa que ya no existe se salta y no se borra.
- `project_path` es una función de la ventana, no un método ligado a ella: así la ventana no se sujeta a sí misma.

**La ventana de un proyecto nuevo.**

```python
from ogr_ui import window_places
window_places.place_project_window(window, used=la_usada_la_ultima, preferences=prefs)
window.show()
...
window_places.remember_project_window(window, prefs)     # al cerrarla
```

- Con otra abierta (`used`, que da el programa), toma su tamaño normal y su estado maximizado o a pantalla
  completa, y se abre 32 px abajo y a la derecha. Si se sale del área disponible, se abre en su esquina.
- Sin ninguna abierta, toma la geometría de la última que se cerró (`"main_window_geometry"`, la clave que usaba
  SupraBlock). Qt la trae a una pantalla que exista.
- La primera vez, el 85 % del área disponible, centrada, si es mayor que `base` (1280 × 800 si el programa no da
  otro) en las dos medidas; si no, `base`.

## 2. Qué se encontró

- **Los tres avisos, sin hacer en la 0.2.3** (2026-12-17). El de la lupa decía «la `v0.2.2`»: OGR-CoreBlock ya
  traía la `v0.2.3` (su `v0.1.14`), que tampoco lo arreglaba. Se corrigió su estado en `Block/Promps/`.
- **`apply_theme` pone la paleta y después la hoja**, y el color de un icono sigue a la hoja (`current_theme()` la
  lee). Una ventana y su buscador, enseñados o no, reciben `StyleChange` y `PaletteChange`: del claro al oscuro llega
  primero la hoja y del oscuro al claro primero la paleta. Rehacer el icono en el evento mismo lo habría hecho, a
  veces, con el color del tema que se va. Por eso se rehace al volver al bucle de eventos. Con la línea que lo rehace
  quitada, los dos tests nuevos fallan.
- **El buscador compara cada palabra con cada nombre por separado** (una palabra no puede estar en un nombre y otra
  en otro, test de la 0.2.1). Las palabras de búsqueda se juntan a cada nombre, no a todos a la vez, para no
  romperlo.
- **`file_folders` leía dos atributos sin documentar** (`_last_folder` y `project.file_path`), y sus tests usan como
  ventana un `types.SimpleNamespace`. Lo que da `attach` se guarda como un atributo de Python, no como un hijo de Qt:
  así sirve para cualquier ventana. El motivo por el que la 0.1.0 no guardaba la carpeta en las preferencias (cada
  test que elige un archivo las cambiaría) ya no vale: el runner las aísla en `OGR_SETTINGS_DIR`.
- **La pieza de SupraBlock** (`ogr_suprablock/gui/window_places.py`) pasa aquí casi igual. Cambia que lee la
  geometría guardada de las preferencias en vez de recibirla, que `first_size` recibe el área disponible (así se
  prueba una pantalla grande en un entorno sin pantalla de 800 × 800) y que el tamaño base lo da el programa. Las
  ventanas del informe y del banco son de SupraBlock y se quedan allí.
- **Sin pantalla, antes de enseñarse una ventana Qt no conoce su marco**: `restoreGeometry` deja `pos()` en el
  sitio del contenido, y al enseñarla pasa al del marco. Los tests comparan `geometry()`.

## 3. Tests

- `tests/test_command_search_v021.py`, dos clases nuevas:
  - `TestSearchWords` (10 casos): un texto y una lista; en español por la traducción y por el inglés; el nombre y
    las palabras juntos; después de todo lo del nombre y sin cortar la última letra; el orden de los menús; nunca a
    la vista; una deshabilitada; valores malos; nunca el *status tip*.
  - `TestTheIconFollowsTheTheme` (2 casos): la luminosidad media de la lupa, de claro a oscuro y de vuelta, con la
    ventana enseñada y sin enseñar, igual a la de un icono creado en ese tema.
- `tests/test_folders_and_windows_v024.py`, nuevo:
  - `TestTheProgramsLastFolder` (7 casos): los cuatro pasos en orden; el gancho antes de `project.file_path`; la
    carpeta del programa sobrevive a la ventana; los diálogos la guardan; una borrada se salta y se queda; sin
    preferencias, la 0.2.3; `attach` otra vez.
  - `TestTheWindowOfANewProject` (10 casos): como la usada la última y desplazada; maximizada; minimizada;
    `cascaded`; la última cerrada; una cerrada fuera de toda pantalla; una geometría ilegible; la primera en una
    pantalla grande y en una pequeña; sin preferencias.
- `tests/test_xy_chart_files_v010.py`, sin cambios y en verde: lo de la 0.2.3 sigue igual.

## 4. Qué tiene que hacer un programa

Nada, si no lo quiere.

- **OGR-CoreBlock**: subir la fijación de su extra `[gui]` a la `v0.2.4` cuando salga.
- **OGR SupraBlock**, con la etiqueta siguiente de OGR-CoreBlock:
  - dar `search_words` a las órdenes cuyo nombre no dice todo lo que hacen («Import Joints...»: «CSV»,
    «stereonet»), con el español de esas palabras en su diccionario;
  - `file_folders.attach(window, preferences=…, project_path=lambda w: w.document.path)` en cada ventana de
    proyecto, `remember_folder` al abrir y guardar, y quitar su propiedad `_last_folder` y su `ProjectFile`;
  - `window_places.place_project_window` y `remember_project_window` para sus ventanas de proyecto, y quitar esa
    parte de su `window_places.py` (la del informe y del banco se queda). La clave de la geometría es la misma: sus
    usuarios no pierden lo guardado.
- **OGR InfraBlock**: lo mismo, si lo quiere, y quitar de `MainWindow.follow_theme` la línea que rehace la lupa.
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada.
