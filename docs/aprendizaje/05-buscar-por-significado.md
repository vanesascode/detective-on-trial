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
| **Modelo pequeño** (*embedding*) | Convierte un texto en 768 números. No escribe ni conversa, como hace un LLM. Es `jina-embeddings-v2-base-es`; hasta el 2026-12-30 era `all-MiniLM-L6-v2`, que da 384 |
| **Trozo** (*chunk*) | Cada texto que se guarda. Aquí no hay que trocear: el archivo ya son 30 datos cortos. Con documentos largos, sí |
| **MCP** | La forma estándar de conectar una herramienta con un agente. Nuestro código habla así con Qdrant |

### Dónde está el modelo pequeño

Es un fichero de unos 615 MB. Se descarga de internet la primera vez y **se queda guardado en el disco**. Al buscar, se carga en la memoria del ordenador, y se libera al cerrar el buscador. No se paga, y los textos no salen del ordenador.

**Tiene que ser el mismo modelo al guardar y al buscar.** Cada modelo hace los números a su manera: con dos distintos, compararlos no tendría sentido.

### Hay más modelos, y elegir uno es una decisión

`mcp-server-qdrant` admite unos 40 modelos, todos gratis y en el propio ordenador. Se cambia en una línea, `EMBEDDING_MODEL`. Algunos:

| Modelo | Tamaño | Números por texto | Idiomas |
|---|---|---|---|
| `all-MiniLM-L6-v2` (el primero que usamos) | 0,09 GB | 384 | Inglés |
| `paraphrase-multilingual-MiniLM-L12-v2` | 0,22 GB | 384 | Unos 50 |
| `jina-embeddings-v2-base-es` (el nuestro) | 0,64 GB | 768 | Español e inglés |
| `multilingual-e5-large` | 2,24 GB | 1024 | Unos 100 |

- **Más números** permiten más matices, pero el modelo pesa más y tarda más.
- **No se elige por su ficha: se mide,** igual que el modelo del agente. El primero estaba pensado para inglés. Al medirlo con las búsquedas de la detective, ganó uno hecho para español. Los ejemplos están en [`07-comparar-modelos.md`](07-comparar-modelos.md).
- **Al cambiar de modelo hay que volver a guardar los datos.** Nuestro código lo hace solo.
- **Los de pago, como los de OpenAI, no se pueden usar con `mcp-server-qdrant`.** Es un límite de ese programa y no de Qdrant, que guarda los números sin importarle qué modelo los hizo. Harían falta otro programa o código propio.

### Qué pasa al buscar desde la terminal

Buscar es sobre todo **esperar** a otro programa. Una función `async` puede hacer pausas en esas esperas, y cada pausa es un `await`. Pero no se ejecuta sola: `_search(query)` es como una receta, y `asyncio.run(...)` la pone en marcha, espera a que termine y devuelve los 5 datos.

```
show_search()                     función normal
   │  asyncio.run(...)
   ▼
_search("El Cormorán")            función async
   ├─ open_archive()
   │     ├─ ¿están guardados los 30 datos? Si no, los guarda
   │     └─ arranca Qdrant                          ⏳ espera
   ├─ find_facts() ──pregunta──►     Qdrant         ⏳ espera
   │                   ◄──5 datos───
   └─ al salir del «async with», apaga Qdrant
   │
   ▼
facts = [los 5 datos]  ──► el for los escribe
```

`asyncio.run` hace de **puente**: una función normal, como `show_search`, no puede usar `await`. En este comando, `async` no ahorra tiempo; se usa porque la librería que habla con Qdrant es así. Se notará en el servidor del juego: mientras una búsqueda espera, podrá atender otras cosas.

### Qué parte es MCP y qué parte es Qdrant

- **Qdrant** es la base de datos: guarda los vectores y busca.
- **MCP** es la forma de hablar con ella, como un teléfono con unas normas fijas.

```
terminal.py ──► archive_search.py ══ MCP ══► mcp-server-qdrant
                                             ├─ modelo pequeño: texto → números
                                             └─ Qdrant: guarda y busca
└───────── nuestro programa ─────┘           └────── otro programa ──────┘
```

`mcp-server-qdrant` lleva los dos nombres porque une las dos cosas: por fuera habla MCP, y por dentro usa Qdrant. Nuestro código no importa ninguna librería de Qdrant. En `archive_search.py`:

