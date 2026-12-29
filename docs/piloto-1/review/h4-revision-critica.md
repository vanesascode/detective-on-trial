# Revisión crítica: H4, «La detective decide»

Fecha: 2026-12-29 · Historia: H4, «La detective decide» · Diff: rama `h4-the-detective-decides`, sin commit (`git diff HEAD`) · Contestada por: agente juez nuevo, que no construyó el código, con Claude Opus 5.6 (`claude-opus-5-6`) · Revisión de código: hecha, en `h4-revision-codigo.md`

Las rutas de código parten de `server/src/detective_on_trial/`, y las de pruebas, de `server/tests/`. «Programa temporal» es uno mío, fuera del repo y ya borrado, con respuestas inventadas: no llamó a OpenRouter ni tocó la base de datos.

**Comprobaciones, ejecutadas por mí:** `ruff check` ➜ `All checks passed!` · `ruff format --check` ➜ `32 files already formatted` · `pyright` ➜ `0 errors, 0 warnings` · pruebas ➜ 20 + 17 + 18 + 113 = **168 pasan, ninguna falla**.

**Criterios de aceptación:** se cumplen los dos de H4. A12: `test_at_the_limit_no_model_is_called_and_it_says_why` pasa. Seis usos como máximo: `test_after_six_uses_it_decides_with_what_it_has` y `test_asking_for_eight_at_once_runs_six_and_answers_all` pasan. También A1, en las 12 peticiones (`test_agent_never_sees_the_solution.py:93`).

## 1️⃣ Las 7 preguntas

### 1. ¿Sigue los patrones del repo y las normas de código limpio?

- **Imité:** `archive_search.py` · una sola puerta a cada servicio de fuera; `model_client.py` hace lo mismo con OpenRouter. `terminal.py:89` sigue la forma de `show_search`: leer los argumentos, ejecutar y convertir los fallos en un mensaje.
- **Patrón nuevo (y por qué):** el grafo de LangGraph (`agent/graph.py:89`), pasos unidos por flechas, pedido por el ADR-001. El modelo entra desde fuera (`Model`, `graph.py:49`), y por eso las pruebas usan uno inventado sin gastar.
- **Normas:** nombres claros y funciones cortas. Dos excepciones a la vista: `graph.py:9` apaga dos avisos de pyright, con el motivo escrito, y `_show_step` (`terminal.py:160`) rellena un diccionario que recibe, y lo avisa.

### 2. ¿Cambió más de lo pedido?

- `model_client.py` · nuevo · llama a OpenRouter, repite si falla y apunta el coste
- `spending_tracker.py` · nuevo · guarda cada gasto y aplica el tope de 10 $
- `agent/graph.py` · nuevo · los cuatro pasos, el máximo de 6 usos y los 60 segundos
- `agent/tools.py` · nuevo · ofrece al modelo la búsqueda y la calculadora
- `agent/instructions.py` · nuevo · los tres textos que recibe el modelo
- `agent/context.py` · modificado · `describe_request` pasa a ser pública, para usarla en el anuncio
- `archive_search.py` · modificado · 5 segundos por búsqueda, y `search_archive` se llama ahora `find_facts`
- `terminal.py`, `pyproject.toml` y `uv.lock` · modificados · el comando `show-decision` y las librerías
- `fake_model.py`, `test_graph.py`, `test_model_client.py`, `test_show_decision.py` y `test_spending_tracker.py` · nuevos · pruebas. `test_archive_search.py` · modificado · solo el nombre nuevo. `test_agent_never_sees_the_solution.py` · modificado · A1 en todo lo que recibe el modelo
- `README.md` y `docs/` · modificados · el comando, los contratos, las decisiones y el estado
- **Fuera de lo pedido:** el dibujo del grafo y su librería, `grandalf`. No está en los criterios; el plan dice que lo pidió la usuaria. · **Duplicados o lógica mezclada:** ninguno.
- **Tamaño:** 563 líneas nuevas de código y 815 de pruebas, y todo está junto en la misma carpeta de trabajo. El plan eligió dos PR: habrá que separarlo al hacer los commits.
- ⚠️ Problema (leve): `grandalf` está en `server/pyproject.toml:9`, pero no en la tabla de librerías de `ARCHITECTURE.md`, sección 8. 🧪 Cómo verlo: buscar «grandalf» en `docs/piloto-1/ARCHITECTURE.md` ➜ no sale. **Resuelto:** está en la tabla de `ARCHITECTURE.md`, sección 8.

### 3. ¿Qué alternativas descartó y por qué?

