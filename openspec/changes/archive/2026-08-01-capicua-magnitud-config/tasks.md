## 1. Lógica Python

- [x] 1.1 Añadir a `vecino_superior(n, largo=None, incrementar_magnitud=False)` el envoltorio: si el resultado supera `largo` dígitos y no se permite incrementar, devolver `0`
- [x] 1.2 Mantener la verificación por fuerza bruta (0..500) en ambos modos: sin incremento no hay resultados con más dígitos que `largo`

## 2. Tests unitarios Python

- [x] 2.1 Actualizar `tests/test_capicua.py`: `9` → superior envuelve a `0` (diferencia `9`); envoltorio `9999` → `0`; incremento permitido `vecino_superior(9999, incrementar_magnitud=True)` → `10001`
- [x] 2.2 Añadir casos de ancho con ceros iniciales: `vecino_superior(999, largo=4)` → `1001`; `vecino_superior(99, largo=2)` → `0`
- [x] 2.3 `make test` en verde con los tests actualizados

## 3. CLI

- [x] 3.1 Leer `MNEMO_CAPICUA_INCREMENTAR_MAGNITUD` (1/true/yes → SÍ; por defecto NO) en `cli/mnemo.py`
- [x] 3.2 Pasar `largo=len(digitos)` e `incrementar_magnitud` a `vecino_superior` y mostrar los vecinos con `zfill(largo)` (`0000` en el envoltorio)
- [x] 3.3 Añadir casos a `tests/test_cli.py`: con y sin la variable de entorno, sin regresión en salidas existentes

## 4. Frontend

- [x] 4.1 Actualizar `static/capicua.js`: `INCREMENTAR_MAGNITUD = false` y espejo de `vecinoSuperior(n, largo, incrementarMagnitud)` con el mismo envoltorio
- [x] 4.2 En `static/app.js`, pasar el ancho de la parte numérica y mostrar los vecinos rellenados a ese ancho
- [x] 4.3 Actualizar `tests/smoke_capicua.js` con la misma matriz (envoltorio, incremento permitido, ancho con ceros) y ejecutarlo con Node

## 5. Documentación

- [x] 5.1 Documentar `MNEMO_CAPICUA_INCREMENTAR_MAGNITUD` en `README.md` y `AGENT_RULES.md`

## 6. Verificación final

- [x] 6.1 `make lint`, `make test` y `make test-spec` en verde
- [x] 6.2 Comprobación manual con `make serve`: `1234 BCD` (vecinos con ancho) y CLI con/ sin `MNEMO_CAPICUA_INCREMENTAR_MAGNITUD`
