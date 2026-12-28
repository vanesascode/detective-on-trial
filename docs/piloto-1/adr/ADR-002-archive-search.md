# ADR-002: buscar en el archivo con Qdrant y MCP

Fecha: 2026-12-23 · Estado: aceptada (la usuaria, 2026-12-23)

## Contexto

En 10 de las 12 peticiones, el dato que decide está en el archivo municipal, que tiene 30 datos cortos en español.

## Opciones consideradas

1. **Función propia, por palabras:** pocas líneas, rápida y buena con nombres propios / no encuentra lo que se dice con otras palabras.
2. **Qdrant con MCP, por significado:** practica RAG con vectores / otro programa que arranca y puede fallar.
3. **Todo el archivo en cada llamada:** cabe entero y nunca busca mal / no se aprende a buscar, que es la pregunta 5.

## Decisión

La 2. El agente que programa recomendó la 1 para empezar.

**Comprobado el 2026-12-23, en local y sin coste.** Había dudas porque los datos del playbook están en inglés. Se hicieron 19 búsquedas en español, y se miró en qué puesto salía el dato que decide:

| Modelo que convierte el texto en números | Entre los 3 primeros | Entre los 10 primeros |
|---|---|---|
| `all-MiniLM-L6-v2`, el del playbook y el que trae el servidor | **19 de 19** | 19 de 19 |
| `paraphrase-multilingual-MiniLM-L12-v2`, para varios idiomas | 18 de 19 | 18 de 19 |

Qué modelo se queda se decide, con más candidatos y búsquedas reales, en el [ADR-007](ADR-007-embedding-model.md). Mientras tanto se usa el primero, con 5 resultados por búsqueda en lugar de 10. La versión del servidor es la 0.8.1, la del playbook: la 0.9.0 se publicó el 2026-12-22.

## Consecuencias

- Positivas: se ve qué buscó y qué encontró. `found_fact` separa «no lo encontró» de «lo encontró y no le hizo caso».
- Riesgos: la prueba la escribió el agente que programa, con nombres concretos. Si el modelo busca con frases vagas, el dato puede no salir. Se probó el modelo que convierte el texto, no el servidor MCP entero.

## Cuándo reabrirla

Si `found_fact` es baja, o si el servidor MCP falla o tarda. También sirve de experimento: cambiar solo el buscador por la opción 1 y comparar (P5).
