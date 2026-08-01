## Why

La matrícula española es `1234 BCD`: una parte numérica (4 dígitos) y una parte
de letras. Cuando el usuario busca su matrícula completa, la parte numérica se
descarta y solo se analizan las letras. Es un detalle que llama la atención y
ayuda a memorizar: si los números son capicúa (p. ej. `1221`, `12321`) o están
cerca de serlo. Hoy la app no dice nada de eso, y es información valiosa para el
propósito mnemotécnico del proyecto.

## What Changes

- Nueva función de análisis que extrae la parte numérica de una cadena de texto
  dada (la matrícula completa como `1234 BCD`) y comprueba si el número es
  capicúa.
- Si es capicúa: el resultado se resalta con color e icono de celebración.
- Si no es capicúa: se calcula el capicúa más cercano por debajo y por encima,
  y se muestra la diferencia (distancia) respecto a cada uno.
- Se expone el análisis en el frontend (página de inicio) y en el CLI.
- No se modifica el comportamiento de la búsqueda mnemotécnica ni del contrato
  de `/api/v1/mnemo/{letters}` ni `/api/v1/plates/{plate}`.

## Capabilities

### New Capabilities

- `capicua`: análisis de la parte numérica de una cadena de texto (matrícula)
  para detectar si es capicúa; si no lo es, cálculo del capicúa más cercano por
  debajo y por encima con su diferencia.

### Modified Capabilities

_(ninguna)_

## Impact

- `static/index.html` y `static/app.js`: muestra el análisis de capicúa junto al
  resultado mnemotécnico.
- `cli/mnemo.py`: nueva salida en consola con el análisis de capicúa (con color
  cuando el terminal lo soporta).
- Tests: nuevas pruebas unitarias para el cálculo de capicúa y sus vecinos más
  cercanos, y pruebas de CLI/frontend según corresponda.
- Sin cambios en `spec/openapi.yaml` ni en `app/main.py` (el análisis es
  derivable en el cliente); si finalmente se expone vía API, se declarará en el
  spec antes de implementar.
