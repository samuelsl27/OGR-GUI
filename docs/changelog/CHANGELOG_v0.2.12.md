# OGR GUI 0.2.12 — 2027-01-01

Cuatro cambios compatibles. Tres salen del traspaso de OGR Slip2D del 2027-01-01 (lo que arregló en sus piezas con gemela
aquí, de la 0.1.598 a la 0.1.653): la [spec 020](../../spec/features/020-campo-constante-y-modos-que-se-dibujan/spec.md),
**un campo constante sale de un color y el diálogo solo deja elegir los modos que se dibujan**; la
[spec 021](../../spec/features/021-motivo-entero-junto-a-la-entrada/spec.md), **el motivo de una entrada en gris se lee
entero**; y la [spec 022](../../spec/features/022-celdas-que-guardan-su-numero/spec.md), **una tabla de números aceptada sin
tocarla no cambia ninguno**. El cuarto es de la [spec 003](../../spec/features/003-espanol-del-nucleo/spec.md) (RF-10, «Cambio
del 2026-12-30»): **el español de los mensajes del núcleo, hasta su v0.2.38**.

## 1. Qué cambia

| Pieza | 0.2.11 | 0.2.12 |
|---|---|---|
| `ContourSettings.fit_to` | un campo constante con ruido de redondeo llenaba la paleta | si los valores se diferencian en no más de 1e-9 de su tamaño, el rango de un campo constante: un color |
| `ContourField.modes_not_drawn` | — | `{ContourMode: motivo}`, los modos que el programa no dibuja en ese campo; por defecto, ninguno |
| «Contour Options...» | los cinco modos siempre | los que el campo no dibuja, en gris con su motivo; un modo guardado que no se dibuja pasa al de partida del campo |
| `disabled_reasons` | el motivo, en la barra de estado | además, entero en una ayuda junto a la entrada al dejar el ratón sobre ella |
| `number_cell(guardado, texto, shown=None)`, `cell_number(celda, convert=None)` | — | nuevas en `ogr_ui.widgets`: la celda enseña el texto y devuelve el número guardado mientras nadie escriba en ella |
| `NumberCellDelegate` | abre la celda con el texto que enseña | una celda de `number_cell`, con su número entero |
| `ogr_ui.i18n.core_es.CORE_ES` | las plantillas de la v0.2.12 del núcleo | además, las 25 que faltaban hasta la v0.2.38 |
| Extra `[test]` | `ogr-core` v0.2.12 | `ogr-core` v0.2.38 |

Las 25, por su código:

- `dxf.dangling_end`, `seismic.step_not_constant`, `seismic.no_common_step`, `strength.unreadable`.
- `rule.optimize_tolerance_not_positive`, `rule.min_lambda_below_floor`, `rule.pso_max_minima_invalid`,
  `rule.pso_max_minima_fos_invalid`, `rule.tension_crack_height_invalid`,
  `rule.corps1_interslice_angle_invalid`, `rule.ordinary_pore_force_unknown`,
  `rule.support_force_at_head_invalid`, `rule.janbu_gps_thrust_ratio_invalid`.
- `rule.duplicate_boundary_id`, `rule.duplicate_user_surface_id`, `rule.polyline_id_renewed`,
  `rule.user_circle_label`, `rule.user_polyline_label`, `rule.stale_water_link`,
  `rule.stale_anisotropic_link`, `rule.contacts_welded`, `rule.contacts_extended`,
  `rule.contacts_extended_crossing`, `rule.contacts_extended_reentering`, `rule.contacts_extended_both`.

## 2. Qué se encontró

**Contornos**

- **Los modos que no hacen nada no eran solo de Slip2D.** En la vista 3D de OGR-CoreBlock, *Off*, *Lines* y *Filled (with
  lines)* dan la misma tabla de colores que *Filled*, y OGR SupraBlock y OGR InfraBlock abren el diálogo con los cinco.
- **El ruido alrededor de cero no se reconoce**: la comparación es relativa, y de −1e-9 a 2e-9 puede ser un campo de verdad.
- **OGR FEM2D no ajusta su dibujo con `fit_to`**: tiene su propia comparación, `hi <= lo`, en `gui/interpret/window.py`. Leído,
  no ejecutado: esta versión no lo cambia.

**Tablas.** Slip2D avisó de que no había mirado los programas. Los cuatro pierden cifras al aceptar sin tocar:

