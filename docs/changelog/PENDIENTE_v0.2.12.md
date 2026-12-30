# OGR GUI 0.2.12 — sin publicar

Un cambio compatible de la [spec 003](../../spec/features/003-espanol-del-nucleo/spec.md) (RF-10, «Cambio
del 2026-12-30»): **los tests corren con el núcleo v0.2.38, y los mensajes que el núcleo ha añadido desde la
v0.2.12 tienen su español.**

## 1. Qué cambia

| Pieza | 0.2.11 | 0.2.12 |
|---|---|---|
| Extra `[test]` | `ogr-core` v0.2.12 | `ogr-core` v0.2.38 |
| `ogr_ui.i18n.core_es.CORE_ES` | las plantillas de la v0.2.12 | además, las 25 que faltaban hasta la v0.2.38 |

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

- **NumPy 2.6.0 (2026-12-28) rompía 6 de los 881 tests**, sin que nada de aquí hubiera cambiado:
  `'_FakePytest' object has no attribute 'mark'`. Al importar `numpy.testing`, y SciPy lo importa, busca
  `pytest.mark`; el `pytest` simulado del runner lo tiene desde el núcleo v0.2.37. Solo afecta a quien corre
  los tests. La CI no lo había visto porque su última corrida es del 26 de diciembre.
- **Subir el núcleo no bastaba**: con la v0.2.38 fallaban tres tests, los que atan los textos a la v0.2.12.
- **Dos plantillas cambiaron de texto en la v0.2.35 con el mismo código**, `dxf.dangling_end` y
  `seismic.step_not_constant`. Se quedan las dos traducciones, la nueva y la anterior.
- **Slip2D traduce ya las 25**, y aquí van sus mismas palabras.
- **Dos traducciones de Slip2D ya no son las de aquí**: las de los materiales anisótropos guardados con una
  versión anterior a la 0.1.218 o a la 0.1.229. Las suyas nombran su botón «Adoptar esta forma»; las de aquí
  siguen diciendo lo que dice la plantilla inglesa.

## 3. Qué tiene que hacer un programa

- **Nada** es obligatorio. Al fijar esta versión, los mensajes nuevos del núcleo salen en español.
- **OGR FEM2D** fija la `v0.2.0`. Su test de los textos del núcleo pasa con el núcleo v0.2.38 sin subirla.

## 4. Suite

Windows, Python 3.14, NumPy 2.6.0, `ogr_core` 0.2.38: la suite entera,
sin filtrar y sin fugas, **883 casos y 883 en verde**, en serie y con `--jobs 4`.
