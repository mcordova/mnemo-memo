## MODIFIED Requirements

### Requirement: Capicúas vecinos más cercanos
Cuando la parte numérica no es capicúa, el sistema SHALL calcular el capicúa
mayor estrictamente menor que el número (vecino inferior) y el capicúa menor
estrictamente mayor que el número (vecino superior), y SHALL mostrar la
diferencia absoluta respecto a cada uno. Si no existe capicúa inferior (número
cero o menor que 10, p. ej. `9`), el sistema SHALL indicar que no hay vecino
inferior.

El sistema SHALL exponer un parámetro de configuración `incrementar_magnitud`
cuyo valor por defecto es **NO**. Cuando está en **NO**, el sistema SHALL NO
incrementar el orden de magnitud al buscar el vecino superior: si el siguiente
capicúa superaría el número de dígitos de la parte numérica, el sistema SHALL
envolver al valor con la misma cantidad de dígitos, todos a cero (p. ej.
`9999` → `0000`). Cuando está en **SÍ**, el sistema SHALL permitir el incremento
de magnitud (p. ej. `9999` → `10001`).

El sistema SHALL calcular el número de dígitos a partir de la cadena de dígitos
original (conservando los ceros iniciales) y SHALL mostrar los vecinos con
relleno a ese ancho (`0000` en lugar de `0`).

#### Scenario: Número no capicúa con ambos vecinos
- **WHEN** la parte numérica es `1234`
- **THEN** el vecino inferior es `1221` (diferencia `13`) y el vecino superior es `1331` (diferencia `97`)

#### Scenario: Número sin vecino inferior
- **WHEN** la parte numérica es `9`
- **THEN** no existe vecino inferior y el vecino superior envuelve a `0` (misma cantidad de dígitos, todos a cero; diferencia `9`)

#### Scenario: Vecino inferior igual al número
- **WHEN** la parte numérica es `123` y se busca el capicúa más cercano por debajo
- **THEN** el vecino inferior es `121` (diferencia `2`) y el vecino superior es `131` (diferencia `8`)

#### Scenario: Envoltorio sin cambio de magnitud
- **WHEN** la parte numérica es `9999` y `incrementar_magnitud` está en **NO**
- **THEN** el vecino superior envuelve a `0000` (misma cantidad de dígitos, todos a cero)

#### Scenario: Incremento de magnitud permitido
- **WHEN** la parte numérica es `9999` y `incrementar_magnitud` está en **SÍ**
- **THEN** el vecino superior es `10001`

#### Scenario: Ancho con ceros iniciales
- **WHEN** la parte numérica es `0999` (4 dígitos) y `incrementar_magnitud` está en **NO**
- **THEN** el vecino superior es `1001` (misma cantidad de dígitos, sin envoltorio) y se muestra como `1001`
