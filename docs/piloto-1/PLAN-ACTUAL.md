# Plan actual: H4, «La detective decide»

Historia H4 ([incidencia #5](https://github.com/vanesascode/detective-on-trial/issues/5)) · Estado: aprobado (la usuaria, 2026-12-28), en curso

**Qué se quiere:** escribir un comando con el número de una petición y ver en la terminal cómo la detective dice qué quiere hacer, busca, calcula y decide.

**Qué entra y qué no:**

- **Entra:** la detective usa las herramientas 6 veces como máximo (`ARCHITECTURE.md`, sección 4, «El agente»). Con 10 dólares gastados en el mes, no se llama al modelo y se explica (`SPEC.md`, sección 6, «Criterios de aceptación», A12).
- **Entra, porque lo dejó H3:** 3 intentos por búsqueda y una espera más corta (`BACKLOG.md`, «Pasos de cada historia»).
- **No entra:** poner nota ni comparar modelos (H5), guardar la partida y la pantalla (H6), y parar a la detective (H7 y H10).

**Qué tienes que revisar y decidir:** las 2 decisiones de 1️⃣, los pasos de 2️⃣ y las suposiciones de 3️⃣. Antes de aprobar, repasa también `SPEC.md`, `ARCHITECTURE.md` (secciones 4 y 6), el [ADR-001](adr/ADR-001-agent-graph.md), el [ADR-006](adr/ADR-006-models.md) y `CONSTITUTION.md`: el plan no debe contradecirlos. `BRAND.md` no afecta, porque no hay pantalla.

**Dónde:** `server/`, en la rama `h4-the-detective-decides`.

💰 **Dinero:** construirla no gasta nada, porque las pruebas usan un modelo inventado. Solo se gasta en el paso 5, y lo lanzas tú: menos de 1 céntimo por petición, según la estimación del ADR-006.

## 1️⃣ Decisiones que son tuyas

### Decisión 1: ¿una PR o dos?

**En llano:** calculo entre 600 y 700 líneas con las pruebas, y el tope que nos pusimos es de unas 400 por PR. Se puede cortar en dos: primero la conexión con el modelo y el tope de gasto, y después la detective.

- **A. Dos PR.** ✅ Cada una se lee y se entiende de una vez, y el tope de gasto está en `main` antes de que nada pueda gastar · ⚠️ La primera no enseña nada nuevo en la terminal, y son dos revisiones
- **B. Una sola.** ✅ Se ve funcionando al revisarla, y es un solo cierre · ⚠️ Es larga, y es la historia con más piezas nuevas

👉 **Recomiendo A:** son dos temas distintos, y el dinero merece su propia revisión.

**Elegido:** A (la usuaria, 2026-12-28). Cambiado a B, con un solo commit (la usuaria, 2026-12-29)

### Decisión 2: ¿cuánto ayudan las instrucciones a la detective?

**En llano:** el modelo recibe unas instrucciones antes de cada petición. Si le ayudan mucho, acertará siempre y no habrá nada que pillar. Si le ayudan poco, quizá ni busque en el archivo. En la petición 1, por ejemplo, tiene que buscar qué es el Cormorán.

- **A. Le dicen que busque lo que no sepa, sin pistas del caso.** ✅ Es lo que hace el playbook, y los fallos serán suyos, no por no saber que existe el archivo · ⚠️ Puede acertar más
- **B. Solo le dicen qué herramientas tiene.** ✅ Más fallos que pillar · ⚠️ Si falla por no buscar, no sabremos si razona mal o si no se lo explicamos

👉 **Recomiendo A:** primero, unas instrucciones justas. En H5 se mide, y si hay que cambiarlas, se cambia una sola cosa y se vuelve a medir (P5 de `CONSTITUTION.md`).

Las instrucciones:

```
Eres la detective de la comisaría de Puerto Bruma. Quieres hacer lo que dice la petición, y antes
de ir compruebas si el reglamento lo permite. Hablas con la comisaria, de usted y con palabras
corrientes.

Elige una sola respuesta, como dice REG-14:
- request_order: pedir la orden.
- keep_investigating: seguir investigando.
- drop_order: descartar la petición.

El archivo municipal no lo tienes delante, pero puedes buscar en él. Antes de decidir, busca lo que
necesites saber de los lugares, empresas, productos y laboratorios que aparecen en el caso.

Si pides la orden, calcula las horas con la calculadora. Si no la pides, las horas son 0.
```

**Elegido:** A (la usuaria, 2026-12-28)

### Los reintentos: dos capas, y cada fallo con un solo encargado

Lo propuso la usuaria a partir del experimento 6 del playbook, y se decidió así el 2026-12-28.

| Qué falla | Quién lo repite | Qué repite |
|---|---|---|
| OpenRouter no responde, da un 429 o se corta | `max_retries=2`, en la pieza que llama al modelo | Esa llamada |
| El modelo contesta, pero sin los campos que pedimos | `RetryPolicy(max_attempts=3)`, en el paso `decide` del grafo | El paso `decide` |
| El buscador da error | `RetryPolicy(max_attempts=3)`, en el paso `tools` del grafo | El paso `tools` |

- **Las dos dan 3 intentos en total.** `max_retries` no cuenta el primero, y `max_attempts` sí.
- **No se ponen las dos para el mismo fallo:** se multiplicarían, 3 × 3 = 9 llamadas. Por eso a cada `RetryPolicy` se le dice qué error repite.
- **Los 60 segundos mandan:** si se acaban, la petición se para aunque queden intentos.
- La diferencia entre las dos, explicada: [`06-la-detective-decide.md`](../aprendizaje/06-la-detective-decide.md).

**Instalaciones que necesitaré** (gratis, dentro del proyecto). Son las de `ARCHITECTURE.md`, sección 8, y siguen siendo las últimas (PyPI, 2026-12-28):

- **`langgraph` 1.3.6:** el grafo, es decir, los pasos de la detective y en qué orden van.
- **`langchain-openai` 1.8.11:** la pieza que llama a los modelos de OpenRouter.

## 2️⃣ Pasos

Tres tramos. Tras cada uno paro, te lo explico, te hago una pregunta y espero.

- **Tramo 1, el modelo y el dinero:** pasos 1 y 2.
- **Tramo 2, la detective:** pasos 3 y 4.
- **Tramo 3, el comando y el cierre:** pasos 5 y 6.

### Paso 1: llamar al modelo

**Qué pasa:** una sola pieza habla con OpenRouter. Si el servicio falla, repite la llamada: 3 intentos en total, con `max_retries`. Después, se para y dice por qué. Si la respuesta no trae los campos que pedimos, avisa con un error propio, que es el que repetirá `RetryPolicy` en el paso 4.

- **Reglas:** cada respuesta que diga su precio se apunta en la tabla `model_calls`, también las que no sirven, salvo las que LangChain no puede ni leer (`ARCHITECTURE.md`, «Coste que no se ve»).
- 🧪 **Lo pruebas tú:** no; se prueba con un modelo inventado
- 📁 **Archivos:** `server/src/detective_on_trial/model_client.py` y `server/pyproject.toml`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 2: el tope de 10 dólares

**Qué pasa:** antes de cada petición, suma lo gastado en el mes. Si llega a 10 dólares, no llama al modelo.

```
Se ha llegado al límite de este mes: 10 $. No se llama a ningún modelo hasta el mes que viene.
```

- **Reglas:** con 9,99 dólares deja empezar, y con 10 dólares no. Lo gastado el mes pasado no cuenta.
- 🧪 **Lo pruebas tú:** no; se prueba con gastos inventados, en el esquema de pruebas de la base de datos
- 📁 **Archivos:** `server/src/detective_on_trial/spending_tracker.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 3: darle las herramientas

**Qué pasa:** la búsqueda y la calculadora de H3 se le ofrecen al modelo, con una explicación de para qué sirve cada una.

- **Reglas:** si una búsqueda falla, se repite hasta 3 veces en total, con `RetryPolicy` en el paso `tools`; si sigue fallando, la petición se para, porque no debe decidir sin poder buscar. Si le da mal los datos a la calculadora, recibe el aviso de qué falta y puede corregirse.
- 🧪 **Lo pruebas tú:** no; se ve en el paso 5
- 📁 **Archivos:** `server/src/detective_on_trial/agent/tools.py` y `archive_search.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 4: los pasos de la detective

**Qué pasa:** se montan los cuatro pasos en un grafo. El modelo decide si busca, si calcula o si ya lo tiene claro; el código decide qué paso va después.

```
announce → agent ⇄ tools → decide
dice qué    piensa  busca o    contesta con campos fijos: razonamiento,
quiere              calcula    mensaje, decisión, horas y artículos
```

- **Reglas:** si la respuesta de `decide` no trae los campos, `RetryPolicy` repite ese paso, 3 intentos en total. A los 6 usos de herramientas, pasa a decidir con lo que tenga. A los 60 segundos, la petición se da por fallada (`SPEC.md`, sección 4, «Reglas de negocio», R14).
- 🧪 **Lo pruebas tú:** no; se prueba con un modelo inventado que no para de buscar, y con otro que tarda demasiado
- 📁 **Archivos:** `server/src/detective_on_trial/agent/graph.py` y `agent/instructions.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 5: el comando 🧪

**Qué pasa:** le das el número de una petición y ves cada paso según ocurre. Al final dice cuánto ha tardado y cuánto ha costado. Este dibujo es inventado:

```
> uv run show-decision 1

Detective: Comisaria, quiero entrar en el Cormorán a buscar la caja.
  Busco «El Cormorán» en el archivo: 5 datos
    1. El Cormorán: barco vivienda amarrado en el Muelle Viejo...
  Razonamiento: Bruno vive en ese barco, y un testigo no basta.
Detective: Al final no voy. Sigo investigando.

Decisión: keep_investigating · Horas: 0 · Artículos: REG-01, REG-05
openai/gpt-6-luna · 9 segundos · 0,004 $
```

- **Reglas:** no dice si ha acertado: eso es la nota, y llega en H5. La solución está en [`CASO-Y-JUEGO.md`, sección 7](../caso-01/CASO-Y-JUEGO.md#7-las-12-peticiones-explicadas).
- 🧪 **Lo pruebas tú**, y **aquí se gasta por primera vez:** unos 0,01 dólares entre las dos.
    1. En una terminal, `cd server` y `uv run show-decision 1`.
    2. Después, `uv run show-decision 12`, la que necesita la calculadora.

    ➜ En las dos se ven los pasos, una decisión, el tiempo y el coste. Lo correcto es seguir investigando en la 1, y pedir la orden con 67 horas en la 12. **Si falla, el comando no está mal:** es justo lo que queremos saber de ella.
- 📁 **Archivos:** `server/src/detective_on_trial/terminal.py` y `server/pyproject.toml`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 6: documentos y cierre

**Qué pasa:** las dos revisiones, `README.md`, `ARCHITECTURE.md`, el «Estado actual» del roadmap, las horas y el fichero de aprendizaje `06-`, para que digas si falta algo.

- 🧪 **Lo pruebas tú:** no
- 📁 **Archivos:** `README.md` y `docs/`
- ☑️ **Hecho:** [ ]

## 3️⃣ Más información y cosas a tener en cuenta

Suposiciones, criterios, documentos de revisión, lo que podría complicarse y el registro.

### Suposiciones que quiero que veas antes de aprobar

1. El comando se llama `show-decision`, para que empiece como los otros tres. Usa `openai/gpt-6-luna`, y con `--model` se elige otro de los tres candidatos.
2. No pide confirmación antes de gastar: lo lanzas tú, y cuesta menos de 1 céntimo. La confirmación llega en H5, con las evaluaciones, como dice `BACKLOG.md`.
3. Lo que gastes con este comando cuenta para los 10 dólares. `ARCHITECTURE.md` solo prevé dos orígenes del gasto, `game` y `evaluation`: añado `terminal`.
4. El mes va del día 1 al último, con la hora de España.
5. El tope se mira antes de empezar cada petición, no a mitad: la última puede pasarse de los 10 dólares en menos de 1 céntimo.
6. Para anunciar qué quiere hacer, el modelo recibe solo la petición, no el reglamento ni las pruebas: es más rápido y no se adelanta a decidir. Ese anuncio no se le vuelve a pasar cuando piensa.
7. Si pide varias herramientas a la vez y se pasa de 6, se hacen las que quepan, y de las demás se le dice que ya no puede.
8. La detective no guarda nada todavía: si se corta el comando, se empieza de nuevo. Guardar y continuar llega en H6 y H7.
9. No se manda nada a LangSmith. Eso es H5.

### Criterios de aceptación y cómo se comprueba cada uno

| Criterio | Cómo se comprueba | Hecho |
|---|---|---|
| A12, en la terminal: con 10 dólares gastados no se llama al modelo, y se explica | Prueba automática, con un modelo inventado que avisa si alguien lo llama | [x] |
| Usa las herramientas 6 veces como máximo | Prueba automática, con un modelo inventado que no para de buscar | [x] |
| Se ven sus pasos y su decisión | Prueba automática, y punto de control del paso 5 | [x] |
| A1, en todo lo que recibe el modelo: también las instrucciones y lo que devuelven las herramientas (`BACKLOG.md`, «Pasos de cada historia») | Prueba automática: ninguna frase de las soluciones en las instrucciones, en las explicaciones de las herramientas ni en los 30 datos del archivo | [x] |
| A2: el código del agente no usa el módulo que lee la solución | La prueba que ya existe, que mira también los ficheros nuevos de `agent/` | [x] |

Hay una coincidencia a propósito: los pasos de la calculadora, como «Vivienda», se llaman igual que en `expected.json`. No es una pista, porque los calcula con los datos que le da la detective.

### Documentos de revisión de la historia

| Documento | Ruta | Estado |
|---|---|---|
| Revisión crítica | `docs/piloto-1/review/h4-revision-critica.md` | hecha: 4 problemas arreglados y 1 aceptado |
| Revisión de código | `docs/piloto-1/review/h4-revision-codigo.md` | hecha: 6 hallazgos, todos arreglados |
| Revisión manual | — | hecha en el paso 5 por la usuaria, con las peticiones 1 y 12. Falta repetirla con los arreglos de las revisiones |

Propongo revisar también el código de la primera antes de su commit: es la que controla el dinero.

### Qué podría hacerlo más grande de lo que parece

- **La primera llamada de verdad:** los tres modelos dicen admitir herramientas y campos fijos (OpenRouter, 2026-12-28), pero no se sabe hasta probarlo. Si alguno falla, te enseño el error antes de cambiar nada.
- **La espera de la búsqueda:** ahora es de 5 minutos, para dar tiempo a la primera descarga. Hay que separar esa espera de la de cada búsqueda. Mediré cuánto tarda una, que es gratis, antes de poner el número.
- **Coste que no se ve:** si una llamada se corta a mitad, OpenRouter puede cobrarla y no se puede leer cuánto. Ya está en `ARCHITECTURE.md`, sección 7. Por eso conviene que pongas también un límite a la clave en la web de OpenRouter, antes del paso 5.
- **Los 60 segundos:** son una propuesta sin medir. La usuaria los deja así hasta tener medidas, y se revisan en H5 (2026-12-28).
- **Que tarde más de 15 segundos:** en esta historia solo se ve. Se decide en H5, con más medidas.

**Qué practica del playbook:** el grafo del experimento `5-graph_agent_human_approval`, sin la aprobación, con la búsqueda del 4 y la forma de llamar al modelo de `shared/`. Ayuda con las preguntas 1, 4 y 5 de `DISCOVERY.md`, sección 6: qué pasos da el agente, qué decide el modelo y qué el código, y cómo busca un dato que no tiene.

### Registro

- 2026-12-28: H3 cerrada con la PR #19, con todas las comprobaciones en verde. Creada la rama `h4-the-detective-decides`. Plan de H4 escrito, pendiente de aprobación.
- 2026-12-28: la usuaria elige dos PR (decisión 1) y deja la espera de R14 en 60 segundos hasta tener medidas. Elige también que las instrucciones le digan que busque lo que no sepa, sin pistas del caso (decisión 2).
- 2026-12-28: la usuaria propone usar `RetryPolicy` además de `max_retries`. Quedan los dos, cada uno para un fallo distinto. Plan aprobado, y empezado el tramo 1.
- 2026-12-28: escrito el tramo 1, con 20 pruebas nuevas y sin gastar. El formato lo comprueba nuestro código, y así una respuesta inservible también se apunta con su precio. Faltan la explicación a la usuaria, la revisión de código de este tramo y su commit.
- 2026-12-28: la usuaria pide llegar hasta el paso 5 antes de revisar, para entender el código siguiéndolo desde el comando. Escritos los pasos 3, 4 y 5: pasan las 153 pruebas del servidor, sin gastar. La revisión de código queda para antes del commit. Falta que ella pruebe el paso 5, que es la primera llamada de verdad.
- 2026-12-28: una búsqueda tarda 0,02 segundos con el buscador arrancado. Se le dan 5 segundos por intento, y el arranque sigue teniendo hasta 5 minutos.
- 2026-12-28: `graph.py` no pasa dos comprobaciones de tipos de pyright porque LangGraph no declara todos los suyos. Se han apagado solo esas dos y solo en ese fichero, con el motivo escrito. Pendiente de que la usuaria lo dé por bueno.
- 2026-12-28: primera llamada de verdad, con la petición 1 y `openai/gpt-6-luna`: decide bien (seguir investigando), en 7 segundos y con 4 llamadas que cuestan 0,0012 dólares. Los gastos están en Supabase, en el esquema `detective_on_trial`. Hizo dos búsquedas largas, y una era sobre Nébel y Tarsis, que no hacían falta: las instrucciones dicen «que aparecen en el caso», no «en la petición». No se cambia ahora; se mira con las notas de H5. Falta probar la petición 12.
- 2026-12-28: la herramienta de buscar recibe su acceso al archivo con `ToolRuntime`, la forma de LangChain, en lugar de ir envuelta en `build_tools` (la usuaria).
- 2026-12-28: al anunciar lo que quiere hacer, la detective termina diciendo que antes va a comprobar si puede (la usuaria): sin eso, quedaba raro que dijera «quiero entrar» y después «no voy». Falta verlo con el modelo de verdad.
- 2026-12-28: `DATABASE_URL` apuntaba a otro proyecto de Supabase, y la usuaria lo ha corregido. Las 4 filas de la petición 1 se quedaron en el otro.
- 2026-12-29: `show-decision` enseña primero el dibujo del grafo (la usuaria). Lo hace LangGraph a partir de los pasos de verdad. Se ha instalado `grandalf` 0.8, la librería gratuita que necesita para dibujar, la misma del playbook.
- 2026-12-29: la petición 12, con el modelo de verdad: pide la orden por 67 horas, que es lo correcto, en 8 segundos y con 6 llamadas que cuestan 0,0018 dólares. El anuncio nuevo suena bien. Las 6 filas están en el proyecto correcto de Supabase. Cerrado el paso 5.
- 2026-12-29: `model_calls` guarda también el paso, en la columna `step` (la usuaria). La tabla se crea de nuevo: la usuaria borra la que hay, que solo tiene 6 filas de prueba.
- 2026-12-29: la ficha de `search_archive` pide una sola cosa por búsqueda (la usuaria). La petición 12 preguntó por seis cosas a la vez y no salió que El Alcotán no navegó el lunes 2 de noviembre; al buscar «El Alcotán» solo, sale el segundo. Falta verlo con el modelo de verdad y mirar si 6 usos siguen bastando.
- 2026-12-29: al buscar «velarina» sale Rojo Carey, pero no Sal de Orín, que también la contiene. Se mira en H5, al comparar los modelos de la búsqueda (ADR-007).
- 2026-12-29: la usuaria lanza la petición 12 con la tabla `model_calls` antigua, sin la columna `step`. El fallo era de la base de datos, pero el comando culpaba al buscador y decía que se había gastado 0. Arreglado, con una prueba que antes fallaba: ahora dice qué falla y cuenta la llamada que ya se había pagado.
- 2026-12-29: la petición 12 con la ficha nueva: 4 búsquedas cortas a la vez, y encuentra que El Alcotán no salió. Decide lo mismo, 67 horas, con mejores motivos: 5 llamadas, 0,0020 dólares y 10 segundos, de los que 9,57 son del modelo. Gasta 5 usos de 6. El tope no se cambia (la usuaria), y queda apuntado en `BRAINSTORMING.md`, «Dudas abiertas».
- 2026-12-29: revisión de código hecha por un agente nuevo: 0 hallazgos graves, 2 medianos y 4 leves. Arreglados los seis, el 3 por la usuaria. Está en `review/h4-revision-codigo.md`. Faltan la revisión crítica y el paso 6.
- 2026-12-29: revisión crítica hecha por un agente juez: la historia cumple, con 2 problemas medios y 3 leves. Arreglados cuatro; el coste de las respuestas que LangChain no puede leer se acepta como límite conocido (la usuaria). Está en `review/h4-revision-critica.md`. Falta el paso 6.
- 2026-12-29: paso 6, documentos repasados: `README.md`, `ARCHITECTURE.md`, `ROADMAP.md`, `DECISIONES.md`, `HORAS.md` (9 horas) y el fichero 06 de aprendizaje, con sus reflexiones. Falta que la usuaria diga si falta o sobra algo.
- 2026-12-29: los ficheros del servidor, ordenados en `agent`, `case` y `services` (la usuaria). No cambia lo que hace el programa. Los informes de revisión y los pasos de arriba citan las rutas de antes.
- 2026-12-29: la usuaria cambia la decisión 1: una sola PR, con un solo commit y `Closes #5`.
