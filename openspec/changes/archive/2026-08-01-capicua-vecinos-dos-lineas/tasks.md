# capicua-vecinos-dos-lineas — Tasks

- [x] Task 1: Actualizar `renderCapicua` en `static/app.js` para mostrar dos líneas
      (`por abajo` con diferencia negativa y `por arriba` con diferencia positiva),
      aplicar la clase `cercano` al vecino más cercano (empate → anterior) y manejar
      el caso sin vecino inferior (una sola línea, resaltado del posterior).
- [x] Task 2: Añadir en `static/style.css` los estilos `.vecinos`, `.vecino-linea` y
      `.vecino-linea.cercano` (resaltado sutil: fondo tenue y borde izquierdo
      acentuado) dentro del bloque `.capicua`.
- [x] Task 3: Actualizar `_print_capicua` en `cli/mnemo.py` para imprimir el anterior
      y el posterior en dos líneas, con la diferencia del anterior como número
      negativo y con `_color()` en la línea del más cercano.
- [x] Task 4: Actualizar `tests/test_cli.py` al nuevo formato de salida (dos líneas,
      diferencia `-13`/`97`, caso sin vecino inferior y caso redirigido sin color).
- [x] Task 5: Actualizar el smoke del frontend (`tests/smoke_capicua.js`) para
      comprobar las dos líneas, la diferencia negativa y la clase `cercano`.
- [x] Task 6: Ejecutar `make lint` y `make test` y comprobar que pasan.