- Un bucle de reintentos escrito a mano, o dos capas para el mismo fallo → una capa por fallo: juntas se multiplicarían, 3 × 3 = 9 llamadas (`DECISIONES.md`, 2026-12-28).
- Dar la clase de Pydantic a la librería para que compruebe los campos → se da el esquema y lo comprueba nuestro código, para no perder el coste (`model_client.py:68`).
- Instrucciones que solo nombran las herramientas → se le dice que busque lo que no sepa: si falla, el fallo es suyo (`DECISIONES.md`, 2026-12-28).
- Varios temas en una búsqueda → uno por búsqueda, porque el buscador mezcla los significados (`DECISIONES.md`, 2026-12-29).
- Que el código haga siempre la cuenta → la hace una calculadora que el modelo decide usar (ADR-001).

### 4. ¿Hay casos límite probados?

Salida real de `uv run pytest -v`:

- **Entrada vacía:** `test_model_client.py` ➜ `...can_be_asked_for_again[empty choices] PASSED`, `[no choices] PASSED`. `test_spending_tracker.py` ➜ `test_it_can_start_with_nothing_spent PASSED`
- **Datos corruptos:** `test_model_client.py` ➜ `...paid_and_not_asked_again_here[no fields] PASSED`, `[written twice] PASSED`, `[cut short] PASSED`; `...not_taken_for_a_finished_one[unreadable tool call] PASSED`. `test_graph.py` ➜ `test_the_model_is_told_when_it_uses_a_tool_wrongly[wrong data] PASSED`
- **Fallo de red o timeout:** `test_model_client.py` ➜ `test_a_failed_call_is_made_again[429] PASSED`, `[503] PASSED`, `[cut] PASSED`, `test_it_gives_up_after_three_tries PASSED`. `test_graph.py` ➜ `test_it_does_not_decide_when_it_cannot_search PASSED`, `test_a_turn_that_takes_too_long_fails PASSED`
- **Permisos insuficientes:** no hay usuarios ni permisos. Con una clave rechazada (401 inventado, programa temporal) ➜ `ModelError: openai/gpt-6-luna no ha contestado: Error code: 401 - No auth`, sin la clave en el texto.
- **Sin prueba automática:** el corte de 5 segundos de una búsqueda (`archive_search.py:34`) y el mensaje de los 60 segundos (`terminal.py:126`). Los probé con un programa temporal y tiempos más cortos, y funcionan: `RuntimeError('Qdrant has not answered in 1 seconds')` y `La detective no ha terminado en 1 segundos.`

⚠️ Problema (medio): algunas respuestas rotas con código 200 no se repiten, aunque `ARCHITECTURE.md`, sección 6, dice que sí. `model_client.py:101` no recoge `AttributeError`, y `model_client.py:105` pide el coste antes de mirar si la respuesta trae un error. 🧪 Cómo verlo: en `test_model_client.py`, preparar cada respuesta y llamar al cliente. Todas deberían dar `UnusableAnswerError`, que es el que se repite: **Resuelto:** `_call` recoge también `AttributeError`, y mira si la respuesta está rota antes de pedir su coste. 7 respuestas rotas, probadas en `reply` y en `fill_in`.

| Respuesta con código 200 | Llamada | Qué sale |
|---|---|---|
| Una página HTML, o `null` | `fill_in` | `AttributeError: 'str' object has no attribute 'choices'` (con `null`, `'NoneType'`) |
| `"message": null` | `reply` y `fill_in` | `AttributeError: 'NoneType' object has no attribute...` |
| `finish_reason: "error"`, sin `usage` | `reply` y `fill_in` | `ModelError: OpenRouter no ha dicho cuánto ha costado la llamada`: no se repite y tapa el motivo |

En `show-decision`, un `AttributeError` acaba en «Ha fallado algo que no esperábamos». No sé con qué frecuencia manda OpenRouter estas respuestas.

### 5. ¿Es lo más simple?

- Si tuviera que dejarlo en la mitad de código, sobraría: el dibujo del grafo con `grandalf`, `--model` hasta H5 y parte de los mensajes de error de `show_decision` (`terminal.py:114-138`). No llegaría a la mitad sin quitar reintentos, coste o tope, que están pedidos.
- Lo más difícil de seguir es `terminal.py:132-157`: saca el error fuera del `async with` porque la conexión con el archivo lo mete en un grupo. Está explicado, y tiene pruebas.

### 6. ¿Cumple las reglas de seguridad y errores?

- **Zonas sensibles:**
  - `model_client.py:46` · usa la clave de OpenRouter · `model_client.py:90` · la llamada que gasta
  - `model_client.py:112` · lee el coste y lo manda apuntar
  - `spending_tracker.py:22` y `:36` · crea la tabla y escribe el gasto, con parámetros enlazados
  - `spending_tracker.py:42` · el tope de 10 $ · `terminal.py:104` · se comprueba antes de crear el cliente
  - Autenticación de usuarios y datos personales: no aplica.
