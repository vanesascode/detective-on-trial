# ADR-007: el modelo que convierte los textos en números

Fecha: 2026-12-28 · Estado: aceptada (la usuaria, 2026-12-28). Cuál se queda: pendiente de medir en H5

## Contexto

Si este modelo (*embedding*) falla, la detective no encuentra el dato y decide mal, aunque el modelo del agente sea bueno. En 10 de las 12 peticiones, el dato que decide está en el archivo.

Hasta ahora la elección iba dentro del [ADR-002](ADR-002-archive-search.md), con una prueba corta: 2 modelos y 19 búsquedas que escribió el agente que programa, con nombres concretos. Sirve para empezar, no para elegir.

## Opciones consideradas

Todos son gratis, funcionan en el propio ordenador y los admite `mcp-server-qdrant` 0.8.1. Tamaños según su lista de modelos, consultada el 2026-12-28.

| Modelo | Tamaño | Números por texto | Idiomas | Dato entre los 3 primeros (ADR-002) |
|---|---|---|---|---|
| `sentence-transformers/all-MiniLM-L6-v2` | 0,09 GB | 384 | Inglés | 19 de 19 |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 0,22 GB | 384 | Unos 50 | 18 de 19 |
| `jinaai/jina-embeddings-v2-base-es` | 0,64 GB | 768 | Español e inglés | Sin medir |
| `intfloat/multilingual-e5-large` | 2,24 GB | 1024 | Unos 100 | Sin medir |

Los de pago, como los de OpenAI, quedan fuera: `mcp-server-qdrant` solo admite los que funcionan en local. Usarlos obligaría a cambiar de servidor o a escribir la búsqueda, y a pagar.

## Decisión

Comparar los cuatro en H5, con búsquedas reales de la detective. Descartado: compararlos en H3 con búsquedas escritas por nosotras, porque aún no se sabe cómo busca ella.

1. **Seguir con `all-MiniLM-L6-v2` en H3 y H4.**
2. **En H5, usar las búsquedas** que escriba la detective en la prueba corta de 5 peticiones, sin las repetidas. Para cada una se sabe qué dato hacía falta (`needs`, en `expected.json`).
3. **Medir** cuántas veces sale el dato entre los 5 primeros, en qué puesto, y cuánto tarda. No llama al modelo del agente, así que es gratis.
4. **Elegir antes de comparar los modelos del agente con las 12 peticiones.** Se cambia una sola cosa cada vez (P5).

## Consecuencias

- Positivas: si falta un dato, se sabe si falla la búsqueda o la detective.
- Riesgos: 5 peticiones dan pocas búsquedas, y una diferencia pequeña no significa nada. En GitHub, un modelo más grande alarga las comprobaciones.

## Cuándo reabrirla

Si `found_fact` es baja, si crece el archivo o si cambia el idioma de los datos.
