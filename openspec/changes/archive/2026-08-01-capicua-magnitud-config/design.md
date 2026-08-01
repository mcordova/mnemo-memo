## Context

Ver `proposal.md` — Why. El análisis de capicúa vive en el cliente (`app/capicua.py`
para el CLI, espejo `static/capicua.js` para el frontend), con `vecino_superior`
por construcción (reflejo de la mitad). El comportamiento actual de `vecino_superior`
puede cruzar el orden de magnitud (`9999` → `10001`), inválido para el ancho fijo
de una matrícula. La UI solo muestra vecinos para números **no** capicúa; los
números de todos los dígitos iguales (`9999`, `99`) son capicúa, así que el
envoltorio se ejerce a nivel de función y de futura navegación «siguiente
capicúa», no en el panel actual.

## Goals / Non-Goals

**Goals:**

- Parámetro de configuración `incrementar_magnitud` con valor por defecto **NO**.
- Envolver al siguiente capicúa hacia arriba dentro del ancho (`9999` → `0000`)
  cuando no se permite incrementar.
- Ancho derivado de la cadena de dígitos original (ceros iniciales incluidos) y
  vecinos mostrados con relleno a ese ancho.
- Mismo comportamiento en Python y JS, con la misma matriz de pruebas.

**Non-Goals:**

- No cambiar la detección de capicúa ni los vecinos hacia abajo.
- No añadir navegación «siguiente capicúa» en la UI (el envoltorio queda
  disponible en las funciones; un futuro botón podría usarlo).
- No tocar la API ni `spec/openapi.yaml`.

## Decisions

**1. Firma: `vecino_superior(n, largo=None, incrementar_magnitud=False)`.**

- `largo` es el ancho (número de dígitos) de la parte numérica original; si no
  se indica, usa `len(str(n))`.
- `incrementar_magnitud=False` por defecto. Si el resultado constructivo supera
  `largo` dígitos y no se permite incrementar, se devuelve `0`.
- *Alternativa descartada*: módulo/config global mutable — peor testabilidad y
  divergencia Python/JS. Parámetro puro + lectura explícita en los clientes.

**2. El ancho sale de la cadena de dígitos, no del entero.**

`extraer_digitos("0999 BCD")` → `"0999"` (4 dígitos). El CLI y el frontend pasan
`largo=len(digitos)`. Así `0999` (n=999) → siguiente `1001` (4 dígitos, sin
envoltorio) se muestra `1001`, y `9999` envuelve a `0000`.

**3. Relleno de vecinos al ancho.**

`str(vecino).zfill(largo)` al mostrar (`0000`, `0121`, `1001`). Sin relleno el
envoltorio perdería los ceros y contradiría «se continua desde 0000».

**4. Configuración en el CLI: variable de entorno.**

`MNEMO_CAPICUA_INCREMENTAR_MAGNITUD` (valores: `1`/`true`/`yes` → **SÍ**;
ausente u otro → **NO**), siguiendo el patrón de `MNEMO_PORT`, `MNEMO_DB`, etc.
Se documenta en `README.md` y `AGENT_RULES.md`.

**5. Configuración en el frontend: constante en `capicua.js`.**

`const INCREMENTAR_MAGNITUD = false;` espejada por `app.js`, que la usa al
calcular vecinos. Sin build step ni librerías.

**6. Caso de 1 dígito.**

`9` es capicúa → en la UI nunca pide vecinos. A nivel de función,
`vecino_superior(9)` con **NO** da `11` (2 dígitos > 1) → envuelve a `0`
(mostrado `0`). Esto cambia el escenario `9 → 11` del spec archivado; el delta
lo actualiza y el test de `tests/test_capicua.py` se ajusta en consecuencia.

## Risks / Trade-offs

- **Cambio de comportamiento en `9 → 11`** → cambio consciente y declarado en el
  delta del spec; los tests se actualizan al nuevo escenario.
- **Configuración sin efecto visible hoy en la UI** (los números `99…9` son
  capicúa y no muestran vecinos) → el parámetro queda como contrato de función
  para matrículas y futura navegación; se prueba a nivel unitario y con la
  variable de entorno del CLI.
- **Divergencia Python/JS** → matriz de casos idéntica en `tests/test_capicua.py`
  y `tests/smoke_capicua.js` (Node), misma constante por defecto.
- **Relleno cambia la presentación de vecinos con ceros iniciales** (p. ej.
  `0123` → inferior `0121` en vez de `121`) → es coherente con el formato de
  matrícula y se cubre con tests de ancho.

## Migration Plan

Sin migración de datos ni de contrato API. El parámetro por defecto **NO**
preserva el comportamiento de matrículas. Rollback: revertir el cambio en
`app/capicua.py`, `static/capicua.js`, `cli/mnemo.py` y `static/app.js`; la
variable de entorno nueva se ignora si se elimina la lectura.
