# Plan 015 — Las flechas de un campo numérico, la fila elegida, la pestaña activa y los rótulos apagados

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código

- Las hojas dan a `QSpinBox` y `QDoubleSpinBox` borde y relleno y nada a `::up-button` ni a `::up-arrow`: Qt dibuja la
  caja por la hoja y pide las flechas al estilo de debajo (`PE_IndicatorSpinUp/Down`, o `Plus/Minus`). Con una hoja
  puesta, `app.style()` es el estilo de la hoja, sin nombre; el de debajo es el que se puso con `setStyle`.
- El control de fugas del runner compara `app.style().objectName()` antes y después de cada archivo: un estilo que se
  queda puesto por un test es una fuga. Por eso el estilo de la suite lo pone el programa (decisión de la propietaria
  del 2026-12-21) y los tests lo quitan.
- La copia de InfraBlock (`ogr_infrablock/gui/theme.py`) ya lo hace con un `QProxyStyle`: las flechas en
  `drawPrimitive`; la fila elegida en `drawPrimitive(PE_PanelItemViewItem)` y en `drawControl(CE_ItemViewItem)`, porque
  `windows11` pinta la fila él mismo sin pedir el panel.
- `QTabBar::tab` tiene `padding: 5px 14px` y `border: 1px` en las dos hojas: una línea de 2 px arriba con
  `padding-top: 4px` deja el alto igual.
- `_ToggleLabel._refresh` pone `padding: 2px 8px` sin borde; `toggle_off` es `#707070` (claro) y `#9a9a9a` (oscuro).
  Ningún otro código de la suite usa `toggle_off` (buscado en los programas el 2026-12-21).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| `ogr_ui.themes.suite_style`: `SuiteStyle(QProxyStyle)` con las flechas (un triángulo del color del texto de la paleta de la opción, el de deshabilitado sin `State_Enabled`) y la fila elegida (el color `Highlight` de la opción y una barra de 3 px del papel `selection_mark` del tema activo, solo en la primera celda) | Imágenes en la hoja: un archivo por color, tema y estado, y Qt no corta la esquina de un borde transparente para hacer el triángulo con bordes | RF-1–RF-3, RF-7 |
| `install_style(app)` y `remove_style(app)` en `ogr_ui.themes`, que llama el programa; una propiedad de la aplicación dice que está puesto y guarda el nombre del estilo de debajo, que `remove_style` vuelve a crear | Ponerlo en `apply_theme`: cambia el estilo con el primer tema y cada runner necesitaría otra entrada en su lista blanca | RF-6 |
| El nombre del estilo de debajo: el de `app.style()`; si una hoja lo esconde (nombre vacío), se quita la hoja un momento para leerlo | Adivinarlo por la plataforma: en macOS daría `Fusion` | RF-6 |
| La marca de la pestaña en las dos hojas: `QTabBar::tab:selected { border-top: 2px solid …; padding-top: 4px; }`, `#2f6fbf` (claro) y `#8aa8d8` (oscuro) | En una hoja de cada ventana (lo que hace InfraBlock): aquí las hojas son nuestras | RF-4 |
| Papel `selection_mark`: `#2f6fbf` (claro) y `#9ab6d6` (oscuro) | Un literal en el estilo: no seguiría a `theme_color` | RF-3 |
| `toggle_off` pasa a `#444444` (claro) y `#c8c8c8` (oscuro); `_ToggleLabel` con `padding: 1px 7px` y un borde de 1 px: del color del texto apagado y del fondo encendido | Otro papel nuevo: `toggle_off` solo sirve para esto | RF-5 |

## Módulos

- `ogr_ui/themes/suite_style.py` — nuevo: `SuiteStyle`, `install_style`, `remove_style`, `installed`.
- `ogr_ui/themes/__init__.py` — la marca de la pestaña en las dos hojas, `selection_mark`, `toggle_off`, y
  `install_style`, `remove_style` e `installed` a la vista.
- `ogr_ui/widgets/status_bar.py` — `_ToggleLabel._refresh`.
- Ningún texto nuevo.

## Interfaces

```text
from ogr_ui.themes import install_style, remove_style
install_style(app)      # al arrancar, antes o después del tema; una vez
remove_style(app)       # los tests: el estilo de la plataforma otra vez
```

## Compatibilidad

Compatible. Un programa que no llama a `install_style` ve la marca de la pestaña y los rótulos nuevos; `toggle_off`
cambia de color.

## Estrategia de tests

- `tests/test_suite_style_v027.py`:
  - offscreen (`Fusion`): las flechas de un campo con el estilo y sin él (el control, por debajo), en los dos temas; en
    el máximo y deshabilitado, gris; la fila elegida de una lista y de una tabla con su barra a 3:1, una por fila;
    `install_style` dos veces da un estilo; `remove_style` deja el de antes (y el control de fugas del runner lo
    comprueba);
  - en Windows, un proceso hijo con la plataforma `windows`: con cada estilo que haya de `windows11`, `windowsvista`,
    `Windows` y `Fusion`, las flechas, la fila elegida y la marca de la pestaña, en los dos temas; si un estilo no
    está, lo dice.
- `tests/test_themes_icons_v010.py`: `toggle_off` deja de ser el literal de la v0.1.316 (comentario de la spec 015);
  el contraste de la marca de la pestaña con la de al lado sale de la hoja; el alto de la pestaña activa, igual.
- `TestAnIndicatorThatIsOff`: un rótulo apagado, a 4,5:1 con la barra y con borde; encendido y apagado, con el mismo
  marco (el mismo relleno y un borde de 1 px).

## Riesgos

- Un estilo que dibuje las flechas sin pedir `PE_IndicatorSpin*` no las tendría: se mide con los cuatro de Windows.
- La CI de Windows podría no tener `windows11`: el test lo dice y mide los que haya.