| Programa | Tabla | Antes → después |
|---|---|---|
| OGR FEM2D | «Edit Coordinates» | 4171234.5 → 4171230 |
| OGR-CoreBlock | el bulón definido por el usuario | 1/3 → 0.33333333 |
| OGR InfraBlock | los puntos del trazado | 123.4567 → 123.457 |
| OGR SupraBlock | la superficie de agua y las cargas | 1/3 → 0.3333333333 |

Las dos primeras, medidas con su diálogo o su tabla; las otras dos, por el formato que usa su código.

Tres diferencias con las funciones de Slip2D:

- Lo guardado y lo enseñado pueden ir en unidades distintas: ida y vuelta por la unidad puede cambiar el último bit.
- El número no va en `Qt.UserRole`, donde OGR SupraBlock e OGR InfraBlock guardan datos suyos.
- La coma decimal se rechaza (spec 005); allí se lee como punto.

**Los mensajes del núcleo**

- **NumPy 2.6.0 (2026-12-28) rompía 6 de los 881 tests**, sin que nada de aquí hubiera cambiado:
  `'_FakePytest' object has no attribute 'mark'`. Al importar `numpy.testing`, y SciPy lo importa, busca
  `pytest.mark`; el `pytest` simulado del runner lo tiene desde el núcleo v0.2.37. Solo afecta a quien corre
  los tests. La CI no lo había visto porque su última corrida era del 26 de diciembre.
- **Subir el núcleo no bastaba**: con la v0.2.38 fallaban tres tests, los que atan los textos a la v0.2.12.
- **Dos plantillas cambiaron de texto en la v0.2.35 con el mismo código**, `dxf.dangling_end` y
  `seismic.step_not_constant`. Se quedan las dos traducciones, la nueva y la anterior.
- **Slip2D traduce ya las 25**, y aquí van sus mismas palabras.
- **Dos traducciones de Slip2D ya no son las de aquí**: las de los materiales anisótropos guardados con una
  versión anterior a la 0.1.218 o a la 0.1.229. Las suyas nombran su botón «Adoptar esta forma»; las de aquí
  siguen diciendo lo que dice la plantilla inglesa.

## 3. Qué no entra, del traspaso de Slip2D

`clear_layout`, la leyenda en una esquina, `mark` y `show_value_chart` del gráfico XY, y lo que es solo de Slip2D. El
porqué de cada uno, en [`docs/consumidores.md`](../consumidores.md), «Pendiente de OGR Slip2D».

## 4. Qué tiene que hacer un programa

Nada es obligatorio al subir. Para aprovecharlo:

- **OGR-CoreBlock**: subir su `[gui]` a la `v0.2.12`. Su vista 3D pinta bien un campo constante sin más. En la tabla del bulón
  definido por el usuario, llenar con `number_cell` y leer con `cell_number`.
- **OGR SupraBlock y OGR InfraBlock**: en su `ContourField`, `modes_not_drawn` con *Off*, *Lines* y *Filled (with lines)*, y el
  motivo de cada uno en inglés, con su español en el diccionario del programa. Las celdas nuevas, en sus tablas de arriba.
- **OGR FEM2D** fija la `v0.2.0`, así que para usar las celdas tiene que subir. Mientras tanto, los números de «Edit
  Coordinates» se cambian al aceptar. Su test de los textos del núcleo pasa con el núcleo v0.2.38 sin subirla.

Con unidades:

```python
number_cell(interno, texto, shown=en_la_unidad_de_la_tabla)
cell_number(celda, convert=lambda v: a_la_unidad_interna(v))
```

## 5. Tests

OGR-GUI, Windows, Python 3.14, `ogr_core` 0.2.38: la suite entera sin filtrar, con `--jobs 4`, 914 de 914, sin fugas. De
los 31 nuevos, 4 pasan también sin el cambio: son los que vigilan lo que no cambia.

Los programas, enteros, desde una copia exportada de cada uno y con este árbol por delante en el `PYTHONPATH`:

| Programa | Pasan | Fallan | Omitidos |
|---|---|---|---|
| OGR-CoreBlock, `main` en `468765f` | 1340 | 15 | 18 |
| OGR InfraBlock, `main` en `8043979` | 1615 | 5 | 5 |
| OGR SupraBlock, `main` en `4912d19` | 1907 | 5 | 24 |

Ninguno de los fallos es de esta versión:

- **OGR-CoreBlock, dos**: la lista de archivos necesita git, y la copia no lo tiene; y la versión del código no es la
  instalada en su entorno, la 0.1.31.
- **Los otros 23 son tests de tiempo**, con varias suites a la vez en el PC. Repetidos aparte con la 0.2.11 y con esta, ninguno
  falla solo con esta; los que siguen fallando lo hacen con las dos y en tiempos parecidos.
