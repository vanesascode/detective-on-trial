# La detective decide

Fecha: 2026-12-29 · Preguntas de [`DISCOVERY.md`](../piloto-1/DISCOVERY.md) a las que ayuda: 1 (qué pasos da el agente), 4 (qué decide el modelo y qué el código) y 5 (qué pasa si busca mal)

## Hechos

### Dos capas de reintentos

Las dos repiten algo que ha fallado. Lo que cambia es **cuánto repiten**.

| | `max_retries` | `RetryPolicy` |
|---|---|---|
| De quién es | De la librería que llama al modelo | De LangGraph, el grafo |
| Qué repite | **Una llamada** al modelo | **Un paso entero** del grafo |
| Qué fallos ve | Los de la conexión: no responde, da un 429 o se corta | Cualquier error que salga del paso, si le decimos que lo repita |
| Cómo se cuenta | `max_retries=2` son 3 intentos: no cuenta el primero | `max_attempts=3` son 3 intentos: sí lo cuenta |

Es como llamar por teléfono a un testigo. Si comunica, vuelves a marcar: eso es `max_retries`. Si contesta, pero no responde a lo que has preguntado, la llamada ha ido bien y volver a marcar no era el problema: hay que repetir la pregunta. Eso es `RetryPolicy`.

**En el juego, cada fallo tiene un solo encargado:**

```
OpenRouter no contesta            ──► max_retries   repite la llamada
Contesta sin los campos pedidos   ──► RetryPolicy   repite el paso «decide»
La respuesta llega cortada        ──► RetryPolicy   repite el paso que la pidió
Dice «todo bien» con un error     ──► RetryPolicy   repite el paso que la pidió
dentro (código 200)
El buscador da error              ──► RetryPolicy   repite el paso «tools»
```

**Por qué no las dos para lo mismo:** se multiplican. Con 3 intentos en cada una, una llamada que falla siempre se haría 9 veces.

**Por qué en el experimento 6 del playbook sí van las dos juntas:** allí un paso es un agente entero, con varias llamadas. `max_retries` repite una, y `RetryPolicy` empieza el claim de nuevo. Aquí cada paso hace una sola llamada, así que repetir el paso y repetir la llamada sería lo mismo.

### Qué es una corutina

Una función normal, una vez que empieza, no suelta el programa hasta que termina. Una **corutina** puede **pararse a mitad y seguir después donde estaba**. Sirve para no perder el tiempo mientras se espera a otro: al modelo, al buscador o a internet.

Es como una detective que llama al laboratorio. Una función normal se queda con el teléfono en la oreja hasta que le contestan. Una corutina deja el recado, atiende otra cosa y retoma el caso cuando la llaman.

**Las tres palabras:**

| En el código | Qué significa |
|---|---|
| `async def find_facts(...)` | «Esta función se puede parar a mitad» |
| `find_facts(...)` | Prepara la corutina, pero **no la ejecuta**. Es la receta, no el plato |
| `await find_facts(...)` | «Ejecútala y espera el resultado. Mientras tanto, que avancen otras» |

Falta quien la ponga en marcha desde una función normal: `asyncio.run(...)`. En nuestro código hay uno por comando, por ejemplo en `show_decision`. A partir de ahí, cada capa espera a la siguiente:

```
show_decision            función normal
  └─ asyncio.run( _decide )
        └─ await work_on
              └─ el paso «agent»: await model.reply
                    └─ await ... OpenRouter          ⏳ aquí se espera de verdad
```

**Dónde se nota:** en la petición 1, la detective pidió dos búsquedas a la vez. El paso `tools` las pone las dos en marcha, y mientras una espera, avanza la otra.

**Lo que no es:** no hace que el modelo piense más rápido, ni reparte el trabajo entre varios procesadores. Solo aprovecha las esperas.

**Leer `Callable[[str], Awaitable[list[str]]]`,** el tipo de `search` en `agent/tools.py`, de fuera adentro:

- `Callable[[str], ...]`: algo que se puede llamar, dándole un texto.
- `Awaitable[...]`: lo que devuelve hay que esperarlo con `await`.
- `list[str]`: tras esperar, sale una lista de textos.

Todo junto: «una función a la que le das un texto y, tras esperar, te da una lista de textos». No dice cómo busca. Por eso el juego le da la de Qdrant, y las pruebas, una inventada.

