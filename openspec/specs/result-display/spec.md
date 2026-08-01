# result-display Specification

## Purpose

Define cómo se controla la visibilidad de las secciones de resultados en la
página web: números (capicúa) y palabras mnemotécnicas.

## Requirements

### Requirement: Visibilidad configurable de las secciones de resultados
La interfaz web SHALL ofrecer dos casillas de verificación en el formulario de
búsqueda, antes de ejecutar la consulta: una para la sección «Números
(capicúa)» y otra para la sección «Palabras». El sistema SHALL mostrar cada
sección solo cuando su casilla esté marcada, y SHALL ocultarla cuando no lo
esté. Cuando ambas casillas están marcadas, el sistema SHALL mostrar primero la
sección de números (capicúa) y debajo la de palabras. La selección de las
casillas SHALL aplicarse a cada búsqueda que se realice.

La selección SHALL ser un requisito previo de la búsqueda: cuando ninguna
casilla está marcada, el sistema SHALL deshabilitar el botón de búsqueda,
SHALL mostrar un aviso corto indicando que hay que marcar al menos una opción y
SHALL NO ejecutar la consulta por ningún medio (botón, tecla Enter o botones de
ejemplo). Cuando ambas casillas quedan desmarcadas con resultados en pantalla,
el sistema SHALL ocultar los resultados mostrados.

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
- **WHEN** el usuario desmarca las dos casillas
- **THEN** el botón «Buscar» se deshabilita, se muestra un aviso corto indicando
  que hay que marcar al menos una opción y la consulta no se ejecuta

#### Scenario: Candado en Enter y botones de ejemplo
- **WHEN** ambas casillas están desmarcadas y el usuario pulsa Enter en el campo
  de la matrícula (o un botón de ejemplo)
- **THEN** la búsqueda no se ejecuta

#### Scenario: Ocultar resultados al desmarcar ambas
- **WHEN** hay resultados mostrados en pantalla y el usuario desmarca las dos
  casillas
- **THEN** los resultados mostrados dejan de verse
