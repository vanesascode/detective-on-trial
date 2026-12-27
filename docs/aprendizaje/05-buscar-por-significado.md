# Buscar por significado: Qdrant

Fecha: 2026-12-27 · Preguntas de [`DISCOVERY.md`](../piloto-1/DISCOVERY.md) a las que ayuda: 5 (cómo busca un dato que no tiene, y qué pasa si busca mal)

## Hechos

### La idea

La detective no recibe el archivo municipal: tiene que buscar en él. El buscador compara **significados**, no palabras iguales. Para eso, convierte cada texto en una lista de números, que se llama **vector**. Dos textos que significan algo parecido dan números parecidos.

### El recorrido

```
UNA VEZ (preparar)
archive.json ──► modelo pequeño ──► Qdrant guarda 30 vectores,
 30 datos        texto → números     cada uno con su texto

EN CADA BÚSQUEDA
LLM: «busca "El Cormorán"»
   ▼
nuestro código ──► modelo pequeño ──► Qdrant compara ──► los 5 textos más parecidos
                   texto → números                              │
LLM los lee ◄───────────── nuestro código ◄─────────────────────┘
```

- **El LLM recibe textos,** nunca vectores.
- **El LLM no habla con Qdrant.** Pide la búsqueda, y la hace nuestro código.
- **Siempre vuelven 5 datos,** aunque ninguno sirva. El buscador no dice «no lo sé».

### Las piezas

| Pieza | Qué es |
|---|---|
| **Qdrant** | La base de datos que guarda los vectores y encuentra los más parecidos |
| **Modelo pequeño** (*embedding*) | Convierte un texto en 384 números. No escribe ni conversa, como hace un LLM. Se llama `all-MiniLM-L6-v2` |
| **Trozo** (*chunk*) | Cada texto que se guarda. Aquí no hay que trocear: el archivo ya son 30 datos cortos. Con documentos largos, sí |
| **MCP** | La forma estándar de conectar una herramienta con un agente. Nuestro código habla así con Qdrant |

### Dónde está el modelo pequeño

Es un fichero de unos 87 MB. Se descarga de internet la primera vez y **se queda guardado en el disco**. Al buscar, se carga en la memoria del ordenador, y se libera al cerrar el buscador. No se paga, y los textos no salen del ordenador.

**Tiene que ser el mismo modelo al guardar y al buscar.** Cada modelo hace los números a su manera: con dos distintos, compararlos no tendría sentido.
