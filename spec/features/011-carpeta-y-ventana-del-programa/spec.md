# Spec 011 — La última carpeta del programa y la ventana de un proyecto nuevo

> Estado: hecha (2026-12-17, para la 0.2.4, sin etiquetar). Aprobada el 2026-12-17. La propietaria aprobó la spec y que el plan, las tareas, la implementación y la
> versión sigan sin parar en cada puerta, salvo que algo choque con la spec o con una regla.

## Contexto y objetivo

OGR SupraBlock lo pide el 2026-12-16 (`Block/Promps/2026_12_16_suprablock_pide_ogr_gui_carpeta_y_ventana_del_programa.md`,
R01-15 de su revisión 01, «ventanas que abren pequeñas y diálogos que olvidan la carpeta», prioridad media), con
copia a OGR InfraBlock, que tiene una ventana por proyecto y los mismos dos defectos. Es blanda: SupraBlock lo tiene
resuelto en local y quita lo suyo cuando llegue.

1. **La carpeta.** `ogr_ui.file_folders.start_folder(window)` (D355 de Slip2D, 0.1.0) empieza en la última carpeta
   de la ventana, luego en la del proyecto si está guardado (`window.project.file_path`) y si no en Documentos. Dos
   fallos:
   - el segundo paso es un gancho sin documentar: una ventana cuyo proyecto no está en `project.file_path` (en
     SupraBlock, `window.document.path`) nunca empieza en la carpeta de su proyecto. Medido por SupraBlock: un
     proyecto guardado en una carpeta temporal abría «Abrir» en `C:/Users/…/Documents`;
   - la última carpeta es de cada ventana y muere con ella: una ventana nueva sin guardar, o el programa abierto otro
     día, vuelve a Documentos aunque se acabe de trabajar en otra carpeta.

   La 0.1.0 no guardaba la carpeta en las preferencias a propósito: cada test que elige un archivo habría cambiado el
   archivo de preferencias. Desde entonces el runner aísla las preferencias en una carpeta propia (`OGR_SETTINGS_DIR`,
   regla 5), así que ese motivo ya no vale.
2. **La ventana de un proyecto nuevo.** Cada programa escribe su `resize(…)` y no recuerda nada: la siguiente ventana
   de una maximizada sale pequeña, y en una pantalla 4K la primera ocupa un tercio. SupraBlock lo resuelve en
   `ogr_suprablock/gui/window_places.py` y propone moverlo aquí «si se ve útil para la suite»: lo necesitan igual los
   dos programas de bloques, y cualquier programa con una ventana por proyecto.

## Usuarios / actores

- OGR SupraBlock y OGR InfraBlock, que lo piden y lo reciben por la etiqueta de OGR-CoreBlock que fijan.
- OGR FEM2D, OGR Slip2D y OGR Data, si lo adoptan (hoy `file_folders` es de Slip2D).
- El ingeniero que abre y guarda archivos en la carpeta de su trabajo y abre varios proyectos a la vez.

## Historias de usuario

- H1: Como ingeniero quiero que «Abrir» empiece en la carpeta donde acabo de trabajar, también en una ventana nueva o
  al día siguiente, para no navegar desde Documentos cada vez.
- H2: Como programa quiero decir dónde está guardado mi proyecto sin tener que llamarlo `project.file_path`.
- H3: Como ingeniero quiero que el proyecto que abro salga del tamaño y en el estado de la ventana con la que
  trabajaba, un poco desplazado, para no tener que maximizarlo otra vez.

## Requisitos funcionales (EARS)

**La carpeta de un diálogo de archivo**

- **RF-1** (ubicuo): EL SISTEMA empezará un diálogo de archivo de una ventana en la primera carpeta que exista de
  estas: la última usada en esa ventana, la del proyecto de la ventana, la última usada en el programa y Documentos.
- **RF-2** (opcional): DONDE la ventana dé la ruta de su proyecto por el gancho documentado `project_path`, EL SISTEMA
  tomará la carpeta de esa ruta como la del proyecto.
- **RF-3** (opcional): DONDE la ventana no tenga el gancho de RF-2 y sí `project.file_path`, EL SISTEMA tomará la
  carpeta de esa ruta, como hasta ahora.
- **RF-4** (evento): CUANDO el usuario elija un archivo en un diálogo de archivo de la pieza, EL SISTEMA guardará su
  carpeta como la última de la ventana y, DONDE el programa haya dado sus preferencias, como la última del programa.
- **RF-5** (evento): CUANDO el programa abra o guarde un proyecto por su cuenta, EL SISTEMA le dejará apuntar esa
  carpeta como la última de la ventana y del programa con una llamada.
