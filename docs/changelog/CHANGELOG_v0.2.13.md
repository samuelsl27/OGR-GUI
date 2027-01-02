# OGR GUI 0.2.13 — 2027-01-02

Lo que le falta a OGR Slip2D para adoptar los contornos, la leyenda y las gráficas (pasos 4 y 5 de su spec 014). Cuatro cambios
compatibles: un rango de un clic que no aplica **se deshabilita con su motivo**
([spec 024](../../spec/features/024-rango-de-un-clic-que-no-aplica/spec.md)); la leyenda se pone **sobre una esquina de la vista y en
papel** ([spec 025](../../spec/features/025-leyenda-en-una-esquina-y-en-papel/spec.md)); una gráfica puede **señalar un punto**, y hay
otra de **un valor por nombre** ([spec 026](../../spec/features/026-punto-senalado-y-valor-por-nombre/spec.md)); y cuatro mensajes del
núcleo citan los nombres **entre comillas españolas** ([spec 003](../../spec/features/003-espanol-del-nucleo/spec.md), RF-9).

## 1. Qué cambia

| Pieza | 0.2.12 | 0.2.13 |
|---|---|---|
| `RangePreset.not_for` | — | `{clave del campo: motivo}`: con ese campo elegido, el botón sale en gris con su motivo; por defecto, ninguno |
| `ColourScaleLegend.stick_to(view, corner, inset)`, `leave_view()`, `corner()` | — | la leyenda sobre una esquina de una vista, y de vuelta al panel; `CORNERS` y `PANEL` en `ogr_ui.widgets.legend` |
| `ColourScaleLegend.set_background(on)`, `has_background()` | — | con fondo o sobre el dibujo |
| `ColourScaleLegend.paper_image(ratio)` | — | la leyenda como imagen, en negro sobre blanco con cualquier tema |
| `show_xy_chart(..., mark=(x, y, etiqueta))` | — | un punto señalado, con una línea a cada eje |
| `show_value_chart(parent, title, rows, xlabel)` | — | un valor por nombre, `[(nombre, valor o None, texto)]` |
| `import.water_dropped`, `import.anisotropic_dropped`, `import.link_renamed`, `import.link_dropped`, en español | `'Arcilla'` | «Arcilla» |

## 2. Qué se encontró

Las piezas son las de Slip2D, con sus nombres y sus argumentos. Probarlas antes de traerlas dio cuatro defectos que aquí no están:

- **La leyenda se salía de una vista baja.** Mide 180 px como poco: en una vista de 300 × 170, abajo, empezaba 35 px por encima del borde
  y perdía el título. Ahora se mueve hasta caber y, si no cabe, se ve su principio.
- **La leyenda escribía un error al cerrarse la ventana** (`'ColourScaleLegend' object has no attribute '_view'`). La leyenda y la vista
  se guardan una a la otra, así que las borra el recolector, que vacía la leyenda antes de que la vista deje de mandarle eventos. No
  se ve al borrarlas a mano: hace falta soltarlas a la vez.
- **La etiqueta del punto señalado no se leía** si la gráfica tenía una sola serie sin nombre, porque no había leyenda. Slip2D señala
  puntos solo con dos series con nombre.
- **Un valor que no es un número** (NaN) dejaba su línea vacía. Ahora sale su texto, como cuando no hay valor.

Sobre las comillas: el español conservaba desde la 0.1.2 el `{name!r}` de la plantilla inglesa, por decisión de la propietaria del
2026-11-27, que ella cambia el 2027-01-02. Otras 26 plantillas siguen con `!r`, igual que en Slip2D.

## 3. El dibujo

Comparado píxel a píxel con la plataforma `windows` y las mismas bibliotecas, en los dos temas:

- la leyenda en un panel y las gráficas sin punto, iguales que en la 0.2.12: 8 de 8;
- la leyenda en cada esquina, con y sin fondo, por bandas y continua, en pantalla y en papel, y las gráficas, iguales que en Slip2D
  0.1.655: 76 de 76.

## 4. Qué tiene que hacer un programa

Nada es obligatorio al subir.

- **OGR Slip2D**:
  - contornos: el motivo de *0 a 6* va en el `not_for` del rango, con la clave del campo del factor, solo en una corrida de Ky o de
    Newmark;
  - leyenda y gráficas: las mismas llamadas, desde `ogr_ui.widgets.legend` y `ogr_ui.xy_chart`. El título por defecto de la leyenda
    está vacío: lo pone el programa;
  - los cuatro mensajes salen de su diccionario. `add_translations()` ya no los devuelve; quedan los dos de los materiales anisótropos.
- **OGR InfraBlock** puede cambiar por `stick_to` lo que coloca su leyenda sobre la vista.
- **Los demás**: nada.

## 5. Tests

Se completa antes de etiquetar: las suites de los programas están corriendo.
