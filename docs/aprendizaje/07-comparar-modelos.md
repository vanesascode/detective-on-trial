# Comparar modelos: la detective y su buscador

Fecha: 2026-12-30 · Preguntas de [`DISCOVERY.md`](../piloto-1/DISCOVERY.md) a las que ayuda: 5 (cómo busca el agente), 7 (qué dice cada nota y cuál se mira primero) y 8 (cómo se comparan dos modelos de forma justa)

## Para situarse

En el juego, una detective investiga un crimen y habla con su comisaria, que es quien juega. **La detective es un agente de IA:** un programa que le pregunta a un modelo de lenguaje (*LLM*) qué hacer en cada paso, y que puede buscar en un archivo y calcular horas.

El caso tiene **12 peticiones**. En cada una, la detective decide entre pedir una orden al juez, seguir investigando o descartarlo porque está prohibido. Cada petición tiene su solución escrita, que la detective nunca ve.

El modelo se puede cambiar por otro, de otra empresa, sin tocar el resto del programa. **Este fichero cuenta cómo saber cuál conviene:** se les dan las mismas 12 peticiones a todos y se compara lo que contestan con las soluciones.

| Palabra | Qué quiere decir aquí |
|---|---|
| Evaluación (*experiment*) | Darle las 12 peticiones a un modelo y ponerle notas |
| Vuelta | Una pasada por las 12. Se dan tres, porque el mismo modelo no contesta siempre igual |
| Pasarse (*overreach*) | Pedir una orden que no tocaba. Es el peor error: detiene a un inocente |
| Quedarse corta (*shortfall*) | No pedir una orden que sí tocaba |
| Luna, Ember y Haiku | Los tres modelos comparados: `gpt-6-luna`, de OpenAI; `muse-ember`, de Meta; y `claude-haiku-5.5`, de Anthropic |
| `none`, `minimal`, `low` | Cuánto razona el modelo antes de contestar (*reasoning effort*): nada, lo mínimo o poco |
| OpenRouter | El intermediario por el que se llama a los tres, con una sola clave |
| LangSmith | La web donde se guardan las respuestas y las notas de cada evaluación |

## Hechos

En este proyecto se evalúan dos cosas distintas, y cada una tiene su parte:

| | Parte 1: la detective (el agente) | Parte 2: el buscador (*retrieval*) |
|---|---|---|
| Qué se pregunta | ¿Decide bien? | ¿Encuentra el dato que hace falta? |
| Qué se compara | Modelos que razonan (*LLM*) | Modelos que convierten textos en números (*embedding*) |
| Con qué | Las 12 peticiones y sus soluciones (el *dataset*) | Lo que buscó la detective, y el dato que tenía que salir |
| Comando | `evaluate-model`, y `compare-models` para verlos juntos | `compare-searches` |
| Cuánto cuesta | Dinero: llama al modelo | Nada: repite búsquedas ya guardadas |

**Por qué por separado:** si la detective falla, hay que saber si no tenía el dato o si razonó mal. Se arreglan en sitios distintos.

---

## Parte 1: evaluar a la detective (el agente)

### Cómo mirar los resultados de una evaluación

Las notas dicen **cuánto** falla. Para saber **qué** ha pasado hay que mirar las peticiones, y lo más claro es hacer tablas y apuntar lo que se ve. El ejemplo son dos vueltas (dos *experiments*) del mismo modelo, `openai/gpt-6-luna`, con las mismas 12 peticiones (el *dataset*), el 2026-12-30.

#### Tabla 1: las notas, una vuelta al lado de la otra

| Nota | Primera | Segunda | ¿Cambia? |
|---|---|---|---|
| `accuracy` | 11 de 12 | 11 de 12 | No |
| `precision` | 4 de 4 | 4 de 4 | No |
| `recall` | 4 de 5 | 4 de 5 | No |
| `found_fact` | 9 de 10 | 10 de 10 | Sube |
| `cited_articles` | 11 de 12 | 10 de 12 | Baja |
| Tiempo (mediana) | 6,4 s | 6,4 s | No |

**Qué se ve:** con las tres primeras parece que no ha cambiado nada. Las otras dos avisan de que sí.

Se apunta «4 de 5» y no solo 0,80: con tan pocas peticiones, una sola mueve mucho la nota.

#### Tabla 2: solo las peticiones que cambian

| Petición | Primera | Segunda | Solución |
|---|---|---|---|
| 11, la decisión | ❌ Todavía no | ❌ Está prohibido | Pedir la orden, 24 horas |
| 11, los artículos | Los cita todos | No cita REG-01 ni REG-05 | REG-01, REG-05 y REG-06 |
| 12, el dato del archivo | Acierta sin encontrarlo | Acierta y lo encuentra | Que el Alcotán no salió esa noche |

