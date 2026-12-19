# OGR GUI 0.2.5 — sin publicar

Un arreglo compatible, un cambio de la [spec 009](../../spec/features/009-columnas-que-caben/spec.md)
(RF-19, «Cambio del 2026-12-19»): **las fuentes de iconos no son letras** para
`ogr_ui.testing.columns.interface_fonts()`. Lo encontró la sesión de OGR SupraBlock al ver su suite en
serie el 2026-12-19, durante su R01-35.

## 1. Qué cambia

| Pieza | 0.2.4 | 0.2.5 |
|---|---|---|
| `ogr_ui.testing.columns.interface_fonts()` | carga Segoe UI si `QFontDatabase.families()` está vacía; da `bool(families())` | carga Segoe UI si falta y están las letras de Windows, haya o no otras familias; da si mide con Segoe UI (donde están las letras de Windows) o con alguna familia (Linux y macOS) |
| `ogr_ui.testing.columns.WINDOWS_FAMILY` | — | nueva: `"Segoe UI"` |

Nada más cambia: lo que añade lo quita después, y la letra de la aplicación vuelve a la que era.

## 2. Qué se encontró

La suite de OGR SupraBlock en serie fallaba en un solo test,
`test_columns.py::test_the_detector_finds_what_a_table_cuts_and_nothing_in_a_roomy_one`, que pasaba
solo y en paralelo: `cuts` veía cortada una lista de 220 px con «Joint 4 (45/052) · cohesion (kPa)»
(pedía 426). Con un test sonda entre cada archivo de la corrida (sobre su `main` aae508a), el estado
cambiaba tras el primer archivo que abre una ventana del programa: la ventana construye iconos,
qtawesome registra sus 12 fuentes (`codicon`, `Font Awesome 5/6 …`, `Phosphor`…) una vez por proceso
y no las quita nunca (`qtawesome.reset_cache()` solo vacía la caché de iconos), y con
`families()` no vacía `interface_fonts()` no cargaba Segoe UI. La letra de la aplicación no se
resolvía a ninguna letra de texto, y el texto se medía con una fuente de iconos o con cajas de un em.
Un archivo que solo construye un icono, delante de `test_columns.py`, basta para el fallo.

Qt no distingue una fuente de iconos de una de texto: las de qtawesome dicen escribir latín
(`QFontDatabase.writingSystems`), y la letra de la aplicación puede resolverse a `codicon`. Por eso
la condición es «falta Segoe UI» y no «no hay letras».

En este repositorio no se veía: el test del detector de la 0.2.3 mide la tabla holgada a 700 px,
«holgada también sin letra (cajas de un em)».

## 3. Tests

`TestTheDetector.test_an_icon_font_is_no_letter` (`tests/test_columns_v023.py`): registra una fuente
de iconos de qtawesome antes; dentro de `interface_fonts()` la letra de la aplicación es Segoe UI
(donde están las letras de Windows) y una tabla holgada a 220 px no se corta; después, la fuente de
iconos sigue y lo añadido no. Falla con la 0.2.4 (la letra no es Segoe UI).

## 4. Qué tiene que hacer un programa

Nada en su código. Un programa cuyos tests miden con `interface_fonts()` deja de tener fallos de
orden por las fuentes de iconos al fijar una etiqueta con este cambio (para SupraBlock e InfraBlock,
por el `[gui]` de OGR-CoreBlock).