- **Dónde se valida y limpia lo que viene de fuera:** el número y el modelo, en `terminal.py:92-95`; los campos de la decisión, en `model_client.py:78`; las respuestas cortadas, en `model_client.py:108`; los datos de las herramientas, con sus tipos en `agent/tools.py:22-55`.
- **Secretos del flujo y cómo se comprobó que no salen en registros, errores ni interfaz:** `OPENROUTER_API_KEY` y `DATABASE_URL`, guardadas como `SecretStr`. Con una clave inventada, no salió en ninguno de los errores que provoqué ni al imprimir el cliente. De la base de datos solo se enseña el motivo (`terminal.py:118`); esto lo he leído, no lo he provocado con una dirección mala.

⚠️ Problema (medio): se pierde el coste de una respuesta que lo trae, si no se puede leer lo demás. El plan (paso 1) dice que toda respuesta con precio se apunta, «también las que no sirven», y ese gasto no cuenta para los 10 $. En `model_client.py:101-104` se lanza el error sin llamar a `_record`. 🧪 Cómo verlo: respuesta 200 con `"usage": {"cost": 0.0012}` y `"choices": []`, `"choices": null` o un campo `error` ➜ `UnusableAnswerError`, y la lista de gastos queda vacía. Como se repite, puede pasar 3 veces por paso. No sé si OpenRouter cobra en esos casos. **Aceptado por la usuaria como límite conocido:** habría que leer la respuesta en bruto, antes que LangChain. Corregidos el plan y `ARCHITECTURE.md`, «Coste que no se ve», y apuntado el riesgo si el juego crece en `BRAINSTORMING.md`.

### 7. ¿Dónde falla y qué suposiciones oculta?

- ⚠️ Problema (leve): si el buscador se cierra a mitad, el comando no dice que ha fallado la búsqueda. Al tercer intento llega `ClosedResourceError`, que no está en `SEARCH_ERRORS` (`terminal.py:24`). 🧪 Cómo verlo: con un servidor MCP inventado que se cierra al recibir la búsqueda ➜ `Ha fallado algo que no esperábamos. Error recibido: ExceptionGroup(... [ClosedResourceError()])`. Además, los tres intentos usan la misma conexión rota, así que repetir no sirve. **Resuelto:** `find_facts` lo convierte en un fallo de búsqueda. Los 3 intentos siguen usando la misma conexión.
- ⚠️ Problema (leve): en Windows, al guardar la salida en un fichero (`uv run show-decision 1 > salida.txt`), un carácter como «→» en un texto del modelo corta el comando con el dinero ya gastado. En la terminal normal no lo he visto fallar, porque no lo he probado. 🧪 Cómo verlo: con un modelo inventado cuyo mensaje final lleva «→» y la salida a un fichero ➜ `UnicodeEncodeError: 'charmap' codec can't encode character '\u2192'` en `terminal.py:140`, y no se ve la decisión. **Resuelto:** el carácter que no se puede escribir sale como «?», y la decisión se ve.
- **Los 15 segundos no son por llamada entera**, sino sin recibir nada. Con un servidor local que mandaba un espacio cada 0,2 s y una espera de 0,5 s, la llamada duró 3,2 s y no se cortó. Quedan los 60 segundos como tope. No sé si OpenRouter manda espacios así.
- **La base de datos no tiene espera máxima al escribir:** `database.py:16` solo limita la conexión. `_record` escribe parando todo lo demás, y mientras tanto los 60 segundos no cortan. Simulado con una espera que bloquea 2 s y un tope de 0,5 s ➜ `TimeoutError tras 2.0 s`.
- **El tope se mira una vez, al empezar:** dos comandos a la vez, o el último antes de llegar, pueden pasarse un poco. El plan lo acepta.
- **Una decisión sin sentido se acepta:** `request_order` con `-5` horas y el artículo `REG-99` pasa la validación (`graph.py:36`). Se supone que la nota de H5 lo contará como fallo.
- **Solo se prueba con respuestas inventadas:** no sé si `meta/muse-ember` y `anthropic/claude-haiku-5.5` admiten el paso `decide`, que recibe usos de herramientas en la conversación, pero no la lista de herramientas (`graph.py:123`).

## 2️⃣ Antes de fusionar (para ti, 3 minutos)

1. Lee solo: `Decision` (`agent/graph.py:36`), la tabla `model_calls` (`spending_tracker.py:24`), los contratos de `ARCHITECTURE.md`, sección 6, las pruebas y las zonas sensibles de la pregunta 6.
2. Ejecuta (o pide el registro real) las pruebas y un caso de error provocado a propósito: los de los «⚠️ Problema» de arriba sirven. No gastan si usas `test_model_client.py`.
3. Si el agente no explica por qué escribió algo, se borra y se pide más simple.
