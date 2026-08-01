# capicua Specification

## Purpose

Detecta si la parte numérica de una matrícula (o cadena de texto dada) es
capicúa y, si no lo es, muestra los capicúas más cercanos por debajo y por
encima con su diferencia, como ayuda mnemotécnica.

## Requirements

### Requirement: Extracción de la parte numérica
Dada una cadena de texto (p. ej. `1234 BCD`), el sistema SHALL extraer los
dígitos numéricos y MUST interpretarlos como un número entero no negativo
(ignorando ceros iniciales). Si la cadena no contiene dígitos, el sistema MUST
indicar que no hay parte numérica y SHALL omitir el análisis de capicúa.

#### Scenario: Matrícula con número y letras
- **WHEN** la entrada es `1234 BCD`
- **THEN** la parte numérica es `1234` y se analiza

#### Scenario: Entrada solo con letras
- **WHEN** la entrada es `BCD`
- **THEN** no hay parte numérica y no se muestra análisis de capicúa

#### Scenario: Ceros iniciales
- **WHEN** la entrada es `0123 BCD`
- **THEN** la parte numérica se interpreta como `123`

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

### Requirement: Resaltado visual cuando es capicúa
En la interfaz web, cuando la parte numérica es capicúa, el sistema SHALL
resaltar el número con color y SHALL mostrar un icono de celebración junto a él.

#### Scenario: Número capicúa en el frontend
- **WHEN** la búsqueda devuelve un resultado capicúa
- **THEN** el número se muestra resaltado en color con un icono de celebración

#### Scenario: Número no capicúa en el frontend
- **WHEN** la búsqueda devuelve un resultado no capicúa
- **THEN** se muestran el vecino inferior y superior con sus diferencias, sin resaltado de celebración

### Requirement: Análisis de capicúa en el CLI
En el CLI, el sistema SHALL mostrar el mismo análisis de capicúa que la
interfaz web y SHALL usar color para resaltar el número cuando el terminal lo
soporte (salida no redirigida).

#### Scenario: CLI con número capicúa
- **WHEN** se ejecuta el CLI con `123321 BCD`
- **THEN** la salida indica que es capicúa y lo resalta en color

#### Scenario: CLI con salida redirigida
- **WHEN** la salida del CLI se redirige a un archivo
- **THEN** el análisis se muestra sin códigos de color
