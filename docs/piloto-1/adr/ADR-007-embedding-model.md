# ADR-007: el modelo que convierte los textos en números

Fecha: 2026-12-28 · Estado: aceptada (la usuaria, 2026-12-28). Medida y cerrada en H5: se queda `jina-embeddings-v2-base-es` (la usuaria, 2026-12-30)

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
| `intfloat/multilingual-e5-large`, descartado el 2026-12-30 | 2,24 GB | 1024 | Unos 100 | Sin medir |

Los de pago, como los de OpenAI, quedan fuera: `mcp-server-qdrant` solo admite los que funcionan en local. Usarlos obligaría a cambiar de servidor o a escribir la búsqueda, y a pagar.

## Decisión

Comparar tres en H5, con búsquedas reales de la detective. Descartado: compararlos en H3 con búsquedas escritas por nosotras, porque aún no se sabe cómo busca ella.

Descartado el 2026-12-30 (la usuaria): el cuarto, `multilingual-e5-large`. Necesita que cada texto empiece por «query: » o «passage: », según la lista de modelos de `fastembed`, y `mcp-server-qdrant` no lo pone. Compararlo así sería injusto, y añadirlo es más código para un modelo 25 veces mayor que el actual.

1. **Seguir con `all-MiniLM-L6-v2` en H3 y H4.**
2. **En H5, usar las búsquedas** que escriba la detective al resolver las 12 peticiones una vez. En 10 hace falta un dato del archivo (`needs`, en `expected.json`). Cambiado el 2026-12-29 (la usuaria): antes eran 5 peticiones, y no entraba la de «Sal de Orín».
3. **Medir** en cuántas de esas 10 sale el dato entre los 5 primeros de alguna búsqueda, en qué puesto, y cuánto tarda. No llama al modelo del agente, así que es gratis.
4. **Elegir antes de comparar los modelos del agente con las 12 peticiones.** Se cambia una sola cosa cada vez (P5).

## Medido el 2026-12-30

Con lo que buscó la detective en dos evaluaciones de `gpt-6-luna`. Cada una tiene 10 peticiones que necesitan un dato. Las dos se hicieron con `all-MiniLM-L6-v2`.

| Modelo | Primera evaluación | Segunda | Juntas | Peor puesto cuando lo encuentra |
|---|---|---|---|---|
| `all-MiniLM-L6-v2` | 9 de 10 | 10 de 10 | 19 de 20 | 5 |
| `paraphrase-multilingual-MiniLM-L12-v2` | 10 de 10 | 9 de 10 | 19 de 20 | 5 |
| `jina-embeddings-v2-base-es` | 10 de 10 | 10 de 10 | 20 de 20 | 3 |

Una búsqueda tarda entre 0,01 y 0,02 segundos con los tres. La diferencia está sobre todo en un dato: que el Alcotán no salió el lunes 2 de noviembre. Los textos que devuelve cada uno están en [`07-comparar-modelos.md`](../../aprendizaje/07-comparar-modelos.md).

**Se queda `jina-embeddings-v2-base-es`** (la usuaria, 2026-12-30). Encuentra ese dato siempre entre los 3 primeros. El anterior lo ponía 4.º o 5.º, y una vez lo perdió.

## Consecuencias

- Positivas: si falta un dato, se sabe si falla la búsqueda o la detective.
- Riesgos: 10 peticiones son pocas, y una diferencia pequeña no significa nada. En GitHub, un modelo más grande alarga las comprobaciones: el elegido ocupa 615 MB, y el anterior, 87.

## Cuándo reabrirla

Si `found_fact` es baja, si crece el archivo o si cambia el idioma de los datos.
