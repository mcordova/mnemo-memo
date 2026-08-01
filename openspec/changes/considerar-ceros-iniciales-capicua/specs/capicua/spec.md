## MODIFIED Requirements

### Requirement: Detección de capicúa
El sistema SHALL determinar si la parte numérica es capicúa (la secuencia de
dígitos se lee igual de izquierda a derecha que de derecha a izquierda) y
SHALL devolver el resultado de esa comprobación. El sistema SHALL evaluar la
capicúa sobre la cadena de dígitos original, conservando los ceros iniciales,
de modo que `0550` sea capicúa aunque su valor entero `550` no lo sea. El
sistema SHALL exponer un parámetro `considerar_ceros_iniciales` cuyo valor por
defecto es **SÍ**: cuando está en **NO**, el sistema SHALL ignorar los ceros
iniciales y juzgar la capicúa sobre el valor entero (p. ej. `0550` deja de ser
capicúa porque `550` no lo es).

#### Scenario: Número capicúa
- **WHEN** la parte numérica es `1221`
- **THEN** el análisis indica que es capicúa

#### Scenario: Número no capicúa
- **WHEN** la parte numérica es `1234`
- **THEN** el análisis indica que no es capicúa

#### Scenario: Un solo dígito
- **WHEN** la parte numérica es `5`
- **THEN** el análisis indica que es capicúa

#### Scenario: Ceros iniciales como palíndromo
- **WHEN** la parte numérica es `0550`
- **THEN** el análisis indica que es capicúa, porque la cadena `0550` se lee igual al revés

#### Scenario: Número sin ceros iniciales no capicúa
- **WHEN** la parte numérica es `550`
- **THEN** el análisis indica que no es capicúa

#### Scenario: Sin considerar los ceros iniciales
- **WHEN** la parte numérica es `0550` y `considerar_ceros_iniciales` está en **NO**
- **THEN** el análisis indica que no es capicúa, porque equivale al valor `550`
