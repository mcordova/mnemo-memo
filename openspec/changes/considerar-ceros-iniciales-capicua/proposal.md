## Why

La evaluación de capicúa trabaja sobre el valor entero e ignora los ceros
iniciales: `0550` no se considera capicúa porque `550` no lo es. En una
matrícula los dígitos son una cadena, así que la evaluación debería ser tipo
palíndromo en palabras: `0550` sí es capicúa (se lee igual al revés).

## What Changes

- Añadir el parámetro `considerar_ceros_iniciales` (por defecto **SÍ**) a la
  evaluación de capicúa: cuando está en **SÍ**, la capicúa se juzga sobre la
  cadena de dígitos original (ceros iniciales incluidos), de modo que `0550` es
  capicúa. Cuando está en **NO**, se juzga sobre el valor entero (`550`), como
  hasta ahora.
- Actualizar el análisis (CLI y frontend) para evaluar la capicúa sobre la
  cadena de dígitos, usando el valor por defecto (SÍ).

## Capabilities

### New Capabilities
<!-- Ninguna -->

### Modified Capabilities
- `capicua`: la detección de capicúa considera por defecto los ceros iniciales
  de la cadena de dígitos.

## Impact

- `app/capicua.py`: `es_capicua` acepta la cadena de dígitos y el nuevo parámetro.
- `static/capicua.js`: `esCapicua` y `analizarCapicua`.
- `cli/mnemo.py`: `_print_capicua` evalúa sobre la cadena de dígitos.
- `tests/test_capicua.py`, `tests/test_cli.py`, `tests/smoke_capicua.js`.
