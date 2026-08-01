## Why

Al buscar el siguiente capicúa hacia arriba, el resultado puede cruzar el orden
de magnitud: desde `9999` (4 dígitos) el siguiente capicúa es `10001` (5
dígitos). Para un ancho fijo como la parte numérica de una matrícula (4 dígitos,
con ceros iniciales) ese salto es inválido: después de `9999` la secuencia sigue
por `0000`, no por `10001`. Hace falta un parámetro de configuración que decida
si se permite incrementar el orden de magnitud, con valor por defecto **NO**
(no incrementar), para poder aplicarlo a matrículas.

## What Changes

- Nuevo parámetro de configuración `incrementar_magnitud` (por defecto **NO** /
  `False`) en el análisis de capicúa.
- `vecino_superior` acepta el parámetro y, cuando está en **NO** y el siguiente
  capicúa superaría el número de dígitos de la parte numérica, envuelve al valor
  con la misma cantidad de dígitos, todos a cero (`9999` → `0000`). Con **SÍ**,
  se permite el incremento (`9999` → `10001`).
- El ancho se toma de la cadena de dígitos original (preserva ceros iniciales:
  `0999` tiene 4 dígitos), y los vecinos se muestran con relleno al ancho
  (`0000` en vez de `0`).
- CLI: la configuración se lee de la variable de entorno
  `MNEMO_CAPICUA_INCREMENTAR_MAGNITUD` (por defecto sin valor = **NO**).
- Frontend: constante de configuración en `static/capicua.js`, por defecto **NO**.
- Con 1 solo dígito todo es capicúa (no se muestran vecinos en la UI), pero la
  función se comporta igual: sin permiso de incremento, el siguiente capicúa
  hacia arriba de `9` envuelve a `0`.

## Capabilities

### New Capabilities

_(ninguna)_

### Modified Capabilities

- `capicua`: cambia el requisito «Capicúas vecinos más cercanos» — nuevo
  parámetro de configuración que evita incrementar el orden de magnitud (por
  defecto NO) con envoltorio a `0000`; se actualiza el escenario de `9` (el
  vecino superior pasa a envolver a `0`) y se añaden escenarios de envoltorio e
  incremento permitido.

## Impact

- `app/capicua.py` — `vecino_superior(n, largo=..., incrementar_magnitud=False)`.
- `static/capicua.js` — espejo isomórfico con la misma configuración.
- `cli/mnemo.py` — lectura de `MNEMO_CAPICUA_INCREMENTAR_MAGNITUD` y vecinos con
  relleno al ancho de la parte numérica.
- `static/app.js` — mostrar vecinos con relleno al ancho (incluido `0000`).
- Tests: `tests/test_capicua.py`, `tests/smoke_capicua.js` y `tests/test_cli.py`
  con los casos de envoltorio e incremento permitido.
- Documentación de la variable de entorno en `README.md` y `AGENT_RULES.md`.
