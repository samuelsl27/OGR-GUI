# Plan 010 — El buscador de órdenes: palabras de búsqueda y la lupa que sigue al tema

Sin código. Cada apartado dice qué RF cubre.

## Lo que se encontró al leer el código y al probarlo

Probado el 2026-12-17 con el `.venv` del repositorio, sin pantalla, en un borrador fuera del repositorio:

- `matching` compara cada palabra escrita con cada nombre por separado (el del idioma activo y los ingleses): una
  palabra no puede estar en un nombre y otra en otro (`test_a_word_must_be_in_one_name_not_spread_over_two`). Las
  palabras de búsqueda se juntan a cada nombre, no a todos a la vez, para no romper eso.
- `apply_theme` pone la paleta y después la hoja; `current_theme()` lee la hoja, así que el color del icono solo es
  el del tema nuevo **después** de las dos. Una ventana y su buscador, enseñados o no, reciben `StyleChange` y
  `PaletteChange` (el oscuro manda primero la hoja; el claro, primero la paleta): rehacer el icono en el mismo
  evento lo haría a veces con el color del tema anterior.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| La propiedad se llama `search_words` (constante `SEARCH_WORDS`, junto a `TR_KEY`). Un texto, o una lista o tupla de textos; cada texto puede tener varias palabras | Un texto separado por comas: obliga a escapar las comas y a partir antes de traducir | RF-1, RF-2 |
| `CommandEntry` gana `words: tuple = ()`: cada texto en inglés y su `tr()`, sin `&` y sin repetir. `names` no cambia: es lo que se enseña y lo que da `ogr_ui.testing.commands` | Meterlas en `english`: saldrían en `names` y en la ayuda de la fila | RF-3, RF-7 |
| Un valor que no es texto ni lista de textos, o que se queda vacío al limpiarlo, da `words == ()`. En una lista se ignoran los elementos que no son texto o están vacíos | Fallar: un programa con una propiedad mal puesta perdería el buscador entero | RF-9 |
| En `matching`, después de los rangos 0–3 de la spec 007, el rango 4: para algún nombre, toda palabra escrita está en ese nombre o en las palabras de búsqueda, plegado como el nombre, y no todas en el nombre. Sin la tolerancia de la última letra en las palabras de búsqueda | Darle el rango del nombre: una acción con «CSV» en sus palabras subiría por encima de las que lo tienen en su nombre | RF-4, RF-5, RF-6 |
| Lo deshabilitado no cambia: el rango 4 no mira si está habilitada | — | RF-8 |
| El *status tip* no entra en ningún rango | — | RF-10 |
| La lupa: `CommandSearch.changeEvent` atiende `StyleChange` y `PaletteChange` y arranca un `QTimer` suyo de un disparo a 0 ms; al saltar, `action.setIcon(icon("find_command"))`. Varios eventos seguidos dan un solo cambio | Una señal nueva en `ogr_ui.themes`: no la oiría un programa que ponga la hoja o la paleta por su cuenta; rehacerlo en el evento mismo: a veces con el tema anterior (arriba) | RF-11, RF-12 |

## Módulos

- `ogr_ui/command_search.py` — `SEARCH_WORDS`, `_search_words`, `CommandEntry.words`, el rango 4 y la lupa.
- `ogr_ui/testing/commands.py` — nada: lee `names`.
- `ogr_ui/i18n/es.py` — nada: no hay textos visibles nuevos.

## Interfaces

```text
from ogr_ui.command_search import SEARCH_WORDS
act = QAction(tr("Import Joints..."), window)
act.setProperty(SEARCH_WORDS, ["CSV", "stereonet"])   # o "CSV stereonet"
# y en el diccionario del programa: "stereonet": "estereográfica"
```

## Compatibilidad

**Compatible** (0.2.4). Una acción sin `search_words` se busca y se ordena igual que en la 0.2.3.

## Estrategia de tests

En `tests/test_command_search_v021.py`, dos clases nuevas, con la ventana del test y su español:

- `TestSearchWords`: un texto y una lista; en español por su traducción y por el inglés; mezcla de nombre y
  palabras; después de los rangos 0–3 (también el de la última letra); no salen en `names` ni en la ayuda de la
  fila; una deshabilitada, con su motivo; valores malos ignorados; sin la última letra en las palabras; el *status
  tip* no encuentra nada.
- `TestTheIconFollowsTheTheme`: la luminosidad media de los píxeles opacos de la lupa de 32 × 32, de claro a oscuro
  y vuelta, enseñada la ventana y sin enseñar; y la imagen igual a la de un icono creado ya en ese tema.

## Riesgos

- Una palabra de búsqueda corta («de», «a») encontraría mucho: es del programa elegirlas; el changelog lo dice.