- **RF-6** (ubicuo): EL SISTEMA guardará la última carpeta del programa en sus `Preferences`, que los tests aíslan
  con `OGR_SETTINGS_DIR`.
- **RF-7** (no deseado): SI la última carpeta guardada del programa ya no existe, ENTONCES EL SISTEMA pasará a
  Documentos sin decir nada y sin borrarla.
- **RF-8** (opcional): DONDE el programa no haya dado sus preferencias, EL SISTEMA se comportará como en la 0.2.3,
  sin el paso de la última carpeta del programa.
- **RF-9** (ubicuo): EL SISTEMA seguirá dejando, como en la 0.2.3, que un diálogo hijo abra el diálogo de archivo
  sobre sí mismo con las carpetas de la ventana de su proyecto.

**La ventana de un proyecto nuevo**

- **RF-10** (evento): CUANDO el programa coloque una ventana de proyecto nueva y haya otra de sus ventanas de proyecto
  abierta, EL SISTEMA le dará el tamaño normal y el estado (maximizada o a pantalla completa) de la usada la última, y
  la pondrá 32 px abajo y a la derecha de ella.
- **RF-11** (no deseado): SI la ventana desplazada por RF-10 se saliera del área disponible de la pantalla, ENTONCES
  EL SISTEMA la pondrá en la esquina superior izquierda de esa área.
- **RF-12** (evento): CUANDO el programa coloque una ventana de proyecto nueva sin ninguna otra abierta, EL SISTEMA le
  devolverá la geometría y el estado de la última que se cerró, en esta sesión o en otra, guardados en las
  `Preferences` del programa.
- **RF-13** (no deseado): SI la geometría guardada es de una pantalla que ya no está conectada, ENTONCES EL SISTEMA
  traerá la ventana a una pantalla que exista.
- **RF-14** (evento): CUANDO el programa coloque la primera ventana de proyecto de todas, sin geometría guardada, EL
  SISTEMA le dará el 85 % del área disponible de una pantalla mayor que el tamaño base que da el programa, centrada,
  y el tamaño base en una pantalla que no lo sea.
- **RF-15** (evento): CUANDO se cierre una ventana de proyecto, EL SISTEMA dejará al programa guardar su geometría y
  su estado en sus `Preferences` con una llamada.
- **RF-16** (ubicuo): EL SISTEMA no sabrá qué ventana es «la usada la última»: se la da el programa, que lleva el orden
  en que se activan sus ventanas.

## Requisitos no funcionales

- Linux, Windows y macOS; temas e idiomas, sin efecto (no hay textos ni colores nuevos).
- Capas: sin el núcleo ni ningún programa (`test_layering_v010`); el nombre de las preferencias lo da el programa
  (regla 10).
- Ningún test escribe en las preferencias del usuario (regla 5).

## Diseño

Principios de las [referencias de diseño](../../constitution/referencias-de-diseno.md) que aplica:

- **D-1**: «Abrir» empieza donde se trabajó la última vez, como en los programas de escritorio (RF-1, RF-4).
- **D-4**: menos carga: no hay que navegar ni maximizar otra vez (RF-1, RF-10).
- **D-10**: la ventana cabe siempre en una pantalla que existe (RF-11, RF-13).
- **D-14**: el programa decide qué es su proyecto y qué ventana se usó la última; la pieza solo coloca (RF-2, RF-16).

Lista de comprobación (se marca al validar):

**Toda pieza**
- [x] No importa el núcleo ni ningún programa; las preferencias, el gancho del proyecto y la ventana usada la última
      los da el programa.
- [x] Sus textos pasan por `tr()` y tienen su español en `i18n/es.py`; no añade textos visibles.
- [x] Sus colores salen de `theme_color()`; no tiene colores.
- [x] Probada sin pantalla, sin `exec()` y sin dejar estado (regla 5): ninguna preferencia fuera de
      `OGR_SETTINGS_DIR`.

**Ventana, diálogo**
- [x] Una ventana no cambia de tamaño mientras se usa: la pieza coloca solo la que aún no se ha enseñado.

**Y siempre**
- [x] Ninguno de los patrones de «Lo que no se hace».

## Qué cambia para los programas

**Compatible** (sube el tercer número). Un programa que no da sus preferencias ni el gancho de RF-2 ve lo mismo que
en la 0.2.3 (RF-3, RF-8); la colocación de ventanas es nueva y solo la nota quien la llama.

- **OGR-CoreBlock**: sube la fijación de su extra `[gui]` a la etiqueta que lo traiga.
- **OGR SupraBlock**: con la etiqueta siguiente de OGR-CoreBlock, da a `file_folders` sus preferencias y la ruta de su
  documento por `project_path`, y quita la propiedad `_last_folder`, el objeto `ProjectFile` y la parte de proyecto
  de `window_places.py` (la de la ventana del informe y de los resultados del banco se queda, es suya).
