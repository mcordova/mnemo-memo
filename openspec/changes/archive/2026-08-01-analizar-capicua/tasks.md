## 1. Lógica Python

- [x] 1.1 Crear `app/capicua.py` con funciones puras: `extraer_digitos(texto)`, `es_capicua(n)`, `vecino_inferior(n)`, `vecino_superior(n)` (construcción por reflejo de la mitad, sin escaneo lineal)
- [x] 1.2 Cubrir casos límite: cadena sin dígitos → sin parte numérica; ceros iniciales (`0123` → `123`); un solo dígito (es capicúa); `n < 10` → sin vecino inferior

## 2. Tests unitarios Python

- [x] 2.1 Crear `tests/test_capicua.py` con la matriz de escenarios de `specs/capicua/spec.md` (detección, vecinos `1234`→`1221`/`1331`, `9`→sin inferior/`11`, `123`→`121`/`131`)
- [x] 2.2 `make test` en verde con los tests nuevos

## 3. CLI

- [x] 3.1 Mostrar el análisis de capicúa en `cli/mnemo.py` (modos HTTP y `--offline`) a partir de la parte numérica de la matrícula
- [x] 3.2 Resaltar con color ANSI solo cuando la salida es un terminal (`stdout.isatty()`); texto plano si la salida está redirigida
- [x] 3.3 Añadir casos a `tests/test_cli.py`: salida capicúa con color (terminal simulado) y sin color (redirigida)

## 4. Frontend

- [x] 4.1 Crear `static/capicua.js` con el mismo algoritmo (espejo isomórfico de `app/capicua.py`)
- [x] 4.2 Cargar `static/capicua.js` antes de `app.js` en `static/index.html`
- [x] 4.3 Pintar el panel de análisis en `app.js`: capicúa → resaltado en color con icono `🎉`; no capicúa → vecino inferior y superior con sus diferencias
- [x] 4.4 Añadir la clase de resaltado a `static/style.css` (sin librerías)
- [x] 4.5 Smoke del espejo JS con Node (si está disponible) usando la misma matriz de casos

## 5. Verificación final

- [x] 5.1 `make lint`, `make test` y `make test-spec` en verde
- [x] 5.2 Comprobación manual: búsqueda web de `123321 BCD` (celebración) y `1234 BCD` (vecinos) en `make serve`
