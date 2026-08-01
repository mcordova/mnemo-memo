## Context

La evaluación de capicúa parte de la cadena de dígitos extraída del texto, pero
la comprobación se hace sobre el valor entero (`int(digitos)` en Python,
`Number(digitos)` en JS), perdiendo los ceros iniciales. Los vecinos y el ancho
de presentación ya trabajan con la cadena original (ver cambio
`capicua-magnitud-config`). Ver proposal.md - Why.

## Goals / Non-Goals

**Goals:**
- Que la detección de capicúa juzgue por defecto la cadena de dígitos original
  (ceros iniciales incluidos).
- Parámetro `considerar_ceros_iniciales` (default **SÍ**) para optar por la
  evaluación entera (ceros iniciales ignorados).
- Mantener intactos los vecinos y el cálculo de diferencias.

**Non-Goals:**
- No cambiar los vecinos capicúa (siguen siendo palíndromos enteros mostrados
  con relleno al ancho).
- No exponer el parámetro como configuración en CLI/frontend (decisión del
  usuario: solo parámetro de función).

## Decisions

- **`es_capicua` acepta cadena de dígitos o entero y añade el parámetro.**
  `es_capicua(valor, considerar_ceros_iniciales=True)`: con **SÍ** compara la
  cadena tal cual (los ceros iniciales cuentan); con **NO** quita los ceros
  iniciales antes de comparar. Para un entero la cadena nunca tiene ceros
  iniciales, así que el parámetro solo es observable con cadenas (el caso de la
  matrícula). Alternativa descartada: crear una función nueva separada para la
  cadena — el usuario pidió un parámetro sobre la evaluación existente.
- **El análisis pasa la cadena de dígitos, no el entero.**
  `_print_capicua` (CLI) y `analizarCapicua` (JS) llaman a `es_capicua(digitos)`
  con el valor por defecto (**SÍ**), de modo que `0550` se reconoce capicúa.
- **Vecinos sin cambios.** `vecino_inferior`/`vecino_superior` operan sobre el
  entero y su presentación ya usa `zfill`/`padStart` al ancho; la detección
  previa decide si se muestran o no.

## Risks / Trade-offs

- [Cambio de comportamiento observable: matrículas como `0550` pasan a declararse capicúa] → Es el objetivo del cambio y está documentado en el delta; el parámetro permite la evaluación antigua si se desea.
- [Cadenas con muchos ceros como `0000` se vuelven capicúa] → Correcto por definición (palíndromo de dígitos); no afecta a vecinos porque no se muestran al ser capicúa.
