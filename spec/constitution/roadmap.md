# Hoja de ruta

> **Aprobada por la propietaria (2026-11-24).** Al empezar una
> spec se añade aquí; al terminarla se marca hecha. El orden lo decide la propietaria.

## Hecho

| Spec | Versión | Qué |
|---|---|---|
| [001 — Paquete inicial](../features/001-paquete-inicial/spec.md) | 0.1.0 (2026-11-24) | Las piezas de OGR Slip2D v0.1.486 que pidió OGR FEM2D, y las comprobaciones de las reglas 2 y 3 |
| [002 — El percentil del ajuste, por campo](../features/002-percentil-del-ajuste/spec.md) | 0.1.1 (2026-11-27) | Cada `ContourField` dice el percentil de su ajuste (FEM2D: el rango entero); D-12 enmendado |
| [003 — El español de los mensajes del núcleo](../features/003-espanol-del-nucleo/spec.md) | 0.1.2 (2026-11-27) | El español de las plantillas de los 20 catálogos con código de `ogr_core` v0.2.12, en `ogr_ui/i18n/core_es.py`; `tr()` lo tiene sin que el programa haga nada. Cambio del 2026-12-30, en la 0.2.12: los 21 catálogos de la v0.2.38, y una plantilla que cambia de texto conserva también la traducción anterior |
| [004 — La entrada X,Y con relativos, polares y coma decimal](../features/004-entrada-xy/spec.md) | 0.1.3 (2026-11-27) | La entrada X,Y lee `x; y` con coma decimal, `@dx, dy` y `@d<a` desde el punto que da el programa, y dice por qué rechaza lo que no puede leer (`ogr_ui/point_entry.py`) |
| [005 — Los números en pantalla, siempre con punto decimal](../features/005-punto-decimal/spec.md) | 0.1.4 (2026-11-28) | El punto decimal siempre, en los dos idiomas y en cualquier máquina: `ogr_ui.numbers` (`format_number`, `read_number`) y la casilla `NumberBox`, en la que la coma no se escribe; los diálogos de contornos y de enganche, la leyenda, la barra y el gráfico XY |
| [006 — En la entrada X,Y, la coma separa y el punto es el decimal](../features/006-coma-separa-coordenadas/spec.md) | 0.2.0 (2026-11-28) | Incompatible: la entrada X,Y lee solo `x.x,x.x`; deja de leer la coma decimal, el espacio solo y el punto y coma. D-7 enmendado. Con la gemela de Slip2D 0.1.506: `ContourSettings.automatic` en Viridis |
| [007 — El buscador de órdenes](../features/007-buscador-de-ordenes/spec.md) | 0.2.1 (2026-12-07) | Ctrl+K y «Find Command...» / «Buscar orden...» (`ogr_ui.command_search`): encuentra por su nombre, en el idioma activo y en inglés (`tr_key` o el diccionario), sin mayúsculas ni tildes y tolerando la última letra, toda acción de la barra de menús real, dinámicas incluidas, y la ejecuta; las deshabilitadas, con su motivo y sin ejecutarse. `ogr_ui.testing.commands` para los tests. Lo piden OGR SupraBlock e InfraBlock |
| [008 — Un rótulo de la barra que no ensancha la ventana](../features/008-rotulo-que-no-ensancha/spec.md) | 0.2.2 (2026-12-14) | `ogr_ui.widgets.StatusLabel`: un rótulo de una línea cuyo tamaño no depende de su texto (mínimo de 6 caracteres, preferido hasta 60), que corta con «…», enseña los saltos como « · » y sin marcas, y da el texto entero en su ayuda mientras se ve cortado (20 líneas como mucho, al ancho de la pantalla). Lo avisa OGR SupraBlock (R01-36: con 10 000 avisos la ventana pedía 2 247 240 px y el programa abortaba) |
| [009 — Columnas de tabla que se leen enteras](../features/009-columnas-que-caben/spec.md) | 0.2.3 (2026-12-16) | `ogr_ui.columns`: `fit_columns(tabla)` da a cada columna el ancho de su contenido y de su cabecera (una casilla de una celda, por lo que enseña), reparte lo que sobra entre las columnas que se elijan, se desplaza si falta sitio, pinta en dos líneas la cabecera más ancha que su contenido y conserva el ancho que arrastra el usuario; `open_at_table_size` y `fit_list`. `ogr_ui.testing.columns` (`cuts`, `interface_fonts`) para los tests. Lo pide OGR SupraBlock (R01-14: «0 kF», «Facto…», 19 columnas en 3 061 px). Cambio del 2026-12-19, en la 0.2.5: para `interface_fonts`, las fuentes de iconos de qtawesome no son letras (un fallo de orden de la suite de SupraBlock en serie) |
| [010 — Buscar por más que el nombre, y la lupa que sigue al tema](../features/010-buscar-por-mas-que-el-nombre/spec.md) | 0.2.4 (2026-12-17) | `search_words` en una acción: palabras en inglés, comparadas también traducidas, después de todo lo que se encuentra por el nombre y nunca a la vista; la lupa del buscador se rehace al cambiar el tema en vivo. Lo piden OGR SupraBlock (R01-19: «CSV» no encontraba «Importar juntas...») y OGR InfraBlock (I-001 T33: la lupa negra sobre la barra oscura) |
| [011 — La última carpeta del programa y la ventana de un proyecto nuevo](../features/011-carpeta-y-ventana-del-programa/spec.md) | 0.2.4 (2026-12-17) | `file_folders.attach(window, preferences, project_path)`: la carpeta de la ventana, la del proyecto, la última del programa y Documentos; `ogr_ui.window_places` abre la ventana de un proyecto nuevo con el tamaño y el estado de la usada la última, desplazada 32 px, o como la última cerrada. Lo pide OGR SupraBlock (R01-15), con copia a InfraBlock |
| [012 — Diálogos que no cambian de tamaño cuando cambia su contenido](../features/012-dialogos-que-no-cambian-de-tamano/spec.md) | 0.2.6 (2026-12-20) | `ogr_ui.dialog_size.hold_buttons(dialog, body, at_least, reserve)` mete el contenido de un diálogo en una `SteadyScrollArea` y, al enseñarse la primera vez, enseña cada página de sus pestañas, fija su mínimo en el de su contenido entero (no más alto que la pantalla) y lo abre a su tamaño, con una línea de reserva por cada motivo oculto: una fila, una nota o el motivo de un dato no válido no lo agrandan ni mueven OK; lo que no cabe se desplaza. Lo pide OGR SupraBlock (R01-39: +156 px en «Propiedades de bulón» encogido), con lo que añade OGR InfraBlock (R01-27: +172 px de ancho por una página medida al enseñarse); después, OGR-CoreBlock en `EditorDialog` |
| [013 — El esquema de color del tema](../features/013-esquema-de-color-del-tema/spec.md) | 0.2.6 (2026-12-20) | `apply_theme` dice a Qt el esquema de color del tema antes de guardar la paleta clara; `forget_color_scheme()` lo devuelve al sistema. Con el estilo `windows11`, la casilla del tema oscuro sobre un Windows claro pasa de un contraste de 1,33 a 6,09, y con Windows en oscuro el tema claro guarda la paleta clara. Lo pide OGR SupraBlock (R01-23) |
| [014 — En la entrada X,Y el espacio separa; lo rechazado, seleccionado; el mensaje, recortado cuando cambia su sitio](../features/014-espacio-seleccion-y-recorte/spec.md) | 0.2.7 (2026-12-21) | `read_point` lee también `264.5 303` (dos números separados por blancos, sin coma; la coma decimal y el punto y coma, rechazados); lo rechazado se queda seleccionado entero y con el foco; `ElidingStatusBar` cuenta todos sus widgets, con nombre o sin él, y vuelve a recortar el mensaje cuando uno se mueve, cambia de tamaño, se enseña o se oculta. D-7 enmendado. Lo pide OGR InfraBlock (R01-09) |
| [015 — Las flechas de un campo numérico, la fila elegida, la pestaña activa y los rótulos apagados](../features/015-flechas-fila-pestana-y-rotulos/spec.md) | 0.2.7 (2026-12-21) | `ogr_ui.themes.install_style(app)`, que pone el programa al arrancar: un estilo sobre el de la plataforma que dibuja las flechas de los campos numéricos (grises donde no se puede ir) y la fila elegida con una barra de 3 px a 3:1; la pestaña activa con una línea de 2 px a 3:1 en las dos hojas; los rótulos apagados de la barra a 4,5:1 (`toggle_off`) y con borde. Lo pide OGR InfraBlock (R01-28) |
| [016 — La casilla numérica dice por qué rechaza, y lo que muestra es lo que vale](../features/016-casilla-que-dice-lo-que-vale/spec.md) | 0.2.8 (2026-12-23) | La coma no entra en `NumberBox` y se dice (`comma_refused`); tampoco la cifra que saca el número del rango o de los decimales; Intro corrige lo que no vale sin aceptar el diálogo; la regla propia de `scientific`. Nuevas: `PreciseNumberBox`, `number_columns`, `keep_value` y `kept_value` (los diálogos de contornos y de enganche ya no redondean al aceptar) y `ask_number`. Lo pide OGR Slip2D |
| [017 — Un botón de texto se ve como un botón](../features/017-borde-de-los-botones-de-texto/spec.md) | 0.2.9 (2026-12-23) | Un `QToolButton` con texto fuera de una barra de herramientas lleva un borde a 3:1 o más en los dos temas y en todos sus estados, sin que el programa llame a nada; papel nuevo `button_border`. Lo pide OGR InfraBlock (R01-11) |
| [018 — El borde de los botones y de los campos se ve](../features/018-borde-de-botones-y-campos/spec.md) | 0.2.10 (2026-12-23) | El borde de un `QPushButton` y de un campo pasa de 1,9:1 a 3,61 y 4,10; el del botón por defecto y el del foco, en colores que se distinguen de él. Papeles `field_border` y `focus_border`. La pide la propietaria |
| [019 — Más paletas, el intervalo por su tamaño y una tabla de colores propia](../features/019-paletas-intervalo-y-tabla-propia/spec.md) | 0.2.11 (2026-12-25) | Turbo, Magma, Plasma, Cividis y Batlow; `interval_size`; la tabla propia, editada en el diálogo de contornos. Lo pide OGR SupraBlock (R02-28). |