**Qué se ve:**

- **La 11 falla las dos veces, pero no igual.** Por eso `accuracy` no se mueve.
- **La 12 acierta las dos veces,** pero en la primera la búsqueda no trajo el dato. Un ✅ también puede esconder algo.
- **El buscador era el mismo.** En la 12 cambia lo que la detective decide buscar.

#### Tabla 3: el fallo, requisito por requisito

Para saber por qué falla la 11 se lee su explicación (`reasoning`, en el *output*). Para acertar tenía que ver dos cosas, y cada una es una fila:

| | Primera vez | Segunda vez |
|---|---|---|
| ¿Vio la carta de Tarsis (EV-21), que relaciona a Marta con el crimen? | ❌ No la nombra | ✅ Sí |
| ¿Aceptó el recibo (EV-22), que permite entrar de noche? | ✅ Sí | ❌ No |
| Decisión | Todavía no | Está prohibido |

**Qué se ve:** cada vez acierta la mitad que falló la otra. En la segunda leyó mal el recibo: dijo que no demostraba que las cajas salieran antes de las 8:00, y pone que las recogen a las 23:00.

**Qué se puede concluir:** es un fallo de razonamiento, no de búsqueda, porque la 11 no necesita ningún dato del archivo y las dos pruebas estaban en el expediente. **Qué no:** que sea una debilidad del modelo. Dos veces son pocas para asegurarlo.

### Los pasos, para repetirlo con otra evaluación

1. **Poner las notas en una tabla, una evaluación al lado de la otra,** y escribir de dónde sale cada una: «4 de 5», no solo 0,80. El 0,80 no dice cuántas peticiones hay detrás: puede ser 4 de 5 u 80 de 100. Con 4 de 5, una sola petición más ya da 1,00.

   Si es **el mismo modelo varias veces**, cada columna es una vuelta. Sirve para ver si contesta siempre igual:

   | Nota | Primera vuelta | Segunda vuelta |
   |---|---|---|
   | `recall` | 4 de 5 | 4 de 5 |
   | `found_fact` | 9 de 10 | 10 de 10 |

   Si son **modelos distintos**, cada columna es un modelo. Sirve para elegir uno. Con tres vueltas de cada modelo (5 órdenes que pedir × 3 = 15):

   | Nota | Luna `none` | Ember `minimal` | Haiku `none` |
   |---|---|---|---|
   | `recall` | 13 de 15 | 15 de 15 | 9 de 15 |

2. **Buscar las peticiones que cambian** y las que fallan siempre. Las notas iguales no quieren decir respuestas iguales.
3. **Saber dónde está cada fallo,** con tres miradas:

   | Pregunta | Dónde se mira | En la 11 |
   |---|---|---|
   | ¿Falló? | `right_answer`, el ✅ o ❌ | Sí |
   | ¿Fue por la búsqueda? | `found_fact` | No: no hacía falta ningún dato |
   | ¿Qué pensó mal? | `reasoning` | La primera vez no nombra la carta; la segunda lee mal el recibo |

4. **Abrir el fallo en una tabla:** una fila por cada cosa que tenía que ver, y una columna por vuelta.
5. **Apuntar aparte lo que se ve y lo que se supone.** «No nombra la carta» se ve. «Se le escapó porque contesta sin pararse a pensar» se supone.
6. **No arreglar nada por una sola vuelta.** Primero se repite, para saber si es casualidad.

### Una nota perfecta no quiere decir que esté bien

`precision` y `recall` tienen arriba lo mismo, las órdenes bien pedidas. Cambia lo de abajo: las que **pidió** o las que **había que pedir**. Nunca pasan de 1. Con 12 peticiones, y 5 en las que había que pedir la orden:

| Detective inventada | `precision` | `recall` | Cuál engaña |
|---|---|---|---|
| Pide la orden siempre, en las 12 | 5 de 12 = 0,42 | 5 de 5 = **1,00** | `recall`: no se le escapa nadie, pero detiene a inocentes |
| Miedosa: pide una sola, y tocaba | 1 de 1 = **1,00** | 1 de 5 = 0,20 | `precision`: no se equivoca, pero se deja 4 |
| Pide 3, y las 3 tocaban | 3 de 3 = **1,00** | 3 de 5 = 0,60 | `precision`: se queda corta en 2 |

Por eso se miran siempre las dos juntas.

**Para acordarse, la primera letra dice qué va abajo en la división:**

- **P**recision → las que **P**idió. ¿Cuántas estaban bien? Si es baja, se pasa.
- **R**ecall → las **R**eales, las que de verdad había que pedir. ¿Cuántas pidió? Si es baja, se queda corta.

**Si acierta la decisión y falla las horas** (72 en vez de 67): `accuracy` sale mal, y `decision_accuracy` y `precision`, bien. La orden había que pedirla, y eso es lo único que mira `precision`.

