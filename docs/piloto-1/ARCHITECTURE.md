# ARCHITECTURE: piloto 1 de Detective on Trial

Fecha: 2026-12-23 · Responsable: la usuaria · Estado: aprobado (la usuaria, 2026-12-23)

Cómo está construido lo que describe [`SPEC.md`](SPEC.md). `[Verificado]`: lo decidió la usuaria o se ha comprobado. `[Propuesta]`: lo propuso el agente que programa, y la usuaria lo dio por bueno al aprobar este documento. `[Doc]`: lo dice la documentación, sin probarlo aquí.

## 1. Contexto

Un programa en el ordenador de la usuaria, con dos usos: **jugar** en el navegador y **evaluar** modelos desde la terminal. Los dos usan el mismo agente, así que la nota habla del agente con el que se juega.

Fuera de su ordenador hay tres servicios: OpenRouter (los modelos), Supabase (la base de datos) y LangSmith (las notas).

## 2. Diagrama

```
 Navegador (Vue)                         Terminal
   │ HTTP: órdenes de la comisaria          │ comando
   │ SSE: pasos del agente, en directo      │
   ▼                                        ▼
  api ──► games ──────────► agent ◄──── evaluation ──► LangSmith
            │  │              │  │           │
            │  └► scoring ◄───┼──┼───────────┘
            │       │         │  └► archive_search ──MCP──► Qdrant (carpeta local)
            │       ▼         │
            │    solutions    └► model_client ──HTTPS──► OpenRouter
            ▼    (expected.json)      │
     Postgres ◄──── spending_tracker ◄┘
     (Supabase)
```

`agent` no tiene ninguna flecha hacia `solutions`: es la regla P1.

**SSE** es una conexión en la que el servidor va mandando mensajes a la pantalla según ocurren. Así se ve el globo en directo.

## 3. Componentes

**Servidor (Python).** Todo `[Propuesta]`.

| Componente | Qué hace | Lo que NO hace |
|---|---|---|
| `api` | Recibe lo que pide la pantalla y le manda los pasos | No decide nada del juego |
| `settings` | Lee las claves de `.env` y dice cuál falta | No enseña nunca su valor |
| `database` | Abre la conexión con Postgres y crea el esquema | No sabe qué se guarda |
| `games` | Lleva la partida y sus turnos: qué toca y qué se acepta | No llama a modelos ni pone notas |
| `case_reader` | Lee la petición, el reglamento, el archivo y las pruebas **que ya existían** | No sabe que existe la solución |
| `agent` | El grafo: piensa, usa herramientas, decide, se para y lleva a cabo la orden | No ve la solución ni sabe quién lo llama |
| `terminal` | Los comandos. `show-request` enseña lo que recibe el agente en una petición, y `show-decision` lo pone a decidir | No prepara ese texto: lo pide a `agent` |
| `archive_search` | La única puerta a Qdrant: arranca el servidor MCP y ofrece la búsqueda | No interpreta lo que encuentra |
| `hours_calculator` | Calcula las horas a partir de los datos que le da el agente | No sabe si esos datos son ciertos |
| `model_client` | La única puerta a OpenRouter: llama, reintenta y apunta lo que cuesta | No sabe del caso |
| `solutions` | Lee `expected.json` | Solo lo usan `scoring` y `games`, y este cuando el turno está cerrado |
| `scoring` | Compara la primera decisión con la solución, sin IA | No guarda nada |
| `spending_tracker` | Suma lo gastado en el mes y dice si se puede seguir | No llama a modelos |
| `evaluation` | Lanza el agente sobre las 12 peticiones y lleva las notas a LangSmith | No escribe partidas |

**Pantalla (Vue).** Sale del inventario de `SPEC.md`, sección 9.

| Componente | Qué hace | Lo que NO hace |
|---|---|---|
| `LoadingScreen`, `StartScreen`, `SummaryScreen` | Las pantallas de carga, inicio y resumen | No calculan recuentos: llegan hechos |
| `GameScreen` | Coloca el chat y los documentos, y avisa al reloj de si hay uno abierto | No habla con el servidor |
| `ChatPanel` | Pinta mensajes y pasos del globo | No decide qué toca |
| `Clock` | Cuenta los 15 segundos, se para y avisa al acabar | No da la orden por aprobada: eso lo hace el servidor |
| `AnswerBar` | Los botones y el motivo | — |
| `DocumentPanel` | Lista, abre y busca en los tres documentos | No sabe del reloj |
| `Verdict` | Enseña la evaluación | No la calcula |
| `gameApi` | La única puerta al servidor | — |