## En curso

Nada. La spec 019, del 2026-12-25, está hecha.

## Pendiente de decidir

Lo que se encontró al hacer la 0.1.0 o al escribir las
[referencias de diseño](referencias-de-diseno.md) («Lo que falta»). Ninguno bloquea a FEM2D.

| Candidata | Qué es | Choca con |
|---|---|---|
| El control «Orthogonal window» | `SnapSettings.ortho_snap_angle_deg` no lo lee el motor: arreglarlo (ORTHO solo dentro de ese ángulo) o quitar el control. Igual en Slip2D | Regla 7; D-4 |
| Contraste AA del tema claro | `warning` y `accent` en 4,37:1 y 4,48:1; subirlos a 4,5:1 y el test con ellos. Cambia el aspecto de Slip2D cuando lo adopte. (`toggle_off`, hecho con la spec 015) | D-10 |
| El progreso con espera | Que `run_task` abra su diálogo pasado 1 s, no al arrancar | D-5 |
| Rampa de espaciado y escala tipográfica con nombre | Que los márgenes y los tamaños de letra de un diálogo salgan de `ogr_ui`, como los colores | D-2, D-3 |
| Estado vacío | Una pieza para «nada todavía», «sin resultados» y «no se pudo cargar» | D-13 |
| «Fit to results» | Que se deshabilite cuando los valores no son del campo elegido | D-4, D-9 |
| Traductores de Qt | Que `switch_qt_translator` borre el que quita (hoy queda uno muerto por cambio de idioma). Igual en Slip2D | — |
| El mínimo del espaciado de la rejilla | El diálogo de enganche pide `lo=1e-6` con 4 decimales, y Qt lo redondea a 0: se puede escribir un espaciado 0. Igual en Slip2D. Encontrado con la spec 005 | Regla 7; D-7 |
| La guarda del recolector con PySide6 6.12.1 | Desde la 6.12.1, shiboken destruye en el hilo principal lo que el recolector encuentra en otro hilo (el control de `test_gc_guard_v010` lo mide desde la 0.2.1). Ver si `gc_guard` sigue haciendo falta, y desde qué versión mínima de PySide6. Igual en Slip2D | — |
| Notas largas en diálogos estrechos | `hold_wrapped_height` mide a la anchura mínima: con una nota muy larga y una anchura mínima pequeña, la altura puede pasar de la pantalla | D-10 |
| Los diálogos de `ogr_ui` en la zona desplazable | Pasar los diálogos de enganche, contornos, preferencias y progreso a `hold_buttons` (spec 012, fuera de alcance) | D-10, D-11 |

## Para después

- La adopción por OGR Slip2D y por OGR Data, cuando sus sesiones lo decidan: lo que pidan para
  adoptarlo entra como spec aquí.
- Las piezas que FEM2D escriba sobre estas y que un segundo programa necesite igual (se mueven
  aquí, no se copian).