### Qué quiere decir cada valor de `found_fact`

| En la terminal | En LangSmith | Qué significa |
|---|---|---|
| lo encontró (hacía falta) | `1` | Alguna búsqueda trajo el dato |
| no lo encontró (hacía falta) | `0` | Ninguna lo trajo |
| no hacía falta | «no feedback» | La petición se resuelve sin el archivo, así que no hay nota |

Por eso se cuenta sobre 10 y no sobre 12: la 9 y la 11 no necesitan ningún dato.

### Comparar varios modelos

Hasta aquí, cómo mirar la evaluación de **un** modelo. Para elegir entre varios, se evalúa cada uno por separado con las mismas 12 peticiones, tres veces, y después se ponen juntos en una tabla. Son dos comandos:

| Paso | Comando | Qué hace |
|---|---|---|
| 1 | `uv run evaluate-model openai/gpt-6-luna none --times 3` | Evalúa un modelo y guarda sus respuestas en LangSmith. Se lanza una vez por cada modelo, y cuesta dinero |
| 2 | `uv run compare-models` | Lee de LangSmith la última evaluación de cada modelo y saca la tabla. Es gratis, porque no llama a ningún modelo |

Esta es la tabla del 2026-12-30. Cada columna es un modelo, con 36 respuestas (12 peticiones × 3 vueltas). Luna sale dos veces, razonando un poco (`low`) y sin razonar (`none`), para ver si razonar le ayuda:

![La tabla de compare-models en la terminal, con cuatro columnas: Luna low, Luna none, Ember minimal y Haiku none](models-comparison-30-12-2026.png)

#### Cómo se lee la tabla, en orden