### Cómo ocultar al modelo un parámetro de una herramienta

El modelo ve todos los parámetros de una herramienta y los rellena él. Pero algunos no son cosa suya, como la conexión con el buscador. Hay dos formas de quitárselos de la vista.

**1. Envolver la herramienta en otra función,** como hacíamos al principio, en una función `build_tools`. Es Python normal y se llama *closure*: la función de dentro recuerda lo que recibió la de fuera.

```python
def build_tools(search):
    @tool
    async def search_archive(query: str) -> str:
        return "\n".join(await search(query))
```

**2. `ToolRuntime`, la forma de LangChain, que es la que usamos.** Un parámetro con ese tipo no se le enseña al modelo: lo rellena `ToolNode` al ejecutar la herramienta.

```python
@dataclass
class ArchiveAccess:
    search: Search

@tool
async def search_archive(query: str, runtime: ToolRuntime[ArchiveAccess, Any]) -> str:
    return "\n".join(await runtime.context.search(query))

builder = StateGraph(DetectiveState, context_schema=ArchiveAccess)   # el grafo dice qué contexto usa
graph.astream(..., context=ArchiveAccess(search))                    # y se le da al arrancar
```

Comprobado con nuestras versiones: en las dos, el modelo solo ve `query`.

**Qué más trae `runtime`:** `state` (lo que lleva el grafo, como los mensajes), `context` (lo que no cambia en todo el turno), `store` (memoria entre conversaciones) y `tool_call_id`, entre otros.

**`InjectedToolArg`** hace lo mismo con una marca: `Annotated[str, InjectedToolArg]`. Esconde el parámetro, pero el valor lo tienes que poner tú al ejecutar la herramienta. La documentación recomienda `ToolRuntime` para leer el estado o el contexto.

