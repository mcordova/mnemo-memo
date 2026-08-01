## 1. Lógica Python

- [x] 1.1 Actualizar `es_capicua(valor, considerar_ceros_iniciales=True)` en `app/capicua.py` para aceptar cadena o entero: con **SÍ** compara la cadena tal cual; con **NO** quita los ceros iniciales antes de comparar
- [x] 1.2 Actualizar `cli/mnemo.py` (`_print_capicua`) para evaluar `es_capicua(digitos)` con el default (**SÍ**)

## 2. Frontend

- [x] 2.1 Actualizar `esCapicua(valor, considerarCerosIniciales = true)` en `static/capicua.js` y hacer que `analizarCapicua` evalúe sobre `digitos` (no el entero)

## 3. Tests

- [x] 3.1 Añadir en `tests/test_capicua.py`: `es_capicua("0550")` es `True`, `es_capicua("550")` es `False`, `es_capicua("0550", considerar_ceros_iniciales=False)` es `False`; mantener los casos enteros existentes
- [x] 3.2 Añadir en `tests/test_cli.py`: `0550 BCD` muestra «Capicúa!» (y no vecinos)
- [x] 3.3 Añadir en `tests/smoke_capicua.js`: `esCapicua("0550")` es `true`, `esCapicua("550")` es `false`, `esCapicua("0550", false)` es `false`, y `analizarCapicua("0550 BCD").capicua` es `true`

## 4. Verificación

- [x] 4.1 `make lint` y `make test` en verde
- [x] 4.2 Comprobación manual con `make serve`: `0550 BCD` se muestra capicúa; `550 BCD` muestra vecinos
