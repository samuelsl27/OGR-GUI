# Plan 013 — El esquema de color del tema

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código

- `apply_theme` normaliza el nombre (uno desconocido es `"light"`) después de guardar `_ORIGINAL_PALETTE`; el esquema
  tiene que decirse con el nombre ya normalizado y antes de guardarla.
- Medido aquí el 2026-12-20 con PySide6 6.12.0: en la plataforma `windows`, `setColorScheme` cambia la paleta de la
  plataforma en el acto (sin volver al bucle de eventos) y `unsetColorScheme` la devuelve; en `offscreen` las dos no
  hacen nada y `colorScheme()` sigue `Unknown`.
- `QStyleHints.setColorScheme` y `unsetColorScheme` existen desde Qt 6.8; el paquete admite PySide6 desde la 6.6.
- La CI corre en `offscreen`: allí la medida de RF-3 no puede hacerse; en Windows se hace en un proceso hijo con la
  plataforma `windows`, como en `test_layering_v010` y en el test de SupraBlock.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Un ayudante privado `_tell_scheme(app, name)` que llama a `styleHints().setColorScheme` si existe, con `Dark` para `"dark"` y `Light` para lo demás; `apply_theme` normaliza el nombre y lo llama lo primero, antes de guardar `_ORIGINAL_PALETTE` | Decirlo después de la paleta: con Windows en oscuro, la paleta guardada para el claro sería la oscura | RF-1, RF-2, RF-5, RF-6 |
| `forget_color_scheme(app=None)`, pública: `unsetColorScheme` si existe; sin aplicación, nada | Devolverlo dentro de `apply_theme` con un tema especial: mezclaría dos cosas | RF-7 |
| Sin tocar la paleta oscura ni las hojas | — | RF-4 |

## Módulos

- `ogr_ui/themes/__init__.py` — `_tell_scheme`, `forget_color_scheme` y la llamada en `apply_theme`.
- Ningún texto nuevo.

## Interfaces

```text
apply_theme(app, "dark")      # dice Qt.ColorScheme.Dark y después pone la paleta y la hoja
forget_color_scheme(app)      # el esquema vuelve a ser el del sistema (los tests, regla 5)
```

## Compatibilidad

Compatible. En una plataforma sin esquema o con Qt anterior a la 6.8, `apply_theme` hace lo de la 0.2.5.

## Estrategia de tests

- `tests/test_color_scheme_v026.py`:
  - offscreen: el esquema que se dice para cada nombre y que se dice antes de guardar la paleta (un ayudante que
    anota); una aplicación cuyas `styleHints` no tienen `setColorScheme` (Qt < 6.8) aplica el tema sin fallar;
    `forget_color_scheme` sin aplicación y con ella;
  - en Windows, un proceso hijo con la plataforma `windows`: el cuadro de una casilla y de un botón de opción sin
    marcar, al menos 3:1 en los dos temas, con el sistema en claro y con el sistema simulado en oscuro (el esquema
    `Dark` dicho antes del primer tema); la paleta guardada para el claro, clara; y el control: con el esquema del
    sistema y la paleta oscura, el cuadro por debajo de 3. Si el estilo no es `windows11`, el test lo dice y no mide.
- Los ayudantes de los tests que aplican un tema devuelven el esquema (`forget_color_scheme`), además de la hoja y la
  paleta: en `offscreen` no cambia, pero el mismo test en otra plataforma no lo dejaría cambiado.

## Riesgos

- Un runner de Windows de la CI sin escritorio podría no abrir la plataforma `windows`: el proceso hijo fallaría. Se
  ve en la primera corrida de la CI; si pasa, el test lo distingue (la plataforma no arranca) y se dice en la
  validación.
