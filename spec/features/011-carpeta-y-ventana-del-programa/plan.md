# Plan 011 — La última carpeta del programa y la ventana de un proyecto nuevo

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código

- `file_folders` lee de la ventana dos atributos sin documentar (`_last_folder` y `project.file_path`) y la escribe
  en `_last_folder`. Sus tests usan como ventana un `types.SimpleNamespace`: lo nuevo no puede pedir que la ventana
  sea un `QObject`, ni guardar en ella un hijo de Qt (RF-8).
- SupraBlock convierte `_last_folder` en una propiedad con *setter*; escribir en `window._last_folder` sigue
  funcionando con ella mientras la quita.
- La pieza de SupraBlock (`ogr_suprablock/gui/window_places.py`) guarda la geometría de la última ventana de proyecto
  cerrada en la preferencia `main_window_geometry` y la carpeta en `last_folder`. Se usan las mismas claves: al
  cambiar a esta pieza, SupraBlock no pierde lo que el usuario ya tiene guardado.
- `Preferences.settings()` es pública y da el `QSettings` del programa (o el INI de `OGR_SETTINGS_DIR`): no hace
  falta tocar `Preferences`.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| `file_folders.attach(window, preferences=None, project_path=None)` guarda en `window._file_folders` lo que el programa da. `project_path` es una función de la ventana que devuelve la ruta de su proyecto o `None` | Buscar `window.preferences` o `window.project_path` por su nombre: un programa puede tener ya un método con ese nombre (el que abre el diálogo de preferencias); un hijo `QObject`: no vale para los tests con `SimpleNamespace` | RF-2, RF-8 |
| Una función de la ventana, no un método ligado: así lo que se guarda en la ventana no la sujeta a ella misma (ningún ciclo de Python, como en `dialog_size`, D310) | Un método ligado: un ciclo ventana → gancho → ventana | RF-2 |
| `start_folder`: `_last_folder`; la carpeta de `project_path(window)` si hay gancho, o de `project.file_path` si no; la preferencia `last_folder`; Documentos. Cada paso, solo si la carpeta existe | — | RF-1, RF-3, RF-7 |
| `remember_folder(window, path)` guarda también la carpeta en la preferencia `last_folder` si se dieron preferencias. Es la llamada de RF-5 al abrir o guardar un proyecto; los diálogos de la pieza la llaman al elegir | Una función aparte para el proyecto: haría lo mismo | RF-4, RF-5, RF-6 |
| Una preferencia que ya no existe se salta y no se borra | Borrarla: un disco que vuelve a estar conectado la recupera | RF-7 |
| `parent` en los diálogos, como en la 0.2.3 | — | RF-9 |
| Un módulo nuevo, `ogr_ui/window_places.py`, con `place_project_window(window, used=None, preferences=None, base=QSize(1280, 800), key="main_window_geometry")`, que devuelve `"used"`, `"saved"` o `"first"`, y `remember_project_window(window, preferences, key=…)`; `cascaded(frame, available)` y `first_size(available, base)` para los tests | En `file_folders`: no tiene que ver con archivos | RF-10–RF-16 |
| Con `used`: su tamaño normal (`normalGeometry`, o `geometry` si está vacía), su marco y su estado maximizado o a pantalla completa; minimizada no. El marco desplazado 32 px, o la esquina del área disponible si se sale | — | RF-10, RF-11 |
| Sin `used`: `restoreGeometry` de la preferencia; Qt trae la ventana a una pantalla que exista | Comprobarlo a mano: Qt ya lo hace con las pantallas que conoce | RF-12, RF-13 |
| La primera vez: el 85 % del área disponible si ese 85 % es mayor que `base` en las dos medidas, centrada; si no, `base` | — | RF-14 |
| `remember_project_window` guarda `saveGeometry()`; el programa la llama al cerrar | Un filtro de eventos que la guarde solo: la pieza tendría que saber cuál es la última que se cierra | RF-15 |
| El programa da `used`: la pieza no lleva el orden de activación | — | RF-16 |

## Módulos

- `ogr_ui/file_folders.py` — `attach`, `LAST_FOLDER_KEY`, los cuatro pasos.
- `ogr_ui/window_places.py` — nuevo.
- `ogr_ui/__init__.py` y `pyproject.toml` — 0.2.4.dev0 al empezar y 0.2.4 al etiquetar.
- `docs/changelog/PENDIENTE_v0.2.4.md` (`CHANGELOG_v0.2.4.md` al etiquetar), `docs/consumidores.md`, `roadmap.md` y la tabla «Estructura» de `AGENTS.md`.
- `ogr_ui/i18n/es.py` — nada: no hay textos.

## Interfaces

```text
from ogr_ui import file_folders, window_places
from ogr_ui.user_prefs import Preferences

prefs = Preferences("OGR SupraBlock", "ogr-suprablock")
file_folders.attach(window, preferences=prefs,
                    project_path=lambda w: w.document.path)
file_folders.remember_folder(window, path)         # al abrir o guardar un proyecto

window_places.place_project_window(window, used=controller.last_used(), preferences=prefs)
window.show()
...
window_places.remember_project_window(window, prefs)  # en su closeEvent
```

## Compatibilidad

**Compatible** (0.2.4). Sin `attach`, `file_folders` hace lo mismo que en la 0.2.3. `window_places` es nuevo.

## Estrategia de tests

- `tests/test_xy_chart_files_v010.py` sigue igual (RF-3, RF-8, RF-9).
- `tests/test_folders_and_windows_v024.py`, nuevo, con las preferencias en una carpeta temporal (`OGR_SETTINGS_DIR`
  apuntado a ella y devuelto después):
  - `TestTheProgramsLastFolder`: el orden de los cuatro pasos; el gancho gana a `project.file_path`; un gancho que
    devuelve `None`; la carpeta del programa sobrevive a la ventana; una borrada se salta y sigue guardada; sin
    preferencias, la 0.2.3.
  - `TestTheWindowOfANewProject`: la usada maximizada y normal; desplazada y en la esquina; minimizada; la guardada;
    una geometría ilegible; la primera en una pantalla grande y en una pequeña (`first_size` con medidas dadas, y en
    la pantalla del entorno de tests).

## Riesgos

- La pantalla sin pantalla del entorno de tests es pequeña (800 × 600 en Windows): el caso «pantalla grande» se
  prueba con `first_size` y medidas dadas.