| Parte | De quién es |
|---|---|
| Los `import` de `langchain_mcp_adapters` y `mcp` | MCP |
| `"transport": "stdio"` y `uvx`: arrancar el otro programa y hablar con él por su entrada y su salida de texto | MCP |
| Los ajustes de `env`: carpeta, colección, solo lectura, 5 resultados y modelo pequeño | Qdrant |
| `client.session(...)`: abrir la conversación | MCP |
| `call_tool(...)`: pedir una herramienta y leer la respuesta | MCP |
| `qdrant-find` y `qdrant-store`: las herramientas que ofrece el programa | Se piden por MCP y las hace Qdrant |
| Sacar los 5 textos de la respuesta, y decidir si hay que volver a guardar los datos | Nuestro |

**Para qué sirve separarlo:** `call_tool` no sabe nada de Qdrant. Con otra herramienta MCP, como un calendario, esa parte sería igual; cambiarían el programa que se arranca, sus ajustes y los nombres de las herramientas. También se puede usar Qdrant sin MCP, con su propia librería.

### Por qué tarda en la terminal y no tardará en el juego

El comando tarda unos 3 segundos porque arranca Qdrant y carga el modelo pequeño cada vez. Buscar, una vez arrancado, tarda unas 2 centésimas de segundo. En el juego se arranca una sola vez, al abrir el programa. Lo que se notará allí es lo que tarda en pensar el modelo de la detective.

### Dónde está

- `server/src/detective_on_trial/services/archive_search.py`: arranca Qdrant, guarda los datos y busca.
- `server/src/detective_on_trial/terminal.py`: el comando `show-search`.
- `server/tests/test_archive_search.py`: las pruebas, con el Qdrant de verdad.
- Por qué Qdrant y no buscar por palabras: [ADR-002](../piloto-1/adr/ADR-002-archive-search.md).

## Reflexiones

### ¿Cómo se lo explicarías a alguien que no lo conoce?

Es como preguntar a una bibliotecaria en vez de buscar en el índice. Le dices «¿dónde vive el sobrino?» y te trae las fichas que más se parecen a lo que preguntas, aunque no lleven esas palabras. Pero siempre te trae cinco, también si preguntas por pizza: decidir si sirven es cosa tuya.

### ¿Cuál ha sido el mayor reto, y cómo se ha resuelto?

Que el buscador es otro programa: hay que descargarlo, arrancarlo, hablar con él y contar con que falle. Todo eso está en un solo fichero, así que el resto del juego solo sabe que puede buscar. Y las pruebas usan el programa de verdad, porque uno inventado no enseñaría si la conexión se rompe.

### ¿En qué otro negocio serviría, y qué cambiaría?

En la atención al cliente de una tienda, para que un agente busque en los manuales y las condiciones de devolución. Los documentos serían largos, así que habría que trocearlos, y cambiarían a menudo, así que habría que ponerlos al día sin volver a cargarlo todo.

### ¿Qué harías distinto la próxima vez?

Tratar el modelo de embedding como una decisión propia desde el principio. Estaba escondido dentro de la decisión de usar Qdrant, con una prueba corta de dos modelos. Si falla él, el agente decide mal aunque el suyo sea bueno.

### ¿Cómo busca el agente un dato que no tiene, y qué pasa si busca mal?

**En resumen:** Tiene una herramienta de búsqueda. Escribe lo que quiere saber, y mi código lo convierte en números con un modelo pequeño y le devuelve los cinco textos más parecidos por significado. El buscador nunca dice «no lo sé»: solo ordena por parecido. Si el agente pregunta mal, recibe cinco textos que no sirven y tiene que darse cuenta y buscar otra vez. Por eso mido dos cosas por separado: si el dato salió en la búsqueda y si después decidió bien. Así sé si falló el buscador o el agente.

**Otras preguntas sobre esta pieza:**

| Pregunta | Respuesta |
|---|---|
| ¿Qué es un embedding? | Una lista de números que representa el significado de un texto. Textos parecidos dan números parecidos |
| ¿Cómo elegiste el modelo de embedding? | Empecé con uno pequeño que funcionó en una prueba corta. La elección final se mide con las búsquedas que hace el agente de verdad |
| ¿Qué es MCP? | Una forma estándar de conectar herramientas con un agente. Mi código pide una herramienta por su nombre, sin saber cómo está hecha por dentro |
| ¿Por qué no le das todo el archivo al agente? | Con 30 datos cabría. Con miles, no, y así he aprendido a buscar |
| ¿Puede el agente cambiar los datos? | No. El buscador se abre en modo solo lectura, y la herramienta de guardar ni siquiera existe para él |