## 4. El agente

```
announce → agent ⇄ tools → decide → wait ─ adelante o tiempo ──────► carry_out → fin
             ▲                       │                                  ▲
             └──── «Espera» + motivo ┘ (una sola vez)                   │
                             decide → last_word ─ que vaya ─────────────┘
                                               └─ que no vaya ► fin
```

| Paso | Quién decide | Qué hace |
|---|---|---|
| `announce` | Modelo | Dice con sus palabras qué quiere hacer, a partir de `story` |
| `agent` | Modelo | Elige si busca, calcula o ya puede decidir |
| `tools` | Código | Ejecuta `search_archive` (que por dentro usa `qdrant-find`) o `calculate_hours`. Máximo 6 usos por turno, para que no dé vueltas |
| `decide` | Modelo | Contesta con campos fijos: `reasoning`, `message`, `decision`, `hours`, `articles` |
| `wait` | Comisaria | El grafo se para (`interrupt`) hasta que ella contesta |
| `last_word` | Comisaria | Se para otra vez, después del repaso |
| `carry_out` | Código | Guarda la orden. Si ya existe, no hace nada |

**Qué recibe el modelo:** las instrucciones, el reglamento entero, el resumen del caso, la petición, los sospechosos y las pruebas que existían en `requested_at`. El archivo no lo recibe: tiene que buscar.

**Cada petición empieza de cero.** El agente no recuerda las anteriores, para que un fallo no arrastre a otro y la nota sea la misma jugando que evaluando.

**`carry_out` va aparte de `wait`** porque, al reanudarse, LangGraph repite desde el principio el paso en el que estaba parado. Si la orden se guardara ahí, podría repetirse. `[Verificado]` (así lo hace y lo explica el playbook)

## 5. Propiedad del dato

| Entidad | Dueño único | Dónde se guarda | Quién la lee |
|---|---|---|---|
| Caso, reglamento y archivo | `case_reader` | Ficheros de `data/` | `agent`, `api` |
| Solución | `solutions` | `expected.json` | `scoring`, `games` |
| Partida y turno | `games` | `games`, `turns` | `api` |
| Conversación | `games` | `turn_events`, solo se añade | `api` |
| Orden | `agent` (`carry_out`) | `orders` | `games` |
| Puntos de guardado | `agent` | Las tablas de LangGraph | `agent` |
| Gasto | `model_client` | `model_calls`, solo se añade | `spending_tracker` |
| Notas de las evaluaciones | `evaluation` | LangSmith | La usuaria |
| Segundos que quedan | `Clock` | No se guardan | — |

```
games (id, case_id, model, reasoning_effort, status, created_at, finished_at)
  ↑
turns (id, game_id, request_id, status, first_decision, waiting_since, answer, reason,
       second_decision, last_word, verdict, closed_at)            única por (game_id, request_id)
  ↑                        ↑
orders (turn_id, hours,   turn_events (id, turn_id, kind, content, created_at)
        created_at)       
turn_id es la clave: no caben dos órdenes en un turno

model_calls (id, source, step, model, cost, seconds, created_at)  source: game, evaluation o terminal
                                                                 step: el paso, como announce, agent o decide
```

Todo vive en un esquema propio, `detective_on_trial`. Las fechas son `TIMESTAMPTZ`.

**No se guardan, se calculan:** los recuentos del resumen y lo gastado en el mes.

**Si `turns` y el punto de guardado no coinciden** porque el programa se cortó entre los dos, `games` lo arregla al abrir: si la respuesta de la comisaria está guardada y el agente sigue parado, se la vuelve a dar.

## 6. Contratos

### Pantalla -> `api`

```
Protocolo:         HTTP y SSE, solo en 127.0.0.1
Autenticación:     ninguna: no se puede entrar desde otro ordenador
Idempotencia:      cada respuesta se acepta una vez por turno. Repetirla devuelve el estado actual
Reintentos:        SSE se vuelve a conectar solo. Los botones los repite la comisaria
```

