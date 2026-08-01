# result-display Specification

## Purpose

Define cómo se controla la visibilidad de las secciones de resultados en la
página web: números (capicúa) y palabras mnemotécnicas.

## Requirements

### Requirement: Visibilidad configurable de las secciones de resultados
La interfaz web SHALL ofrecer dos casillas de verificación: una para la sección
«Números (capicúa)» y otra para la sección «Palabras». El sistema SHALL mostrar
cada sección solo cuando su casilla esté marcada, y SHALL ocultarla cuando no lo
esté. Cuando ambas casillas están marcadas, el sistema SHALL mostrar primero la
sección de números (capicúa) y debajo la de palabras. La selección de las
casillas SHALL aplicarse a cada búsqueda que se realice.

#### Scenario: Ambas secciones visibles
- **WHEN** el usuario busca una matrícula con las dos casillas marcadas
- **THEN** se muestra el análisis capicúa y, debajo, la lista de palabras

#### Scenario: Solo números
- **WHEN** el usuario desmarca la casilla «Palabras» y busca
- **THEN** se muestra únicamente el análisis capicúa, sin la lista de palabras

#### Scenario: Solo palabras
- **WHEN** el usuario desmarca la casilla «Números (capicúa)» y busca
- **THEN** se muestra únicamente la lista de palabras, sin el análisis capicúa

#### Scenario: Sin secciones visibles
- **WHEN** el usuario desmarca las dos casillas y busca
- **THEN** no se muestran resultados de la búsqueda
