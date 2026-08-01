# plates-api Specification

## Purpose

Define el contrato del endpoint de análisis de matrícula que extrae las letras
mnemotécnicas y, opcionalmente, embebe la búsqueda de mnemónico.

## Requirements

### Requirement: Análisis de matrícula con mnemónico opcional
El sistema SHALL exponer `GET /api/v1/plates/{plate}` que extrae la parte
numérica y las letras mnemotécnicas de una matrícula (o de cualquier
combinación de letras y números) y SHALL devolverlas normalizadas. El endpoint
SHALL aceptar el parámetro de consulta `include_mnemonic` de tipo booleano, con
valor por defecto `false`. Cuando `include_mnemonic` es `true`, la respuesta
SHALL incluir la búsqueda mnemotécnica de las letras (misma forma que
`GET /api/v1/mnemo/{letters}`); cuando es `false`, la respuesta SHALL NO
incluirla. Si el valor recibido no es booleano (`true`/`false`), el sistema
SHALL responder `422`.

#### Scenario: Análisis básico sin mnemónico
- **WHEN** se consulta `GET /api/v1/plates/1234 BCD` sin `include_mnemonic`
- **THEN** la respuesta indica las letras normalizadas `BCD` y no incluye mnemónico

#### Scenario: Análisis con mnemónico embebido
- **WHEN** se consulta `GET /api/v1/plates/1234 BCD?include_mnemonic=true`
- **THEN** la respuesta incluye el mnemónico con sus coincidencias

#### Scenario: Valor de include_mnemonic no booleano
- **WHEN** se consulta con `include_mnemonic=mnemonic`
- **THEN** el sistema responde `422` por no ser un booleano válido

#### Scenario: Matrícula sin letras
- **WHEN** la placa no contiene letras
- **THEN** el sistema responde `422` indicando que no hay letras