Documentación: [Tools](https://docs.langchain.com/oss/python/langchain/tools) y [ToolRuntime](https://reference.langchain.com/python/langgraph.prebuilt/tool_node/ToolRuntime).

### Cuántas veces se llama al modelo en una petición, y cuánto cuesta

La petición 1, con `openai/gpt-6-luna`, el 2026-12-28. Cada llamada es una fila de la tabla `model_calls`:

| Llamada | Paso del grafo | Qué hizo el modelo | Dólares | Segundos |
|---|---|---|---|---|
| 1 | `announce` | Decir qué quiere hacer | 0,00005 | 1,57 |
| 2 | `agent` | Leerlo todo y pedir dos búsquedas | 0,00042 | 1,14 |
| 3 | `agent` | Leer los 10 datos encontrados y ver que ya podía decidir | 0,00019 | 1,82 |
| 4 | `decide` | Rellenar los campos: razonamiento, mensaje, decisión, horas y artículos | 0,00056 | 2,28 |
| | | **Total** | **0,0012** | **6,81** |

```
announce ──► agent ──► tools ──► agent ──► decide
   1           2      no llama     3          4
                     al modelo
```

- **`tools` no tiene fila:** buscar y calcular lo hace nuestro código, y es gratis.
- **La primera es la más barata** porque solo lee la petición. Las demás leen también el reglamento y las pruebas.
- **Pedir varias búsquedas a la vez ahorra llamadas:** la petición 12 hizo 6 llamadas cuando buscaba de una en una, y 5 cuando pidió cuatro búsquedas de golpe.
- **El número de llamadas cambia de una petición a otra:** lo decide el modelo. Por cada vuelta más por las herramientas, hay otra llamada de `agent`.

### Por qué le pasamos una función a `ModelClient`

El precio de una llamada lo sabe `ModelClient`, porque llega con la respuesta. Qué hacer con él lo sabe el comando: guardarlo en Supabase y sumarlo para la pantalla. Por eso el comando le da una función y le dice: «cada vez que te cobren, llámala». Es como dejarle tu teléfono al taller: no saben qué harás con el aviso, solo que tienen que llamarte. Una función que se da para que otro la llame es un **callback**.

```python
# 1. terminal.py: se escribe. Todavía no se ejecuta.
def record_call(step, model_name, cost, seconds):
    costs.append(cost)                                              # la suma para la pantalla
    spending_tracker.record_call(step, model_name, cost, seconds)   # la guarda en Supabase

# 2. terminal.py: se da SIN paréntesis. Es la función, no su resultado.
client = ModelClient(options.model, settings.openrouter_api_key, record_call)

# 3. model_client.py: tras cada respuesta, se llama CON paréntesis.
self._record_call(step, self._model_name, cost, seconds)
```

**Su tipo,** `RecordCall = Callable[[str, str, Decimal, float], None]`, es un apodo para «una función que recibe el paso, el nombre del modelo, el coste y los segundos, y no devuelve nada».

**Por qué no se escribe dentro de `ModelClient`:** ahí no existen ni `spending_tracker` ni `costs`, así que habría que pasárselos, y pasaría a saber de bases de datos y de pantallas. Con la función, cada uno hace lo suyo, y quien lo use decide:

| Quién usa `ModelClient` | Qué hace su función |
|---|---|
| `show-decision` | Guarda en Supabase y suma para la pantalla |
| Las pruebas | Apunta en una lista, sin base de datos |

### `partial`: rellenar una parte ahora y el resto después

`find_facts(session, query)` necesita dos cosas, y no se saben a la vez. La conexión (`session`) se tiene al arrancar el buscador. Lo que se busca (`query`) lo escribe el modelo más tarde, y puede ser distinto cada vez.

`partial` hace una función nueva con lo primero ya puesto. **No busca nada todavía:**

```python
search = partial(find_facts, session)

await search("El Cormorán")                       # esto...
await find_facts(session, "El Cormorán")          # ...es lo mismo que esto
```

**De dónde sale la `query` y cuándo:**

```
_decide         search = partial(find_facts, session)          la conexión, puesta; falta la query
work_on         context=ArchiveAccess(search)                  se guarda en el contexto del grafo
paso «agent»    el modelo contesta: search_archive, query="El Cormorán"      ◄── AQUÍ NACE
paso «tools»    ToolNode llama a la herramienta con esa query
tools.py        runtime.context.search(query)                  se juntan las dos, y se busca
```

Es como un sobre con el remite ya escrito: se prepara una vez, y la carta se mete cada vez que hace falta.

### `work_on`: recorrer el grafo

Hace que la detective trabaje en una petición y devuelve su decisión. No decide nada: pone en marcha el grafo y avisa de cada paso.

```python
graph = _build_graph(model)                    # monta el grafo. Aún no ejecuta nada
async with asyncio.timeout(TURN_SECONDS):      # a los 60 segundos, lo corta
    async for update in graph.astream(         # arranca, y entrega cada paso al terminar
        {"situation": situation},              # con qué empieza el estado
        context=ArchiveAccess(search),         # lo que necesitan las herramientas
        stream_mode="updates",                 # solo lo nuevo de cada paso
    ):
        [(step, added)] = update.items()       # el nombre del paso y lo que añadió
        on_step(step, added)                   # avisa: aquí se escribe en la terminal
return added["decision"]                       # el último paso es «decide»
```

La petición 1, vuelta a vuelta:

| Vuelta | `step` | Qué trae `added` | Qué se ve en la terminal |
|---|---|---|---|
| 1 | `announce` | El anuncio | El anuncio |
| 2 | `agent` | Un mensaje que pide dos búsquedas | «Busco…», dos veces |
| 3 | `tools` | Los 10 datos | Los 10 datos |
| 4 | `agent` | Un mensaje que no pide nada | Nada |
| 5 | `decide` | La decisión | Nada todavía: la escribe `show_decision` al final |

**`added` no acumula:** en cada vuelta se cambia por lo nuevo. Quien lo guarda todo es el **estado** del grafo, `DetectiveState`: su campo `messages` lleva `add_messages`, que añade los mensajes en vez de cambiarlos. Por eso el modelo, en la vuelta 4, puede leer los datos de la 3.

**Estado y contexto, las dos cosas que se le dan al grafo:**

| | Estado (`DetectiveState`) | Contexto (`ArchiveAccess`) |
|---|---|---|
| Qué lleva | La petición, los mensajes y la decisión | La función de buscar |
| ¿Cambia durante la petición? | Sí, en cada paso | No |
| ¿Se podrá guardar en la base de datos? | Sí: son datos (H7) | No: es una conexión abierta |
| Quién lo usa | Los pasos del grafo | Las herramientas, con `runtime.context` |

### `_build_graph`: el mapa de la detective

Dice qué pasos hay y cuál va después de cuál. No ejecuta nada: lo recorre `work_on`.

```
START ──► announce ──► agent ──► decide ──► END
                       ▲   │
                       │   ▼
                       tools
```

- **Los pasos** (`add_node`) son funciones: reciben el estado y devuelven solo lo que añaden.
- **Las flechas fijas** (`add_edge`) van siempre al mismo sitio.
- **Los cruces** (`add_conditional_edges`) eligen: `after_agent` mira si el modelo ha pedido algo, y `after_tools`, si le quedan usos.

**El modelo pide, y el código hace.** El modelo contesta con una nota de encargos (`tool_calls`). El paso `tools` la lee y la cumple.

### `use_tools`: hacer los encargos, sin pasarse de 6

1. Coge la última respuesta del modelo, con sus encargos.
2. Calcula cuántos usos quedan.
3. Hace los que caben.
4. A los que no caben les contesta «Ya no puedes usar más herramientas». **Ningún encargo puede quedarse sin respuesta:** la API del modelo daría error.

### ¿Una llamada, un agente ya hecho o un grafo propio?

| | Una llamada | Agente ya hecho (`create_agent`) | Grafo propio |
|---|---|---|---|
| Qué es | Una pregunta y una respuesta | El modelo y sus herramientas, en bucle. Lo monta LangChain | Los pasos y las flechas los ponemos nosotras |
| Cuándo usarlo | Toda la información cabe en la pregunta | El modelo tiene que buscar o calcular, y basta con ese bucle | Hace falta controlar el recorrido: pasos obligatorios, o parar y esperar a una persona |
| Ejemplo | Clasificar un correo | Contestar dudas buscando en un manual | La detective: anuncia, trabaja, decide y espera a la comisaria |
| En el playbook | Experimento 1 | Experimentos 2, 3 y 4 | Experimentos 5 y 6 |

**Se elige lo más sencillo que sirva.** Cada columna añade código, tiempo y coste.

**Un grafo no hace que el modelo acierte más.** Lo que sube los aciertos es tener la información que falta, herramientas que no fallan cuentas, buenas instrucciones y un modelo mejor. El grafo da **control**. Si uno acierta más que otro no se supone: se mide.

`create_agent` también crea por dentro un grafo de LangGraph. La diferencia es quién lo dibuja.

**En una frase:** aquí se usa un grafo para que el código, y no el modelo, garantice el recorrido: un tope de herramientas, reintentar solo el paso que falla y esperar a una persona antes de actuar.

### El estado: la libreta que pasa de un paso a otro

```python
class DetectiveInput(TypedDict):              # con qué empieza
    situation: Situation

class DetectiveState(DetectiveInput):         # todo lo que puede llegar a tener
    announcement: str
    messages: Annotated[list[AnyMessage], add_messages]
    decision: Decision
```

- **`TypedDict`** es un diccionario normal con sus claves escritas de antemano, para que `pyright` avise si escribimos mal una.
- **Hay dos clases** porque al empezar solo existe `situation`. Lo demás lo rellenan los pasos.
- **Lo normal es que lo nuevo cambie lo que había.** `messages` es la excepción: `add_messages` lo añade al final. Sin él, después de `tools` solo quedarían los resultados, y el modelo no sabría ni qué caso investiga.
- Una función que dice cómo juntar lo viejo y lo nuevo se llama ***reducer***.

### `fill_in`: que el modelo rellene un formulario

Un programa no sabe sacar la decisión de «creo que ya podemos pedir la orden, serían unas 67 horas». Por eso se le da al modelo un formulario en blanco, y `fill_in` lo devuelve relleno.

| Función | Qué devuelve | Quién la usa |
|---|---|---|
| `reply` | Un mensaje: texto o encargos | `announce` y `agent` |
| `fill_in` | Un formulario relleno | `decide` |

**Quién es quién**, con una pizzería inventada:

| En la pizzería | En el código | Qué es |
|---|---|---|
| La norma de la casa: «no escribas fuera de las casillas» | `AnswerFields` | La clase madre: lo que cumplen todos los formularios |
| La hoja de pedido | `Decision` | Un formulario concreto, con sus casillas |
| El camarero, que hace rellenar la hoja y la revisa | `fill_in` | La función que hace el trabajo |

```python
class PizzaOrder(AnswerFields):           # hereda la norma y pone sus casillas
    pizza: Literal["margarita", "cuatro quesos"]
    amount: int

order = await model.fill_in("order", "Hola, ponme dos margaritas", PizzaOrder)
```

**Qué ocurre dentro:**

```
1. Entra         PizzaOrder                             la clase: el formulario en blanco
      ▼          model_json_schema()
2. Se traduce    {"properties": {"pizza": ...}}         JSON Schema, lo que entiende el modelo
      ▼          se llama al modelo y se apunta el gasto
3. Contesta      '{"pizza": "margarita", "amount": 2}'  un texto
      ▼          model_validate_json() lo comprueba
4. Sale          PizzaOrder(pizza="margarita", amount=2)  un objeto: ya se puede usar order.amount
```

**Si lo rellena mal** (falta una casilla, sobra una, un texto donde va un número o una opción que no está en la lista), `fill_in` lanza `UnusableAnswerError`, y `RetryPolicy` repite el paso `decide`. La llamada fallida también se paga, y queda apuntada. El primer dato, `"order"`, es el paso que llama: sale en la columna `step` de la tabla de gastos.

**`[Fields: AnswerFields]`** es un comodín, un **genérico**: «llamo `Fields` al formulario que me des, y tiene que ser hijo de `AnswerFields`». Así, si entra `Decision`, `pyright` sabe que sale `Decision`. No cambia nada al ejecutarse.

**La forma corta de LangChain** es `llm.with_structured_output(Decision)`. Aquí no se usa porque, si la respuesta no vale, su error no dice cuánto costó la llamada, y ese gasto quedaría sin apuntar.

### Una sola cosa por búsqueda

El buscador convierte **toda la frase** en un solo significado. Si se le preguntan seis cosas a la vez, sale una mezcla, y además solo hay 5 huecos para todas. Medido con la primera búsqueda de la petición 12:

| Dato | Todo junto | Por separado |
|---|---|---|
| Tarsis, qué empresa es | No sale | Sale el 1.º |
| El Alcotán no salió el lunes 2 de noviembre | No sale | Sale el 2.º |
| Rojo Carey contiene velarina | No sale | Sale el 1.º |

No fallaba Qdrant, sino la pregunta. Y se arregla en **la ficha de la herramienta**, que es lo que lee el modelo para saber cómo usarla: «Pregunta una sola cosa por búsqueda. Si necesitas varias, haz varias búsquedas a la vez».

### Una respuesta rota no es una respuesta corta

El modelo dice por qué paró de escribir en `finish_reason`: `stop` y `tool_calls` son buenas; `length`, `content_filter` y `error`, no. Y si un encargo no se puede leer, LangChain lo deja en `invalid_tool_calls`, no en `tool_calls`.

Antes no se miraba, y en `agent` era grave: una lista de encargos vacía podía significar «ya no necesito nada» o «se me ha cortado». La detective decidía sin buscar, y parecía un fallo de criterio suyo. Ahora lanza `UnusableAnswerError`, y se repite el paso.

**Primero la prueba, y que falle** (*test-driven development*, «rojo, verde»): si falla antes del arreglo y pasa después, sabemos que detecta el fallo. Como una alarma de humo: primero se le acerca humo.

De aquí sale otra idea: **«todo bien» (código 200) no quiere decir que la respuesta sirva.** Dentro puede venir un error, nada o una página web. Hay que mirar el contenido, no solo el código.

### La misma pregunta, dos respuestas distintas

La petición 12, dos veces, con el mismo modelo y los mismos textos (`openai/gpt-6-luna`, 2026-12-29):

| | Primera | Segunda | Solución |
|---|---|---|---|
| Decisión y horas | Pedir la orden, 67 | Pedir la orden, 67 | Pedir la orden, 67 |
| Búsquedas | 4 | 3 | — |
| REG-09, qué hace falta para detener | No lo cita | Sí | Sí |
| REG-10, REG-11 y REG-12 | Sí | Sí | Sí |
| De más | REG-01, REG-02 y REG-03 | REG-01 y REG-02 | — |

Un modelo no es una calculadora: escribe eligiendo entre palabras probables, y puede elegir otras cada vez. Por eso una sola prueba no dice si es bueno, y en la evaluación cada petición se hace tres veces. Y por eso las horas las calcula el código.

### Un tope de gasto no debe depender de un solo contador

Nuestro código cuenta lo gastado y para al llegar a 10 dólares al mes. Pero hay gastos que no ve, como una llamada cortada a mitad. Si un proveedor falla durante horas y cobra, la tabla dice 0 y el tope no salta. Por eso conviene otro límite que no dependa de nuestro código: el de la propia clave, en la web de OpenRouter.

### Dónde está

- `server/src/detective_on_trial/agent/graph.py`: el grafo, sus pasos y sus cruces.
- `server/src/detective_on_trial/agent/tools.py`: las herramientas y sus fichas.
- `server/src/detective_on_trial/agent/instructions.py`: lo que se le dice al modelo.
- `server/src/detective_on_trial/services/model_client.py`: la única puerta a OpenRouter.
- `server/src/detective_on_trial/services/spending_tracker.py`: la tabla de gastos y el tope.
- `server/src/detective_on_trial/terminal.py`: el comando `show-decision`.
- Por qué un grafo: [ADR-001](../piloto-1/adr/ADR-001-agent-graph.md).

## Reflexiones

### ¿Cómo se lo explicarías a alguien que no lo conoce?

Es una detective nueva que trabaja con normas. Ella piensa y pide cosas: «búscame qué es Tarsis», «cuánto dura esta orden». Pero no toca nada: quien va al archivo y hace las cuentas es la comisaría, que además le pone un máximo de seis encargos y le exige la respuesta en un formulario. La detective es el modelo, y la comisaría es el código.

### ¿Cuál ha sido el mayor reto, y cómo se ha resuelto?

Distinguir una mala decisión de una respuesta rota. Si al modelo se le cortaba la respuesta, el programa entendía «no necesito buscar nada más» y decidía sin datos. Parecía que el agente razonaba mal, y el fallo era nuestro. Lo encontró una revisión hecha por otro agente, sin conocer nuestras explicaciones. Ahora se mira por qué dejó de escribir, y si no terminó bien, se repite ese paso.

### ¿En qué otro negocio serviría, y qué cambiaría?

En las devoluciones de una tienda: el agente lee la queja, busca el pedido y las condiciones, calcula el importe y propone qué hacer. Cambiarían las herramientas y el formulario. El recorrido sería el mismo, con una persona que aprueba antes de devolver el dinero.

### ¿Qué harías distinto la próxima vez?

Probar antes con el modelo de verdad. Con uno inventado, todo pasaba. Con el de verdad se vio en dos peticiones que preguntaba seis cosas en una sola búsqueda y se perdía un dato importante. Se arregló cambiando dos frases de la ficha de la herramienta, no el buscador.

### ¿Qué decide el modelo y qué decide el código en tu agente, y por qué?

**En resumen:** El modelo decide lo que exige entender: qué le falta saber, qué busca y si las pruebas bastan para pedir la orden. El código decide lo que tiene que cumplirse siempre: ejecuta las herramientas, hace las cuentas, no deja pasar de seis usos, repite solo el paso que falla y corta a los 60 segundos o al llegar al límite de gasto. Lo reparto así porque a un modelo se le puede pedir que cumpla una norma, pero no se le puede obligar. Si algo no puede fallar, va en el código.

**Otras preguntas sobre esta pieza:**

| Pregunta | Frase |
|---|---|
| ¿Qué pasos da tu agente? | «Anuncia lo que quiere hacer, busca y calcula en bucle mientras le haga falta, y al final rellena un formulario con su decisión» |
| ¿Por qué un grafo y no un agente ya hecho? | «Porque quería controlar el recorrido: un tope de herramientas, repetir solo el paso que falla y, más adelante, esperar a una persona» |
| ¿El grafo hace que acierte más? | «No. Da control. Si acierta más o menos lo tengo que medir» |
| ¿Qué es un *reducer*? | «La función que dice cómo juntar lo nuevo con lo que ya había en el estado. La mía añade los mensajes, para no perder la conversación» |
| ¿Cómo evitas que el modelo vea algo que no debe? | «No se lo doy. La conexión va en el contexto, fuera de su vista, y una prueba revisa todo lo que recibe» |
| ¿Cómo controlas el gasto? | «Apunto cada llamada con su coste y su paso, y paro al llegar al tope. Y recomiendo otro límite en el proveedor, que no depende de mi código» |
| ¿Pruebas o evaluaciones? | «Las pruebas dicen si el código funciona. Las evaluaciones, cuánto acierta el modelo» |