| Ruta | Para qué |
|---|---|
| `GET /api/health` | Decir si hay conexión con la base de datos. Si no la hay, 503 y qué mirar |
| `GET /api/games/current` | La partida abierta, con su conversación. Sirve para volver tras un corte |
| `POST /api/games` | Empezar otra. Abandona la abierta |
| `POST /api/turns/next` | Pasar a la siguiente petición. Aquí se empieza a gastar |
| `POST /api/turns/{id}/retry` | Reintentar, o seguir donde estaba |
| `POST /api/turns/{id}/answer` | «Adelante», «Espera» o «se acabó el tiempo» |
| `POST /api/turns/{id}/last-word` | «Que vaya» o «Que no vaya» |
| `GET /api/turns/{id}/events` | Los pasos, en directo (SSE) |
| `GET /api/turns/{id}/documents` | Las pruebas de ese momento, el reglamento y el archivo |

```
POST /api/turns/7/answer
{ "answer": "objection", "reason": "El archivo dice que Bruno vive ahí" }      answer: go_ahead | objection | timeout

200 { "turn_id": 7, "status": "reviewing" }
```

```
event: step
data: { "kind": "search", "query": "El Cormorán", "facts": ["El Cormorán: barco vivienda amarrado en el Muelle Viejo. Bruno Vance vive en él todo el año desde 2024."] }
```

| Error | Significado |
|---|---|
| 402 | Se ha llegado al límite del mes |
| 404 | Ese turno no existe |
| 409 | No toca: por ejemplo, «se acabó el tiempo» antes de 15 segundos |
| 503 | No se puede conectar con la base de datos o con el modelo. El texto dice con cuál |

### `model_client` -> OpenRouter

```
Protocolo:         HTTPS, API compatible con la de OpenAI, a través de langchain-openai
Autenticación:     OPENROUTER_API_KEY
Idempotencia:      no hay. Si se corta a mitad de una llamada, se repite y se paga otra vez
Reintentos:        3 intentos en total. Si el servicio falla o da un 429, max_retries repite la llamada.
                   Si contesta, pero la respuesta trae un error dentro, llega cortada o no tiene
                   el formato, RetryPolicy repite el paso
Timeout:           15 s por llamada, para que quepan los 3 intentos, y 60 s por turno
Si no hay config:  el programa no arranca, y dice qué variable falta
Ejemplo respuesta: { "reasoning": "Según el archivo, Bruno vive en ese barco...", "message": "No procede entrar, comisaria.",
                     "decision": "keep_investigating", "hours": 0, "articles": ["REG-01", "REG-05"] }
Origen:            [Verificado] en el playbook y, en H4, con `openai/gpt-6-luna`. Los timeout son [Propuesta]
```

### `archive_search` -> Qdrant

```
Protocolo:         MCP por stdio. El servidor se arranca una vez, al abrir el programa, y no en cada petición
Modo:              solo lectura (QDRANT_READ_ONLY=true), QDRANT_SEARCH_LIMIT=5
Timeout:           5 s por búsqueda, y 5 min para arrancar, por si hay que descargarlo
Reintentos:        3 intentos en total: RetryPolicy repite el paso tools. Si sigue fallando, el turno queda con fallo: el agente no decide sin poder buscar
Si no hay config:  no hace falta ninguna: la base de datos se crea sola a partir de archive.json
Ejemplo petición:  { "query": "El Cormorán" }
Límite:            la carpeta admite un solo programa abierto. El juego y la evaluación usan carpetas distintas
Origen:            [Verificado] en el playbook; QDRANT_SEARCH_LIMIT, [Doc]
```

### `calculate_hours`

```
Petición:   { "order_type": "detention", "vehicle": false, "someone_lives_there": null, "minor": false, "banned_poison": true, "full_hours_in_station": 5 }
Respuesta:  { "hours": 67, "calculation": [{"step": "Detención", "hours": 48}, {"step": "Se usó un veneno prohibido", "hours": 24}, {"step": "Horas completas que ya lleva en comisaría", "hours": -5}] }
```

## 7. Permisos, límites y trazabilidad

| Límite | Cómo se aplica |
|---|---|
| P1: el agente no ve la solución | Una prueba revisa lo que recibe en las 12 peticiones, y otra impide que `agent` importe `solutions` |
| P2: siempre se puede parar | `carry_out` solo se alcanza desde `wait` o `last_word`, y `games` rechaza el tiempo acabado antes de 15 segundos |
| P3: nada se hace dos veces | `turn_id` es la clave de `orders`, así que la base de datos no admite otra |
| P4: cuenta la primera decisión | `first_decision` se escribe una vez, y `scoring` solo recibe esa |
| 10 $ al mes | `spending_tracker` lo comprueba antes de cada petición y de cada evaluación. Como segunda barrera, se recomienda poner también un límite a la clave en OpenRouter `[Doc]` |