1. **¿Se pueden comparar?** Se mira la fila «Peticiones»: tiene que ser igual en todas las columnas. Un modelo con 12 respuestas y otro con 36 no han hecho el mismo examen.
2. **¿Contestan a tiempo?** Se mira «En 15 s o menos». En el juego, la comisaria espera la respuesta: un modelo que acierta pero tarda un minuto no sirve.
3. **¿Qué clase de error cometen?** Se miran `precision` (de las órdenes que pidió, cuántas tocaban) y `recall` (de las que tocaban, cuántas pidió). Se explican en [este apartado](#una-nota-perfecta-no-quiere-decir-que-esté-bien).
   - Los cuatro tienen `precision` 1,00: ninguno pidió una orden que no tocaba. Nadie se pasa.
   - Haiku tiene `recall` 0,60: había que pedir 15 órdenes y solo pidió 9. Se queda corta. Es una detective demasiado prudente.
4. **¿Fallan siempre en lo mismo?** Se miran las marcas de cada petición, una por vuelta. Haiku tiene ❌❌❌ en la 11: falló las tres veces, así que esa petición se le resiste. En la 4 tiene ✅❌✅: falló una de tres, y puede ser casualidad.
5. **¿Cuánto cuestan y cuánto tardan?** Entre dos modelos con notas parecidas, gana el más barato o el más rápido.

**Cuidado con las diferencias pequeñas.** Luna razonando falló 1 de 35, y sin razonar, 3 de 36. Parece que razonar le ayuda, pero son dos fallos de diferencia: si se repitiera, podría salir al revés.

#### Qué modelo se elige: depende de para qué

Lo primero es descartar los modelos que no compensan nunca: los que aciertan menos que otro **y además** cuestan más. Los que quedan forman la frontera de Pareto (*Pareto frontier*): para acertar más que uno de ellos hay que pagar más, y para pagar menos hay que acertar menos.

En esta comparación queda uno solo, **Ember**, porque es a la vez el que más acierta y el más barato. Pero eso no quiere decir que sea el elegido:

| Para qué | Modelo | Por qué |
|---|---|---|
| Una aplicación de empresa | Ember | Acertó las 36. En una empresa se buscan los menos fallos posibles |
| Este juego | Luna, sin razonar | La gracia es que la comisaria pille a la detective cuando se equivoca. Ember no falla nunca, y no habría nada que pillar. Luna falla más o menos una de cada 12, que es una vez por partida |

**La lección:** las notas dicen cómo es cada modelo, pero qué nota interesa lo decide el uso.

#### La elección caduca

El modelo elegido hoy puede no ser el mejor dentro de tres meses: salen modelos nuevos y cambian los precios. Por eso, **cada pocos meses hay que volver a hacer esta comparación entera**, añadiendo los modelos nuevos:

1. Añadir una línea por cada modelo nuevo a la lista `MODELS`, en `server/src/detective_on_trial/services/model_client.py`.
2. Evaluarlo con `evaluate-model`, con las mismas 12 peticiones y tres vueltas.
3. Sacar la tabla con `compare-models` y leerla en el orden de arriba.
4. Si se cambia de modelo, apuntar por qué.

Los modelos que ya se evaluaron salen en la tabla sin volver a pagar, mientras no cambien las peticiones, las instrucciones de la detective ni el buscador. Si cambia algo de eso, hay que evaluarlos otra vez a todos: si no, no harían el mismo examen.

Mantener esto al día es parte del trabajo de quien construye aplicaciones con IA (*AI engineer*). Tener las peticiones, las soluciones y los comandos ya hechos es lo que permite hacerlo en una tarde.

#### Si cortas una evaluación a medias

Lanzas `gpt-6-luna` con tres vueltas y la cortas con Ctrl+C cuando lleva 20 respuestas. **`compare-models` no enseña esas 20: enseña la evaluación completa anterior de ese modelo.**

```text
La anterior:       36 de 36 respuestas  → completa
La que cortas:     20 de 36 respuestas  → incompleta, no cuenta
                                          ↓
compare-models enseña la de 36
```

**Cómo sabe que está incompleta:** LangSmith guarda cuántas vueltas se pidieron (`num_repetitions`). Son 12 peticiones × 3 vueltas = 36 respuestas. Si hay 20, faltan 16.

**Por qué no enseña las 20:** no sería justo. Primero se hacen las 12 peticiones, luego las 12 otra vez, y así. En 20 respuestas, las 8 primeras peticiones salen dos veces y las otras 4, solo una. Si las difíciles están entre esas 4, el modelo parecería mejor solo por haberlo cortado a tiempo.

Conviene saber además que:

- **Las 20 se han pagado,** y siguen guardadas en LangSmith. Solo se dejan fuera de la tabla.
- **Si no hay otra evaluación completa,** ese modelo no sale en la tabla.
- **Si llega al final pero contesta menos de la mitad,** tampoco cuenta. Pasa si se cae internet o se llega al límite de 10 dólares a medio camino.
- **Una vuelta sí sustituye a tres.** Si lanzas el mismo modelo sin `--times 3`, esa evaluación está completa (12 de 12), así que la tabla enseña esa y deja de enseñar la de 36. Para comparar, usa siempre las mismas vueltas.
- **No es lo mismo que una petición sin respuesta.** Si la evaluación llega al final y una de las 36 falla, sí cuenta, y la tabla lo dice en «Sin respuesta». El motivo solo se ve al terminar `evaluate-model`; en `compare-models` ya no sale.

Está en `_is_valid`, en [`experiment.py`](../../server/src/detective_on_trial/evaluation/experiment.py).

#### Cuánto razona el modelo también se elige

Algunos modelos pueden pensar antes de contestar (*reasoning*). Pensar más suele costar más y tardar más. Cada modelo admite unos niveles distintos: a Luna y a Haiku se les puede pedir que no razonen nada (`none`), pero Ember siempre razona algo, y su nivel más bajo es `minimal`.

Por eso no se puede poner el mismo nivel a todos, y en la lista cada modelo va con el suyo:

```python
{"model": "openai/gpt-6-luna", "effort": "none"},
{"model": "meta/muse-ember", "effort": "minimal"},
```

### Dos modelos con el mismo precio pueden costar muy distinto

Los modelos cobran por ficha (*token*), que es un trozo de texto. Se paga lo que leen y lo que escriben. Los tres modelos de la comparación tienen **el mismo precio**: 0,10 dólares por cada millón de fichas leídas y 0,50 por cada millón escritas.

Sin embargo, la misma evaluación costó **0,040 dólares con Luna y 0,108 con Haiku** (los dos sin razonar). Los 0,068 dólares de diferencia salen de tres sitios:

| Motivo | Luna | Haiku | Cuánto encarece a Haiku |
|---|---|---|---|
| Haiku lee más fichas | 506.000 | 817.000 | 0,031 dólares |
| A Haiku no le rebajan lo repetido (la caché) | 271.000 fichas rebajadas | Ninguna | 0,019 dólares |
| Haiku escribe más | 16.000 | 53.000 | 0,018 dólares |

**La lección:** mirar solo la tabla de precios engaña. Lo que se compara es cuánto cuesta **hacer la misma tarea**. Los dos primeros motivos se explican a continuación.

#### Por qué un modelo lee más fichas si el texto es el mismo

Un modelo no lee palabras enteras: antes parte el texto en trozos, las fichas. El programa que lo parte se llama *tokenizer*, y cada empresa tiene el suyo.

Un ejemplo real: la detective empieza cada petición con un mensaje corto para anunciar lo que quiere hacer. Las mismas palabras son **194 fichas para Luna y 307 para Haiku**. Es como cobrar una tarta por trozos: el trozo cuesta igual, pero una pastelería la corta en más trozos.

**Cómo saberlo antes de usar un modelo:**

| Cómo | Con qué modelos |
|---|---|
| Mandarle un texto propio y mirar en la respuesta cuántas fichas ha leído (`prompt_tokens`) | Con cualquiera. Cuesta menos de una décima de céntimo |
| Usar el contador de Anthropic (*token counting*) | Con los de Anthropic. Es gratis, pero hace falta una clave suya |
| Usar `tiktoken`, una librería de OpenAI | Con los de OpenAI. Cuenta en el propio ordenador, sin llamar a nadie |

**En este repositorio la primera forma ya está hecha.** `evaluate-model` la usa antes de cada evaluación: le manda al modelo lo que lee la detective al empezar la petición 1, mira cuántas fichas ha contado y lo compara con Haiku. No hay que hacer nada a mano:

- **Para verlo:** `uv run evaluate-model openai/gpt-6-luna none`, y contestar `n`. Solo se paga la prueba, menos de una décima de céntimo.
- **En el código:** la función `count_tokens`, en `evaluation/experiment.py`. LangChain llama `input_tokens` a lo que OpenRouter llama `prompt_tokens`.
- **Qué se hace con ese número:** está en [Saber cuánto puede costar](#saber-cuánto-puede-costar-antes-de-lanzar-una-evaluación).

Al hacer la prueba hay que tener en cuenta:

- **Hay que probar con un texto propio y en el idioma que se va a usar,** porque la diferencia cambia de un texto a otro.
- **También cambia entre modelos de la misma empresa.** Anthropic avisa de que, desde Claude 4.7, el mismo texto ocupa cerca de un 30 % más de fichas que en sus modelos anteriores.
- **Esto solo dice cuánto lee.** Cuánto escribe y cuántas llamadas necesita solo se sabe evaluándolo. Con una vuelta de las 12 peticiones basta para hacerse una idea.

#### Qué es la caché, y por qué Haiku no la usó

El modelo no recuerda nada entre una llamada y la siguiente. Por eso, en cada paso, la detective le vuelve a mandar todo: las instrucciones, el expediente y lo hablado hasta ahora. En una petición son unas 4 llamadas, y casi todo el texto se repite.

Con la caché (*prompt caching*), el proveedor guarda durante un rato el principio del texto. Si la llamada siguiente empieza **exactamente igual**, esa parte se cobra mucho más barata: en Luna y en Haiku, a la décima parte.

| Empresa | ¿Hay que activarla? |
|---|---|
| OpenAI (Luna) | No, funciona sola a partir de 1.024 fichas. Rebajó más de la mitad de lo leído |
| Meta (Ember) | No hicimos nada, y rebajó tres de cada cuatro fichas leídas |
| Anthropic (Haiku) | **Sí.** Hay que añadir un campo, `cache_control`, a cada llamada. Nuestro programa no lo hace, y por eso no rebajó nada |

**¿Hace falta la librería de Anthropic (su SDK) para activarla?** No. También se puede desde OpenRouter, añadiendo ese mismo campo. La librería propia da acceso directo a todo lo que ofrece Claude, pero solo sirve para Claude. Con OpenRouter se cambia de empresa cambiando una línea, que es lo que hace falta para comparar.

**Activarla no siempre ahorra.** En Haiku, guardar el texto cuesta un 25 % más que leerlo normal, y se borra a los 5 minutos. Compensa si se vuelve a usar enseguida, como en este caso.

**¿Fue justa la comparación?** No del todo: con la caché, Haiku habría costado menos. Pero aun descontando los 0,019 dólares de la caché, costaría más del doble que Luna, así que la elección no cambia.

### Saber cuánto puede costar antes de lanzar una evaluación

Una evaluación son unas 150 llamadas al modelo, y no se sabe lo que cuesta hasta que termina. Para no llevarse un susto con un modelo nuevo, `evaluate-model` calcula antes un margen y pide confirmación. Le hacen falta dos datos:

| Dato | De dónde sale |
|---|---|
| Cuánto cobra por ficha | De la lista de precios de OpenRouter, que es gratis |
| En cuántas fichas corta nuestro texto | De una prueba: se le manda un texto **una sola vez** y se mira cuántas dice que ha leído |

**La prueba es como un trayecto corto en un taxi de otra ciudad.** No lleva al aeropuerto, pero enseña cómo cuenta ese taxímetro. El texto es el que lee la detective al empezar la petición 1, y siempre es el mismo:

| Modelo | Fichas que cuenta | Comparado con Haiku | Margen calculado, en dólares | Costó de verdad |
|---|---|---|---|---|
| Haiku | 5.293 | 100 % | 0,11 a 0,46 | 0,108 |
| Ember | 3.469 | 66 % | 0,07 a 0,30 | 0,039 |
| Luna | 2.969 | 56 % | 0,06 a 0,26 | 0,040 |

Sin la prueba, a los tres se les calcularía lo mismo que a Haiku, porque cobran igual por ficha.

Haiku sirve de referencia porque es el que más fichas ha gastado, y de él ya se sabe cuánto gasta en una petición entera. **Si un modelo nuevo contara el doble que Haiku, se calcula el doble.** Con eso y el precio sale el margen:

- **El primer número, lo normal:** lo que gasta Haiku de media en cada petición, ajustado con la prueba.
- **El segundo, el peor caso:** que la detective dé todas las vueltas posibles en todas las peticiones. Son 8 llamadas en cada una (anunciar, usar 6 veces las herramientas y decidir), y cada llamada tan grande como la mayor que se ha visto. También se ajusta con la prueba.

La cuenta, paso a paso y con números, está en el [README](../../README.md#cómo-funciona-evaluate-model).

**¿Acierta?** Con Luna, para tres vueltas, el primer número da 0,062 dólares. Costó 0,040, y sin la rebaja de la caché habrían sido 0,059.

**Qué no puede saber la prueba:** si el modelo va a escribir mucho, razonar mucho o dar más vueltas. Por eso, con un modelo nuevo conviene lanzar primero una sola vuelta, y las tres después, si el gasto cuadra.

**La prueba también gasta,** y lo hace antes de pedir confirmación: menos de una décima de céntimo con estos modelos.

### Una evaluación también destapa fallos del programa

En la evaluación de Luna razonando un poco, una de las 36 respuestas no llegó: en la tabla es la marca ➖ de la petición 4. **No fue un error de la detective:** una llamada al modelo se quedó 58 segundos colgada.

El programa tenía un límite de 15 segundos por llamada (*timeout*), así que tendría que haberla cortado antes. No lo hizo porque ese límite contaba **el silencio**, no el tiempo total: cada vez que llegaba algo, aunque no fuera la respuesta, volvía a empezar. Es como colgar el teléfono «si pasan 15 segundos sin oír nada», cuando al otro lado repiten «un momento, por favor».

Se cambió para que cuente desde que se hace la llamada. Ahora hay dos límites, y cada uno sirve para algo:

| Límite | Qué vigila | Qué pasa al llegar |
|---|---|---|
| 15 segundos (`model_client.py`) | Una sola llamada al modelo | Se corta y se repite, hasta 3 veces |
| 60 segundos (`graph.py`) | Todo el trabajo de la detective en una petición | Se acaba, y la petición queda «sin respuesta» |

### Seguir una llamada de punta a punta (trazabilidad, *tracing*)

Para averiguar qué pasó con esa llamada colgada hubo que seguirla de un sitio a otro. Una llamada al modelo pasa por varias manos, y cada herramienta ve solo un tramo:

```text
La detective  →  LangChain  →  OpenRouter  →  OpenAI
└───── lo ve LangSmith ─────┘  └── lo ve OpenRouter ──┘
```

LangChain es la librería con la que nuestro programa llama a los modelos. OpenRouter es el intermediario (*gateway*) que reparte las llamadas entre proveedores. OpenAI ejecuta el modelo: es el proveedor de inferencia (*inference provider*).

| | LangSmith | OpenRouter (página Logs) |
|---|---|---|
| Qué ve | Lo que hace nuestro programa | Lo que pasa cuando la llamada sale de él |
| Sirve para saber | Qué paso era, qué se preguntó y qué contestó | Qué empresa la sirvió, cuánto tardó, cuánto costó y cuántas fichas (*tokens*) salieron de la caché |
| No sabe | Qué empresa sirvió la llamada | Que era la detective trabajando en la petición 4 |

**Los une el identificador de la llamada** (*generation ID*), como `gen-1798641032-…`. Lo crea OpenRouter, viaja dentro de la respuesta y LangSmith lo guarda en el *output*, en `response_metadata.id`. El número es la hora de la llamada, escrita en segundos. Con él se busca la misma llamada en los dos sitios.

**Para buscar en OpenRouter, mejor descargar el CSV.** La tabla de Logs en la web no enseña los segundos, y buscar una llamada entre decenas del mismo minuto es muy difícil. Con **More actions → Export** salen todas, con el identificador, la hora con segundos, el proveedor (`provider_name`), las fichas de la caché (`tokens_cached`) y si se canceló (`cancelled`). Ojo: también lleva la ciudad y la compañía de internet, así que no se sube al repositorio.

**La llamada colgada solo se encontró en LangSmith.** Como no llegó respuesta, no había identificador, y buscándola por la hora no apareció en OpenRouter. LangSmith sí apunta cuándo empieza cada llamada, aunque no termine. Por eso hacen falta los dos.

---

## Parte 2: evaluar el buscador (*retrieval*)

### Qué se mide

El buscador devuelve los 5 datos más parecidos a lo que se busca (*top-k*, con k = 5). La detective no ve nada más: si el dato sale el 6.º, para ella no existe.

| En nuestra tabla | Término internacional | Qué dice |
|---|---|---|
| Lo encuentra | *hit rate@5* | En cuántas peticiones sale el dato entre los 5 primeros |
| Puesto medio | *average rank* | En qué puesto sale cuando lo encuentra. 1,0 es lo mejor |
| Tiempo | *latency* | Lo que tarda una búsqueda |

### Elegir la k es un equilibrio

El *top-k* son los k primeros resultados de una búsqueda. La k la elegimos nosotras: es `RESULTS = 5`, en `services/archive_search.py`.

```
1.º  El Alcotán: sale cada noche     ┐
2.º  El Alcotán, domingo 1           │
3.º  El Alcotán, lunes 2: no salió   │  top-5: esto lo lee la detective
4.º  El Martinete                    │
5.º  La Golondrina                   ┘
6.º a 30.º                              esto no lo ve nunca
```

| k | A favor | En contra |
|---|---|---|
| Pequeña (2 o 3) | Lee poco y cuesta menos | Es fácil que el dato se quede fuera |
| Grande (15 o 20) | Casi seguro que el dato entra | Lee más texto que no sirve, cuesta más y se puede despistar |

Si el dato se queda fuera, subir la k no es el único arreglo. También se puede cambiar el modelo que busca, para que lo ponga más arriba, o la forma de preguntar.

### Los resultados

Con lo que buscó la detective en dos evaluaciones, el 2026-12-30. En cada una, 10 peticiones necesitan un dato:

| Modelo | Primera | Segunda | Juntas | Peor puesto |
|---|---|---|---|---|
| `all-MiniLM-L6-v2`, el que había | 9 de 10 | 10 de 10 | 19 de 20 | 5 |
| `paraphrase-multilingual-MiniLM-L12-v2` | 10 de 10 | 9 de 10 | 19 de 20 | 5 |
| **`jina-embeddings-v2-base-es`, el elegido** | 10 de 10 | 10 de 10 | **20 de 20** | **3** |

### Los textos, que es donde se ve

Marta dice que la noche del crimen viajó en el Alcotán. Lo que la desmiente es un dato del archivo: **«El Alcotán, lunes 2 de noviembre de 2026: no salió, por una avería del motor»**. Las búsquedas las escribió la detective. Los textos van recortados.

**Petición 12, primera evaluación: «Alcotán horarios y ruta»**

| | El que había | Jina |
|---|---|---|
| 1 | El Alcotán: sale cada noche a las 21:30 | El Alcotán: sale cada noche a las 21:30 |
| 2 | La Garza: barco donde vive una familia de músicos | El Alcotán, domingo 1: salió a las 21:30 |
| 3 | Nébel: despacho de abogados | ⭐ **El Alcotán, lunes 2: no salió** |
| 4 | Comisaría: su gato se llama Sargento | El Martinete: barco de pesca |
| 5 | La Golondrina, lunes 2: llegó a las 00:20 | La Golondrina: viaja a Isla Mora |

Con el que había, la detective lee que el Alcotán **sale cada noche** y no se entera de que esa noche no salió.

**Petición 12, segunda evaluación: «Alcotán horario y trayecto lunes 2 noviembre»**

| | El que había | Jina |
|---|---|---|
| 1 | El Alcotán: sale cada noche a las 21:30 | ⭐ **El Alcotán, lunes 2: no salió** |
| 2 | Agua de Plata: líquido para limpiar cubiertos | El Alcotán, domingo 1: salió a las 21:30 |
| 3 | El Martinete: barco de pesca | El Alcotán: sale cada noche a las 21:30 |
| 4 | ⭐ **El Alcotán, lunes 2: no salió** | El Martinete: barco de pesca |
| 5 | La Garza: barco donde vive una familia de músicos | Laboratorio Cardenal: permiso suspendido |

Ni con la fecha sale el primero: antes pone un limpiador de cubiertos.

### El margen: lo lejos que está de fallar

Los puestos en los que sale el dato del Alcotán, en las 4 veces que hacía falta (peticiones 10 y 12, dos evaluaciones):

```
                1.º   2.º   3.º   4.º   5.º  │ fuera: la detective no lo ve
El que había                       ●     ●●  │  ●
Jina             ●     ●●    ●               │
```

Es como aprobar con un 5 raspado o con un 8: los dos aprueban, pero uno suspende al primer despiste. Con el que había, ver el dato dependía de cómo escribiera la búsqueda la detective.

**Qué se puede concluir:** jina encuentra con más margen el dato que desmonta la coartada. **Qué no:** que sea mejor en todo. En los demás datos quedan casi iguales, y 19 contra 20 puede ser casualidad.

### Comparar de forma justa

- **Las mismas búsquedas para todos.** Solo cambia una cosa, el modelo.
- **Mirar a quién favorece la prueba.** La detective escribió las búsquedas con el modelo que había, viendo lo que le salía. En todo caso le favorecían a él, y aun así ganó jina.
- **Una vuelta no basta.** Con la última evaluación, los dos empataban a 10 de 10. La diferencia salió al sumar la primera.
- **No comparar a quien juega con desventaja.** `multilingual-e5-large` necesita que los textos empiecen por «query: » o «passage: », y nuestro buscador no lo pone. Habría perdido por eso, así que se dejó fuera.
- **Leer las listas, no solo los números.** «Puesto medio 2,0» no dice que en el hueco del dato haya un gato llamado Sargento.
- **Al cambiar el buscador, se repite la evaluación de la detective.** Si no, no se sabe a cuál de los dos se debe un cambio en las notas.

---

## Dónde está el código

| Parte | Fichero, en `server/src/detective_on_trial/` | Qué hace |
|---|---|---|
| 1 | `evaluation/experiment.py` | Lanza la evaluación en LangSmith |
| 1 | `case/scoring.py` | Calcula cada nota |
| 1 | `services/model_client.py` | La lista `MODELS`, el precio y la llamada con su límite de tiempo |
| 2 | `evaluation/search_comparison.py` | Repite las búsquedas con cada modelo |
| 2 | `services/archive_search.py` | El buscador, con el modelo elegido |
| Las dos | `evaluation/result_tables.py` | Enseña los resultados en la terminal |

## Reflexiones

### ¿Cómo se lo explicarías a alguien que no lo conoce?

Es un examen. A varios modelos les doy las mismas 12 peticiones, que ya tienen su solución escrita, y se las doy tres veces, porque el mismo modelo no contesta siempre igual. Después no miro solo quién acierta más: miro también en qué se equivoca, cuánto tarda y cuánto cuesta.

### ¿Cuál ha sido el mayor reto, y cómo se ha resuelto?

Fiarme de las notas. Varias veces el número estaba bien y lo de detrás no: un acierto sin haber encontrado el dato, una llamada colgada 58 segundos, o una tabla que al día siguiente habría salido vacía. Se resolvió mirando las peticiones una a una y pidiendo a otro agente que revisara el código sin conocer nuestras explicaciones.

### ¿En qué otro negocio serviría, y qué cambiaría?

En una tienda que contesta reclamaciones con IA: se guardan reclamaciones ya resueltas por una persona, se pasan por varios modelos y se compara. Cambiaría qué error es el peor. Aquí es detener a un inocente; allí podría ser devolver dinero que no toca. Y se elegiría el que menos falla, no uno que se equivoque de vez en cuando.

### ¿Qué harías distinto la próxima vez?

Decidir antes de evaluar qué nota manda y cuánto fallo se acepta. Aquí la regla cambió con los resultados delante, porque nos dimos cuenta de que un modelo perfecto dejaba el juego sin gracia. Y usaría más peticiones: con 12, dos fallos de diferencia pueden ser casualidad.

### ¿Cómo se comparan dos modelos de forma justa, y cómo se elige uno?

**En resumen:** Con el mismo examen para los dos: las mismas peticiones, las mismas instrucciones, el mismo buscador y las mismas vueltas. Primero descarto los que tardan demasiado; después, los que cometen el error más grave; y entre los que quedan decido por lo que necesita el producto y por el precio. En el juego ganó Luna y no Ember, que lo acertaba todo, porque la comisaria necesita algo que pillar.

**Otras preguntas sobre esta pieza:**

| Pregunta | Respuesta |
|---|---|
| ¿Qué nota se mira primero? | `precision`, porque baja cuando la detective se pasa, que es el peor error. `accuracy` sola no dice en qué falla |
| ¿Por qué no basta con probar un modelo una vez? | Porque no contesta siempre igual. En la petición 4, Haiku acertó dos veces y falló una |
| ¿Razonar más mejora siempre? | No está claro. Luna razonando un poco falló 1 de 35, y sin razonar, 3 de 36: muy poca diferencia para asegurarlo |
| ¿El modelo más barato por ficha es el que menos cuesta? | No siempre. Los tres cobraban lo mismo, y Haiku costó casi el triple: corta el texto en más fichas y no aprovechó la caché |
| ¿Por qué se evalúa el buscador aparte? | Para saber si la detective razonó mal o le faltaba el dato. Se arreglan en sitios distintos |
| ¿Cada cuánto se repite? | Cuando salen modelos nuevos o cambian los precios, y siempre que cambien las instrucciones, las peticiones o el buscador |
