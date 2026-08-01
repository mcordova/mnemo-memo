# capicua-vecinos-dos-lineas — Design

## Goal

Que el resultado «no es capicúa» muestre el vecino anterior y el posterior en dos
líneas, con la diferencia del anterior como número negativo, y que se resalte
sutilmente el vecino más cercano (menor valor absoluto de la diferencia). Aplica
por igual a la web y al CLI.

## Decisions

### El cálculo no cambia
`analizarCapicua` (`static/capicua.js`) y `app/capicua.py` siguen devolviendo
diferencias positivas (`difInferior`, `difSuperior`). El signo negativo del
vecino anterior es solo una decisión de presentación en los renderizadores:
`renderCapicua` (web) y `_print_capicua` (CLI).

### Web: dos líneas con clase de resaltado
En `static/app.js`, `renderCapicua` reemplaza el armado de `partes` por dos
líneas contenedoras:

- Línea anterior: `por abajo <strong>{inferior}</strong> (diferencia -{difInferior})`.
- Línea posterior: `por arriba <strong>{superior}</strong> (diferencia {difSuperior})`.

Cada línea recibe una clase común (p. ej. `vecino-linea`) y la línea del vecino
más cercano recibe además `cercano`. Si no hay vecino inferior, se muestra una
sola línea (`sin vecino inferior por abajo`) con la clase `cercano` en la línea
del posterior.

Selección del más cercano: `Math.abs(difInferior) <= difSuperior`
(con `difInferior === null` → gana el superior). El empate resalta el anterior,
como decide el spec.

### CSS: resaltado sutil
En `static/style.css`, dentro del bloque `.capicua`:

- `.capicua .vecinos` apila las líneas (`display: flex; flex-direction: column;`).
- `.vecino-linea` es el estilo por defecto de cada línea.
- `.vecino-linea.cercano` aplica un resaltado sutil: fondo tenue y borde
  izquierdo acentuado (usa la variable de acento existente).

### CLI: dos líneas y color
En `cli/mnemo.py`, `_print_capicua` pasa a imprimir:

```
Números: 1234  No es capicúa.
  por abajo 1221 (diferencia -13)
  por arriba 1331 (diferencia 97)
```

La línea del vecino más cercano se envuelve con `_color()` (verde) cuando el
terminal lo soporta; con salida redirigida no hay códigos de color (comportamiento
ya cubierto por el requisito «Análisis de capicúa en el CLI»). La diferencia del
anterior se imprime con signo negativo. Si no hay vecino inferior, se imprime la
línea `sin vecino inferior por abajo` y se resalta el posterior.

## Files touched

- `static/app.js` — `renderCapicua` (dos líneas + `cercano`).
- `static/style.css` — `.vecinos`, `.vecino-linea`, `.vecino-linea.cercano`.
- `cli/mnemo.py` — `_print_capicua` (dos líneas, signo, `_color` en el más cercano).
- `tests/test_cli.py` — formato de salida actualizado.
- `tests/smoke_capicua.js` — smoke del frontend actualizado.

## Out of scope

- Cálculo de vecinos y diferencias (`app/capicua.py`, `static/capicua.js`).
- API (`spec/openapi.yaml`, `app/main.py`).
- Requisito «Resaltado visual cuando es capicúa» (no se toca).