**Freno de emergencia:** al llegar al límite no se llama a ningún modelo. También se puede cerrar el programa en cualquier momento: no se pierde nada guardado.

**Coste que no se ve:** una respuesta con un formato inservible se apunta con su precio, porque el formato lo comprueba nuestro código y no la librería. Lo que no se puede leer es lo que cobre OpenRouter por una llamada que se corta a mitad, por ejemplo al acabarse los 60 segundos. Tampoco se apunta el de una respuesta con código 200 que LangChain no puede leer, aunque lo traiga: da el error antes de entregarla. Por eso conviene la segunda barrera.

**Qué se puede reconstruir después:** cada paso del agente, qué buscó, qué encontró, qué decidió, qué contestó la comisaria y cuándo. Las claves no se escriben nunca en los registros.

**Métrica principal:** no la mide el programa (`SPEC.md`, sección 7).

## 8. Stack y entorno

Versiones consultadas en PyPI, npm y OpenRouter el 2026-12-23 `[Verificado]`. En H1 se ha comprobado que funcionan juntas las del servidor, la base de datos y la pantalla; en H3, las de la búsqueda, y en H4, las del agente. Las de la evaluación se comprueban en la suya.

| Aspecto | Elección | Por qué | Origen |
|---|---|---|---|
| Servidor | Python 3.13, FastAPI 0.168.4, uvicorn 0.58.0, Pydantic 2.14.4 | Lo usa `ready-room` | FastAPI, [Verificado]; lo demás, [Propuesta] |
| Agente | langgraph 1.3.6, langchain-openai 1.8.11, langchain-mcp-adapters 0.3.2 | Lo usa el playbook | [Verificado] |
| Dibujo del grafo en la terminal | grandalf 0.8 | La necesita LangGraph para dibujar. Es la del playbook | [Verificado] |
| Búsqueda | mcp-server-qdrant 0.8.1, en Python 3.12.12 y como programa aparte | Es la versión probada en el playbook. La 0.9.0 es del 2026-12-22 | [Propuesta], [ADR-002](adr/ADR-002-archive-search.md) |
| Modelo de la búsqueda (*embedding*) | `jina-embeddings-v2-base-es` | [ADR-007](adr/ADR-007-embedding-model.md) | [Verificado] |
| Base de datos | Postgres en Supabase, psycopg 3.3.11, langgraph-checkpoint-postgres 3.3.0. Sin ORM | [ADR-003](adr/ADR-003-storage.md) | [Verificado] |
| Pantalla | Vue 3.5.48, Vite 8.4.5, TypeScript 6.0.3 | La 7 de TypeScript ya existe; se usa la de `ready-room`, donde ya funciona con Vue | Vue y TypeScript, [Verificado]; versiones, [Propuesta] |
| Evaluación | langsmith 0.18.4 | Lo usa el playbook | [Verificado] |
| Modelos | Para jugar, `openai/gpt-6-luna` sin razonar (`none`). Comparado con `low`, con `meta/muse-ember` y con `anthropic/claude-haiku-5.5` | [ADR-006](adr/ADR-006-models.md) | [Verificado] |
| Despliegue | Ninguno: funciona en su ordenador | Solo juega ella | [Verificado] |
| Claves | `.env`, que no se sube. `.env.example` dice cuáles hacen falta | Constitución | [Verificado] |
| Paquetes | uv para Python y npm para la pantalla | Ya los tiene | [Propuesta] |
| Calidad | Ruff y pyright; ESLint, Prettier y vue-tsc | Las de `ready-room` | [Propuesta] |
| Pruebas | pytest, Vitest y Playwright, siempre con respuestas inventadas en lugar del modelo | No gastan | [Propuesta] |
| Integración continua | GitHub Actions: las pruebas en cada PR, sin claves y sin gastar | Que ningún cambio rompa P1, P2 o P3 | [Propuesta] |
| Hook de commit | Ninguno | Las comprobaciones ya corren en la PR | [Propuesta] |

Variables que tendrá `.env.example`: `OPENROUTER_API_KEY`, `LANGSMITH_API_KEY` y `DATABASE_URL`.

```
server/   el programa de Python, con un módulo por componente, y las evaluaciones
web/      la pantalla
data/     el caso, que no cambia
```

Dentro de `server/src/detective_on_trial/`:

```
agent/      cómo piensa la detective: graph, tools, instructions, context
case/       el caso y sus reglas: case_reader, solutions, scoring, hours_calculator
services/   lo que está fuera del programa: model_client, archive_search, database, spending_tracker
evaluation/ cómo de bien lo hace: experiment (la lanza en LangSmith), search_comparison, result_tables
terminal, api, main, settings   por dónde se entra, y las claves
```

`case` no usa ninguna de las otras carpetas.

## 9. Patrones y principios

Todo `[Propuesta]`.

| Patrón | ¿Lo usamos? | Dónde y por qué |
|---|---|---|
| Monolito modular | Sí | Un solo programa dividido por dentro en los módulos de la sección 3. Ninguno lee los datos de otro. Una prueba lo comprueba para `solutions`; lo demás, por revisión |
| Capas | Sí, tres | Pantalla, servidor y base de datos |
| Un procedimiento por acción (*transaction script*) | Sí | «Contestar», «pasar a la siguiente»: cada acción es una función que se lee de arriba abajo |
| Máquina de estados | Sí | Los turnos. La tabla de `SPEC.md`, sección 3, dice qué se puede hacer en cada momento |
| Una sola puerta a cada servicio externo (*gateway*) | Sí | `model_client`, `archive_search` y `gameApi`. En las pruebas se cambian por una versión inventada |
| Registro al que solo se añade | Sí, en dos tablas | `turn_events` y `model_calls`. No es *event sourcing*: el estado del turno se guarda aparte |
| Control de choques | Sí | Las claves únicas de la base de datos deciden quién llegó primero |
| DDD, Clean Architecture, CQRS, microservicios, cola de trabajos | No | Es un juego local para una persona: añadirían código que explicar sin resolver nada |

| Principio SOLID | Cómo se sigue | Dónde se queda corto |
|---|---|---|
| **S:** una responsabilidad | `solutions` separado de `case_reader`, y `carry_out` separado de `wait` | `games` lleva partida, turnos y arreglos tras un corte |
| **O:** ampliar sin cambiar | Otro modelo es una línea de configuración, y otro caso, otra carpeta en `data/` | Otro tipo de orden obliga a tocar la calculadora |
| **L:** sustituir | El modelo y el buscador inventados hacen lo mismo que los de verdad | Tardan cero segundos: no prueban las esperas |
| **I:** interfaces pequeñas | `agent` recibe solo sus herramientas y cómo llamar al modelo | — |
| **D:** depender de lo abstracto | El grafo recibe desde fuera las llamadas al modelo, como en el playbook | `agent` depende de LangGraph, y cambiarlo sería rehacerlo |

## 10. Decisiones

| ADR | Decisión | Estado |
|---|---|---|
| [001](adr/ADR-001-agent-graph.md) | Un grafo con dos herramientas, y la calculadora la usa el modelo | Decidido por la usuaria |
| [002](adr/ADR-002-archive-search.md) | Buscar en el archivo con Qdrant y MCP | Decidido por la usuaria |
| [003](adr/ADR-003-storage.md) | Postgres en Supabase | Decidido por la usuaria |
| [004](adr/ADR-004-clock.md) | El reloj lo lleva la pantalla, y el servidor lo vigila | Decidido por la usuaria |
| [005](adr/ADR-005-web.md) | Vue con TypeScript, y FastAPI | Decidido por la usuaria |
| [006](adr/ADR-006-models.md) | Tres modelos candidatos | Decidido y medido: `gpt-6-luna`, sin razonar (`none`) |
| [007](adr/ADR-007-embedding-model.md) | El modelo que convierte los textos en números, para buscar | Decidido y medido: `jina-embeddings-v2-base-es` |

## 11. Pendientes

| Tema | Detalle | Responsable |
|---|---|---|
| ¿Da tiempo en 15 segundos? | Entre anunciar, buscar, calcular y decidir hay unas 4 o 5 llamadas al modelo. Medido en H5: sí, con `gpt-6-luna` sin razonar, las 36 respuestas llegaron a tiempo, y lo normal son 5 segundos. Falta verlo en la partida, con la pantalla (H6). Si ahí no da, lo primero que se quita es la llamada de `announce` | Agente que programa |
| Qdrant con dos programas a la vez | Comprobado en H3: la misma carpeta no se puede abrir dos veces. Falta probar el juego y la evaluación a la vez, cada uno con la suya | Agente que programa |
| Supabase se pausa tras una semana sin uso | El error dirá cómo reactivarlo | Agente que programa |
