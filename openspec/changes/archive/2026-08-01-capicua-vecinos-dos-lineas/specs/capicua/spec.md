## MODIFIED Requirements

### Requirement: Capicúas vecinos más cercanos
Cuando la parte numérica no es capicúa, el sistema SHALL calcular el capicúa
mayor estrictamente menor que el número (vecino inferior) y el capicúa menor
estrictamente mayor que el número (vecino superior), y SHALL mostrar la
diferencia respecto a cada uno: negativa para el vecino inferior (p. ej. `-13`)
y positiva para el superior (p. ej. `97`). Si no existe capicúa inferior (número
cero o menor que 10, p. ej. `9`), el sistema SHALL indicar que no hay vecino
inferior.

El sistema SHALL mostrar el vecino anterior (inferior) y el posterior (superior)
en dos líneas separadas, y SHALL resaltar el vecino más cercano, es decir, el de
menor diferencia en valor absoluto. El resaltado SHALL ser sutil: en la web con
una clase de estilo y en el CLI con color cuando el terminal lo soporte (salida
no redirigida). En caso de empate, el sistema SHALL resaltar el vecino anterior.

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
- **THEN** el vecino inferior es `1221` (diferencia `-13`) y el vecino superior es `1331` (diferencia `97`)

#### Scenario: Número sin vecino inferior
- **WHEN** la parte numérica es `9`
- **THEN** no existe vecino inferior y el vecino superior envuelve a `0` (misma cantidad de dígitos, todos a cero; diferencia `9`)

#### Scenario: Vecino inferior igual al número
- **WHEN** la parte numérica es `123` y se busca el capicúa más cercano por debajo
- **THEN** el vecino inferior es `121` (diferencia `-2`) y el vecino superior es `131` (diferencia `8`)

#### Scenario: Vecinos en dos líneas
- **WHEN** la parte numérica no es capicúa
- **THEN** el vecino anterior y el posterior se muestran en dos líneas separadas

#### Scenario: Diferencia negativa del vecino anterior
- **WHEN** se muestra el vecino anterior `1221` con diferencia `13`
- **THEN** la diferencia se muestra como `-13`

#### Scenario: Resaltado del vecino más cercano (anterior)
- **WHEN** la parte numérica es `1234` (inferior `1221` con diferencia `13`, superior `1331` con diferencia `97`)
- **THEN** se resalta el vecino anterior `1221`, por ser el de menor diferencia en valor absoluto

#### Scenario: Resaltado del vecino más cercano (superior)
- **WHEN** la parte numérica es `1299` (inferior `1221` con diferencia `78`, superior `1331` con diferencia `32`)
- **THEN** se resalta el vecino posterior `1331`, por ser el de menor diferencia en valor absoluto

#### Scenario: Sin vecino anterior se resalta el posterior
- **WHEN** la parte numérica es `09` (número menor que 10 con ceros iniciales, no capicúa) y no existe vecino inferior
- **THEN** solo se muestra el vecino posterior `11` (diferencia `2`) y se resalta

#### Scenario: Envoltorio sin cambio de magnitud
- **WHEN** la parte numérica es `9999` y `incrementar_magnitud` está en **NO**
- **THEN** el vecino superior envuelve a `0000` (misma cantidad de dígitos, todos a cero)

#### Scenario: Incremento de magnitud permitido
- **WHEN** la parte numérica es `9999` y `incrementar_magnitud` está en **SÍ**
- **THEN** el vecino superior es `10001`

#### Scenario: Ancho con ceros iniciales
- **WHEN** la parte numérica es `0999` (4 dígitos) y `incrementar_magnitud` está en **NO**
- **THEN** el vecino superior es `1001` (misma cantidad de dígitos, sin envoltorio) y se muestra como `1001`