- **OGR InfraBlock**: lo mismo con sus ventanas de proyecto.
- **OGR FEM2D, OGR Slip2D, OGR Data**: nada.

## Casos límite

- Un proyecto sin guardar en una ventana nueva: empieza en la última carpeta del programa (RF-1).
- Dos ventanas: la carpeta elegida en una es la última de esa ventana y la del programa; la otra conserva la suya
  (RF-1, RF-4).
- La ventana usada la última está minimizada: la nueva toma su tamaño normal y no sale minimizada (RF-10).
- La ventana usada la última está maximizada: la nueva sale maximizada, con el tamaño normal de la otra para cuando
  se restaure (RF-10).
- Una geometría guardada que no se puede leer: se trata como la primera vez (RF-14).
- Una pantalla menor que el tamaño base: la primera ventana toma el tamaño base y el sistema la ajusta a la pantalla.

## Fuera de alcance

- Las ventanas que no son de proyecto (el informe, los resultados del banco de SupraBlock): cada programa las coloca.
- Recordar la carpeta por tipo de archivo o por diálogo.
- Poner delante la ventana que lo estaba al cambiar idioma o tema (SupraBlock lo hace; es de cómo cada programa rehace
  sus ventanas).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde en las tres plataformas de la CI.
- La lista de diseño marcada.
- El changelog de la versión dice qué se encontró y qué tiene que cambiar cada programa.

## Dudas abiertas

- Ninguna.

## Validación

2026-12-17, en la rama `dev/010-011-buscador-carpetas-y-ventanas` (Windows, PySide6 6.12.0 del `.venv`). La suite entera, sin filtrar y sin fugas, da **698 casos y 698 en verde**, en serie y con `--jobs 4`; la de OGR-CoreBlock (`main`, `2a3f9f6`) contra este árbol, **1250 de 1250**. Los
tests nuevos están en `tests/test_folders_and_windows_v024.py` (17 casos); los de `file_folders` de la 0.2.3
(`tests/test_xy_chart_files_v010.py`) siguen sin cambios y en verde.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `TestTheProgramsLastFolder.test_the_four_steps_in_order` | verde |
| RF-2 | `TestTheProgramsLastFolder.test_the_hook_before_project_file_path` | verde |
| RF-3 | `test_xy_chart_files_v010.TestWhereAFileDialogStarts.test_then_the_folder_of_the_saved_project` | verde |
| RF-4 | `TestTheProgramsLastFolder.test_the_dialogs_remember_it_for_the_program` | verde |
| RF-5 | `TestTheProgramsLastFolder.test_the_program_folder_outlives_the_window` (`remember_folder` con un proyecto) | verde |
| RF-6 | `TestTheProgramsLastFolder.test_the_program_folder_outlives_the_window` (en el INI de `OGR_SETTINGS_DIR`) | verde |
| RF-7 | `TestTheProgramsLastFolder.test_a_folder_that_is_gone_is_passed_over_and_kept` | verde |
| RF-8 | `TestTheProgramsLastFolder.test_without_preferences_as_in_0_2_3`; `test_xy_chart_files_v010`, sin cambios | verde |
| RF-9 | `test_xy_chart_files_v010.TestTheDialogs.test_the_dialog_has_the_owner_it_is_given` | verde |
| RF-10 | `TestTheWindowOfANewProject.test_like_the_one_used_last_moved_down_and_right`, `test_maximized_like_it_with_its_normal_size`, `test_a_minimized_one_gives_its_size_not_its_state` | verde |
| RF-11 | `TestTheWindowOfANewProject.test_cascaded_inside_the_area_or_at_its_corner` | verde |
| RF-12 | `TestTheWindowOfANewProject.test_with_none_open_the_last_one_closed` | verde |
| RF-13 | `TestTheWindowOfANewProject.test_one_closed_off_every_screen_comes_back_to_one` | verde |
| RF-14 | `TestTheWindowOfANewProject.test_the_first_on_a_large_screen_and_on_a_small_one`, `test_the_first_in_the_screen_of_the_tests`, `test_a_saved_geometry_that_does_not_read_is_the_first_time` | verde |
| RF-15 | `TestTheWindowOfANewProject.test_with_none_open_the_last_one_closed` (`remember_project_window`) | verde |
| RF-16 | `TestTheWindowOfANewProject.test_like_the_one_used_last_moved_down_and_right` (`used` lo da el test) | verde |
| Casos límite | `TestTheProgramsLastFolder.test_attached_again_replaces_what_it_had`; `TestTheWindowOfANewProject.test_nothing_is_written_without_preferences` | verde |
