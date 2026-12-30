# Plan actual: H5, «Comparar modelos»

Historia H5 ([incidencia #5](https://github.com/vanesascode/detective-on-trial/issues/5)) · Estado: aprobado (la usuaria, 2026-12-29), en curso

**Qué se quiere:** lanzar las 12 peticiones con cada modelo, ver sus notas en LangSmith y elegir con cuál se juega.

**Qué entra y qué no:**

- **Entra:** las notas, el coste previsto con su confirmación, y la tabla de los modelos (`SPEC.md`, sección 5, «Flujo 4: evaluar un modelo» y «Las notas»). Son los criterios A9, A12, A13 y A15 (`SPEC.md`, sección 6, «Criterios de aceptación»).
- **Entra:** elegir antes el modelo de la búsqueda, entre 3 ([ADR-007](adr/ADR-007-embedding-model.md)).
- **No entra:** cambiar las instrucciones de la detective para que acierte más, ni la pantalla (H6), ni el texto que explica los fallos a quien juega (H8).

**Qué tienes que revisar y decidir:** las 2 decisiones de 1️⃣, los pasos de 2️⃣ y las suposiciones de 3️⃣. Antes de aprobar, repasa también `SPEC.md` (sección 5), `ARCHITECTURE.md` (secciones 3 y 6), el [ADR-006](adr/ADR-006-models.md), el ADR-007 y `CONSTITUTION.md` (P1, P4, P5 y P6): el plan no debe contradecirlos. `BRAND.md` no afecta, porque no hay pantalla.

**Dónde:** `server/`, en una PR y con la rama `h5-compare-models`, que crearé cuando me digas que sí.

💰 **Dinero:** escribirla no gasta nada. Lo que lanzas tú son 120 peticiones: unos 0,24 dólares si todas cuestan como la más cara de H4 (0,0020). Los otros dos modelos no se han probado nunca y pueden costar más.

## 1️⃣ Decisiones que son tuyas

### Decisión 1: si pide bien la orden, pero falla las horas, ¿estaba bien pedida?

**En llano:** en la petición 12 hay que pedir la orden por 67 horas. Si la pide por 72, `accuracy` dice «mal»: eso ya está decidido (A9). Falta saber qué dice `precision`, la nota que más importa, que pregunta: «de las órdenes que pide, ¿cuántas estaban bien?».

```
La detective pide 5 órdenes, las 5 que tocaban, y en una falla las horas:

                 A. Solo la decisión    B. También las horas
precision        5 de 5                 4 de 5
accuracy         11 de 12               11 de 12
```

- **A. `precision` mira solo la decisión.** ✅ Mide una sola cosa: si se pasa, por ejemplo deteniendo a una inocente · ⚠️ No avisa de que pidió horas de más
- **B. Mira también las horas.** ✅ Más exigente · ⚠️ Mezcla dos fallos: una nota baja no dice si detuvo a quien no debía o si sumó mal

👉 **Recomiendo A:** las horas ya se ven comparando `accuracy` con `decision_accuracy`. Vale igual para `recall`, `overreach` y `shortfall`.

**Elegido:** A (la usuaria, 2026-12-29)

### Decisión 2: ¿con qué búsquedas se compara el buscador?

**En llano:** se había decidido usar las búsquedas de 5 peticiones. Al preparar el plan he visto un problema: la detective hace ahora varias búsquedas cortas por petición, y solo una busca el dato que decide. Por eso cada petición da un solo resultado: lo encuentra o no. Además, «Sal de Orín», el dato que no salió al buscar «velarina», es de la petición 5, que no está entre esas 5.

- **A. Las 5 peticiones, como estaba decidido.** ✅ No gasta nada más · ⚠️ Solo 5 resultados, y sin el caso que ya sabemos que falla
- **B. Las 12, directamente.** ✅ 10 resultados, porque 10 peticiones necesitan un dato del archivo; entra «Sal de Orín», y no hace falta una prueba corta aparte · ⚠️ Unos 0,01 dólares más

👉 **Recomiendo B.** La propuso la usuaria: el ensayo de 5 casi no ahorraba nada. Esa vuelta no cuenta para comparar los modelos de la detective.

**Elegido:** B (la usuaria, 2026-12-29)

**Instalaciones que necesitaré** (gratis):

- **`langsmith` 0.18.4:** manda las peticiones y las notas a LangSmith. Ya estaba dentro de LangChain, en la 0.18.3; ahora la usamos directamente.
- **Dos modelos de búsqueda más:** unos 0,9 GB de descarga en tu ordenador. Se pueden borrar después los que no se queden.

## 2️⃣ Pasos

Tres tramos. Tras cada uno paro, te lo explico, te hago una pregunta y espero.

- **Tramo 1, las notas y la evaluación:** pasos 1 a 3.
- **Tramo 2, elegir el buscador:** paso 4.
- **Tramo 3, elegir la detective y cerrar:** pasos 5 y 6.

### Paso 1: las notas

**Qué pasa:** el código compara cada respuesta con la solución, sin IA.

- **Reglas:** 72 horas en la petición 12 es «mal», y dice que falló en las horas. Si faltan artículos de la solución, falla `cited_articles`, pero no el acierto. Si la detective no pide ninguna orden, `precision` queda vacía: no es un 0.
- 🧪 **Lo pruebas tú:** no; se prueba con respuestas inventadas
- 📁 **Archivos:** `case/scoring.py` y `case/solutions.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 2: las peticiones en LangSmith

**Qué pasa:** se suben las 12 peticiones con sus soluciones (el *dataset*), una sola vez. Cada petición con su solución es un *example*. LangSmith lanza a la detective (el *target*) con cada una y guarda sus pasos (la *trace*), su respuesta y sus notas. Una vuelta entera con un modelo es un *experiment*.

Las notas las ponen las dos funciones del paso 1: `score_answer` corrige una petición (el *evaluator*) y `score_run`, la vuelta entera (el *summary evaluator*).

```
petición ──► detective ──► respuesta ──► notas ──────► LangSmith
(inputs)     (target)      (outputs)     (evaluator)   (experiment)
                                           ▲
                         solución ─────────┘   la detective no la recibe nunca (P1)
                         (reference outputs)
```

- **Reglas:** si una petición falla o pasa de 60 segundos, sale como «sin respuesta», no como fallo, y la tabla dice cuántas son. Van de una en una, para medir bien el tiempo.
- 🧪 **Lo pruebas tú:** no; se prueba con un LangSmith y un modelo inventados
- 📁 **Archivos:** `server/src/detective_on_trial/evaluation/experiment.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 3: el comando, con el coste y la confirmación 🧪

**Qué pasa:** antes de gastar dice qué va a lanzar, cuánto puede costar y cuánto queda este mes. Este dibujo es inventado:

```
> uv run evaluate-model openai/gpt-6-luna low

12 peticiones, 1 vuelta, con openai/gpt-6-luna.
Puede costar hasta 0,1200 $. Este mes quedan 9,9800 $.
¿Lo lanzo? (s/n)
```

Al terminar enseña un informe corto con colores, pedido por la usuaria el 2026-12-30. Los datos de este dibujo son inventados:

```
Petición por petición

            La detective                La solución                 Dato del archivo
  REQ-02 ✅ Pedir la orden, 48 horas    Pedir la orden, 48 horas    lo encontró (hacía falta)
  REQ-11 ❌ Todavía no                  Pedir la orden, 24 horas    no hacía falta

Notas (lo mejor es 1,00)

  accuracy          0,50  1 de 2    acierta la decisión y también las horas
  recall            0,50  1 de 2    de las órdenes que había que pedir, cuántas pidió
```

- **Informe:** dice si encontró el dato del archivo (`found_fact`), avisa si no citó un artículo, aunque acierte, y termina con una guía para leer las notas. Son las mismas notas que van a LangSmith, y una petición sin respuesta no cuenta en ellas. Los colores solo salen en la terminal, no si la salida va a un fichero.
- **Reglas:** sin un «s» no hace nada. Si no cabe en lo que queda del mes, no empieza (A13). El límite de 10 dólares se vuelve a mirar antes de cada petición (A12).
- 🧪 **Lo pruebas tú**, y **aquí se gasta:** unos 0,02 dólares.
    1. En una terminal, `cd server` y `uv run evaluate-model openai/gpt-6-luna low`. Contesta `n`.
    2. Lánzalo otra vez y contesta `s`.
    3. Abre en LangSmith el enlace que sale al final.

    ➜ Con `n` solo se gasta la llamada de prueba, menos de una décima de céntimo. Con `s` sale el informe en la terminal, y se ven 12 filas en LangSmith, cada una con sus notas, y dentro, los pasos de la detective.
- 📁 **Archivos:** `terminal.py`, `evaluation/experiment.py`, `evaluation/result_tables.py`, `services/spending_tracker.py` y `server/pyproject.toml`, y sus pruebas
- ☑️ **Hecho:** [x], lanzado por la usuaria el 2026-12-30

### Paso 4: elegir el modelo de la búsqueda 🧪

**Qué pasa:** se repiten las búsquedas del paso 3 con los 3 modelos de búsqueda. No llama a la detective, así que es gratis. Los números de este dibujo son inventados:

```
> uv run compare-searches

Modelo                       Encuentra el dato   Puesto medio   Tiempo
all-MiniLM-L6-v2             8 de 10             1,4            0,02 s
paraphrase-multilingual...   9 de 10             1,2            0,02 s
```

- **Reglas:** cuenta que lo encuentra si sale entre los 5 primeros en alguna búsqueda de esa petición. Con 10 resultados, uno de diferencia puede ser suerte: si empatan, se queda el que ya está, que es el más pequeño.
- 🧪 **Lo pruebas tú:**
    1. `uv run compare-searches`. La primera vez tarda, porque descarga los modelos.
    2. Mira la tabla y elige uno.

    ➜ Sale una fila por modelo, y debajo, los datos que no encontró cada uno. Lo que elijas se apunta en el ADR-007.
- 📁 **Archivos:** `evaluation/search_comparison.py`, `services/archive_search.py`, `evaluation/experiment.py`, `evaluation/result_tables.py` y `terminal.py`, y sus pruebas
- ☑️ **Hecho:** [x], elige la usuaria el 2026-12-30: `jina-embeddings-v2-base-es`

### Paso 5: comparar los tres modelos de la detective 🧪

**Qué pasa:** lanzas las 12 peticiones tres veces con cada modelo, y otro comando saca la tabla leyendo LangSmith, sin repetir llamadas. Los números de este dibujo son inventados:

```
> uv run compare-models

                    precision  accuracy  decision  recall  se pasa  ≤ 15 s    coste
gpt-6-luna          0,88       0,78      0,83      0,93    2        35 de 36  0,07 $
muse-ember          ...
claude-haiku-5.5    ...
```

- **Reglas:** la tabla saca todas las notas de `SPEC.md` y las peticiones en las que falló cada modelo. No elige: eliges tú, con la regla de `SPEC.md`, sección 5, «Qué modelo se usa para jugar». «11 de cada 12» en 15 segundos son 33 de 36.
- 🧪 **Lo pruebas tú**, y **aquí se gasta:** unos 0,22 dólares entre los tres. Calculo unos 6 minutos por modelo.
    1. `uv run evaluate-model openai/gpt-6-luna none --times 3`
        y `uv run evaluate-model openai/gpt-6-luna low --times 3`, para ver si razonar le ayuda
    2. `uv run evaluate-model meta/muse-ember minimal --times 3`
    3. `uv run evaluate-model anthropic/claude-haiku-5.5 none --times 3`
    4. `uv run compare-models`

    ➜ Sale una fila por modelo. **Si los tres aciertan siempre,** paramos: es la parada del bloque 1 (`BACKLOG.md`), porque no habría nada que pillar.
- 📁 **Archivos:** `evaluation/experiment.py` y `terminal.py`, y sus pruebas
- ☑️ **Hecho:** [x], lanzadas las cuatro evaluaciones por la usuaria el 2026-12-30

### Paso 6: documentos y cierre

**Qué pasa:** las dos revisiones, el modelo elegido en el ADR-006, los README en los dos idiomas, `ARCHITECTURE.md`, el roadmap, las horas, la revisión del bloque 1 en `BACKLOG.md` y el fichero de aprendizaje `07-`, para que digas si falta algo.

- 🧪 **Lo pruebas tú:** no
- 📁 **Archivos:** `README.md`, `README_EN.md` y `docs/`
- ☑️ **Hecho:** [x], salvo el commit y la PR, que se preguntan aparte

## 3️⃣ Más información y cosas a tener en cuenta

### Suposiciones que quiero que veas antes de aprobar

1. Para el «puede costar hasta» cuento 0,01 dólares por petición, 5 veces lo más caro que hemos visto. Con ese tope, todo H5 serían 1,20 dólares como mucho. Si algún modelo se acerca, lo subo. **Cambiado el 2026-12-30:** ya no hay un tope fijo. El coste sale del precio de cada modelo y de una llamada de prueba.
2. **Desde la primera evaluación, las 12 peticiones y sus soluciones no se tocan** (`PILOT-BRIEF.md`). Si hay que corregir una, se repiten todas las evaluaciones.
3. Las instrucciones de la detective tampoco cambian durante H5. Si falla, ese fallo es justo lo que quien juega tiene que pillar.
4. Las soluciones se suben a LangSmith, a tu cuenta. Todo es inventado, y la detective no lee nada de allí.
5. `found_fact` queda vacía en las peticiones 9 y 11, porque no necesitan ningún dato del archivo.
6. La evaluación usa su propia carpeta para la búsqueda, como dice `ARCHITECTURE.md`, para que no choque con el juego.
7. Tu cuenta de LangSmith es de la región normal, la de Estados Unidos. Si es de la europea, dímelo: habría que añadir `LANGSMITH_ENDPOINT` a `.env.example`, y tú pondrías el valor en tu `.env`.
8. Todo va en una sola PR y un solo commit, como en H4.

### Criterios de aceptación y cómo se comprueba cada uno

| Criterio | Cómo se comprueba | Hecho |
|---|---|---|
| A9, la nota: 72 horas en la petición 12 sale mal, y dice que falló en las horas | Prueba automática | [x] |
| A15: con 12 respuestas perfectas, `accuracy`, `precision` y `recall` valen 1 | Prueba automática | [x] |
| `cited_articles`: sin REG-09 en la petición 12, falla esa nota y no cambia el acierto | Prueba automática | [x] |
| Dice cuánto puede costar y pide confirmación | Prueba automática, y punto de control del paso 3 | [x] |
| A12, en la evaluación: con 10 dólares gastados no llama al modelo, y lo explica | Prueba automática, con un modelo inventado que avisa si alguien lo llama | [x] |
| A13: una evaluación que no cabe en el mes no empieza | Prueba automática | [x] |
| P1: la detective no recibe la solución que hay en LangSmith | Prueba automática: lo que recibe el *target* (los *inputs*) tiene solo la petición, con sus campos | [x] |

### Documentos de revisión de la historia

| Documento | Ruta | Estado |
|---|---|---|
| Revisión crítica | `docs/piloto-1/review/h5-revision-critica.md` | hecha el 2026-12-30: cumple lo pedido, con 5 problemas, ya resueltos |
| Revisión de código | `docs/piloto-1/review/h5-revision-codigo.md` | hecha el 2026-12-30: 7 hallazgos, 6 arreglados y 1 en parte |
| Revisión manual | `docs/piloto-1/review/h5-revision-manual.md` | bien las pruebas 1 a 4 (2026-12-30); la 5 es para el 2026-12-31 |

Propongo revisar el código del tramo 1 antes del paso 5, que es el que más gasta.

### Qué podría hacerlo más grande de lo que parece

- **El tamaño:** calculo entre 600 y 800 líneas con las pruebas, más que el tope de 400. Con las paradas de cada tramo se lee por partes.
- **Los dos modelos sin probar:** puede que `muse-ember` o `claude-haiku-5.5` fallen con las herramientas o con los campos fijos. Se verá en las primeras peticiones: si fallan todas, se corta con `Ctrl+C`.
- **La descarga de 2,2 GB** del modelo de búsqueda más grande puede pasar de los 5 minutos que se le dan ahora.
- **Que tarde más de 15 segundos:** si ninguno llega, primero se quita la llamada de `announce` y se vuelve a medir (`ARCHITECTURE.md`, sección 11). Sería otra vuelta entera.
- **Que un modelo llegue a los 6 usos de herramientas:** se mira en estas notas, como quedó apuntado en `BRAINSTORMING.md`.

**Qué practica del playbook:** `shared/langsmith_run.py`, `shared/scoring.py` y `compare_experiments_from_langsmith.py`. Ayuda con las preguntas 5, 6, 7 y 8 de `DISCOVERY.md`, sección 6: qué pasa si busca mal, cómo funciona una evaluación, qué dice cada nota y cómo se comparan dos modelos de forma justa.

### Registro

- 2026-12-29: la usuaria aprueba el plan. `precision` mira solo la decisión, y el buscador se compara con las 12 peticiones, sin ensayo de 5: se quita la opción `--tiny`. Hecho el paso 1: las notas, con 12 pruebas nuevas y sin gastar.
- 2026-12-29: hecho el paso 2, con 9 pruebas nuevas y sin gastar. Una de ellas usa la librería de verdad contra un LangSmith inventado en el propio ordenador, y destapó un fallo: cuando una petición falla, LangSmith no entrega un resultado vacío, sino `{"output": None}`. Falta verlo con el LangSmith de verdad, en el paso 3.
- 2026-12-29: `evaluation/experiment.py` no pasa tres comprobaciones de tipos de pyright porque LangSmith no declara todos los suyos. Se han apagado solo esas tres y solo en ese fichero, como en `graph.py`. Pendiente de que la usuaria lo dé por bueno.
- 2026-12-30: escrito el paso 3, con 7 pruebas nuevas y sin gastar. La evaluación busca en su propia carpeta, `server/qdrant_data_evaluation`, y al terminar o cortarse dice cuánto se ha gastado. Falta que la usuaria lo lance: es la primera vez que se usa el LangSmith de verdad.
- 2026-12-30: la usuaria pide ver las notas en la terminal, con colores, como en el playbook. Añadido un informe corto en `evaluation/result_tables.py`, sin instalar nada y sin gastar, con pruebas nuevas. Las peticiones salen en el orden del caso, porque LangSmith no lo asegura.
- 2026-12-30: primera evaluación de verdad, lanzada por la usuaria con `gpt-6-luna`: 11 de 12, `precision` 1,00 y `recall` 0,80, por 0,0171 dólares. Falla la petición 11: no pidió la orden. El informe solo decía «acierta», y no se entendía: ahora enseña la respuesta junto a la solución y explica cada nota, como el experimento 7 del playbook.
- 2026-12-30: en la tabla de LangSmith no se veía qué petición era cada fila. Con el sí de la usuaria, cada petición (los *inputs*) se sube dentro de un solo campo, `request`, como `claim` en el playbook. El contenido no cambia. Falta que la usuaria borre el *dataset* antiguo y repita la evaluación, y ver si el código se lee en la tabla. De la evaluación borrada: en la 12 no encontró el dato del Alcotán y acertó igual, en la 8 no citó REG-09, `found_fact` 9 de 10, `cited_articles` 11 de 12 y 6,4 segundos de mediana.
- 2026-12-30: hecho el paso 3. La usuaria ha borrado las peticiones con el formato antiguo y ha repetido la evaluación con `gpt-6-luna`: 11 de 12, `precision` 1,00, `recall` 0,80, `found_fact` 10 de 10, `cited_articles` 10 de 12 y 6,4 segundos de mediana, por 0,0126 dólares. En la tabla de LangSmith ya se distingue mejor cada petición.
- 2026-12-30: la petición 11 ha fallado las dos veces, por motivos distintos. Primero vio que el recibo permitía entrar de noche, pero no la carta de Tarsis (`keep_investigating`); después vio la carta, pero dijo que el recibo no demostraba que las cajas salieran antes de las 8:00 (`drop_order`). El recibo sí lo dice: las recogen a las 23:00. No se tocan ni la petición ni las instrucciones. En el paso 5 se verá si es una debilidad del modelo.
- 2026-12-30: empezado el fichero de aprendizaje `07-comparar-modelos.md`, a petición de la usuaria, con cómo mirar y comparar resultados haciendo tablas. Las reflexiones se escriben al cerrar H5.
- 2026-12-30: escrito el paso 4, `compare-searches`, con 6 pruebas nuevas. Comprobado con las búsquedas reales y el modelo actual, sin descargar nada: 10 de 10, puesto medio 2,0 y 0,01 segundos. En `test_archive_search.py` han cambiado dos pruebas que ya existían: el modelo se pasa ahora como parámetro. Comprueban lo mismo.
- 2026-12-30: la usuaria deja fuera `multilingual-e5-large`: se comparan 3 modelos. Necesita que cada texto empiece por «query: » o «passage: » (lo dice la lista de modelos de `fastembed`), y `mcp-server-qdrant` no lo pone. Compararlo sin eso sería injusto.
- 2026-12-30: los tres ficheros de evaluación pasan a la carpeta `evaluation/`, porque a la usuaria no le quedaba clara la estructura de un vistazo. Solo cambian de sitio y de nombre.
- 2026-12-30: medidos los 3 modelos de búsqueda; los números están en el ADR-007. La primera vez, el servidor del buscador se cerró al empezar a descargar `jina-embeddings-v2-base-es`; a la segunda se descargó bien, y no se sabe la causa. La usuaria elige `jina-embeddings-v2-base-es`. Las dos evaluaciones anteriores se hicieron con el otro buscador, así que no cuentan para el paso 5.
- 2026-12-30: escrito `compare-models`, sin gastar. Compara la última evaluación de cada modelo y esfuerzo de razonar, solo con el buscador actual, y pone una marca por vuelta en cada petición. La lista `MODELS` dice cada modelo con su esfuerzo, como en el playbook, y `evaluate-model` recibe los dos. En las dos evaluaciones hechas, Luna con `low` solo razonó en 15 y 20 de sus 46 llamadas. Falta decidir con qué esfuerzo se evalúa cada modelo.
- 2026-12-30: la usuaria evalúa Luna `low`, Luna `none` y Ember `minimal`; falta Haiku. Ember acierta las 36. En Luna `low`, una llamada se quedó 58 segundos colgada y REQ-04 salió sin respuesta en una vuelta: el límite de 15 segundos por llamada contaba el silencio y no el total. Arreglado en `model_client.py`, con dos pruebas que antes fallaban: a los 15 segundos se corta y el grafo repite el paso, hasta 3 veces. Las tres evaluaciones son de antes del arreglo.
- 2026-12-30: la usuaria pide que el coste previsto salga del precio de cada modelo, y no de un tope fijo. `evaluate-model` lee el precio en OpenRouter (gratis) y enseña lo normal (23.000 fichas leídas y 1.500 escritas por petición) y el peor caso: 8 llamadas, que son el anuncio, 6 usos de herramientas y la decisión, cada una como la mayor vista (10.500 leídas y 1.100 escritas). Sin precio, no empieza. Sustituye al tope de 0,01 dólares por petición.
- 2026-12-30: evaluado Haiku `none`: 28 de 36, precision 1,00, recall 0,60, 9,3 segundos de mediana y 0,1081 dólares. Con los cuatro medidos, ninguno se pasa. Según la regla de `SPEC.md` saldría Luna `low` (34 de 35), porque Ember lo acierta todo. La usuaria elige Luna `none` (ADR-006) y cambia la regla: falla algo, y así hay qué pillar.
- 2026-12-30: la usuaria pide que el margen de coste tenga en cuenta que cada modelo corta el texto en fichas a su manera. `evaluate-model` hace una llamada de prueba antes de pedir confirmación (gasta menos de una décima de céntimo) y ajusta el margen comparando con Haiku.
- 2026-12-30: revisión de código de los pasos 1 a 5, con un agente nuevo: 7 hallazgos (1 grave, 2 medianos, 4 leves). El grave: `compare-models` y `compare-searches` solo habrían visto las evaluaciones de las últimas 24 horas. La usuaria pide arreglar los siete. Queda sin arreglo posible que una llamada cortada por tardar no se apunte en el gasto, porque OpenRouter no dice su precio. Dos pruebas de `test_model_comparison.py` cambian, porque una evaluación a medias ya no cuenta.
- 2026-12-30: revisión crítica, con otro agente nuevo: 5 problemas, y la usuaria pide arreglar los cinco. Las peticiones corregidas se actualizan en LangSmith y se avisa; una evaluación cuenta si se contestó al menos la mitad; el informe dice por qué no hubo respuesta; un fallo de LangSmith ya no culpa a la búsqueda; y los textos ya no dicen que contestar `n` es gratis.
- 2026-12-30: PR #15 abierta. CodeRabbit deja 6 comentarios. Arreglados tres: el tamaño del buscador en la ficha 05, el coste de este plan, y «Gastado», que ya solo suma las llamadas de esa evaluación. En los otros tres el código no cambia: la confirmación después de la llamada de prueba, el límite del mes por petición (`DECISIONES.md`) y las llamadas cortadas en `show-decision`, que no se avisan.
- 2026-12-29: H4 cerrada y publicada en el repositorio público. Plan de H5 escrito, pendiente de aprobación. Los precios de los tres modelos siguen igual que en el ADR-006 (OpenRouter, 2026-12-29).
