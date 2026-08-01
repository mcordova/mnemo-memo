# capicua-vecinos-dos-lineas

## Why

Cuando una matrícula no es capicúa, la web y el CLI muestran el vecino anterior y
el posterior en una sola línea y con diferencias siempre positivas, sin indicar
cuál de los dos está más cerca. Para que la ayuda mnemotécnica sea más clara, se
propone mostrar cada vecino en su propia línea, con la diferencia del vecino
anterior como número negativo, y resaltar sutilmente el vecino más cercano (el
de menor diferencia en valor absoluto).

## What Changes

- En la web (`static/app.js`) y el CLI (`cli/mnemo.py`), el resultado «no es
  capicúa» muestra el vecino anterior (inferior) y el posterior (superior) en
  **dos líneas separadas**.
- La diferencia del vecino anterior se muestra como **número negativo**
  (p. ej. `-13`); la del posterior se mantiene positiva (p. ej. `97`).
- Se **resalta** el vecino más cercano (menor diferencia en valor absoluto): en
  la web con una clase de estilo sutil; en el CLI con color cuando el terminal
  lo soporte. En caso de empate se resalta el vecino anterior.
- No cambia el cálculo de los vecinos ni el contrato de la API; solo su
  presentación.

## Capabilities

### Modified Capabilities

- `capicua`: cambia la presentación de los vecinos en el requisito «Capicúas
  vecinos más cercanos» (dos líneas, diferencia negativa del anterior, resaltado
  del más cercano).

## Impact

- `static/app.js`: `renderCapicua` (dos líneas, diferencia negativa, clase
  `.cercano`).
- `static/style.css`: estilos de las líneas de vecinos y del resaltado sutil.
- `cli/mnemo.py`: `_print_capicua` (dos líneas, diferencia negativa, color en el
  más cercano).
- Pruebas: `tests/test_cli.py` (formato de salida) y smoke del frontend
  (`tests/smoke_capicua.js`).
- Sin cambios en `spec/openapi.yaml` ni en `app/main.py`.
