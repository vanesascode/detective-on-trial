# Revisión de código: H4, «La detective decide»

**Qué se revisó:** `git diff HEAD` de la rama `h4-the-detective-decides`, sin commit (2026-12-29): `server/` y `README.md`.
**Contra qué:** H4 en `BACKLOG.md`, A1 y A12 en `SPEC.md`, `ARCHITECTURE.md`, ADR-001, 002 y 006, `CONSTITUTION.md` y `CLAUDE.md`.

Las líneas son las de ahora, con los comentarios `REVIEW CLAUDE` puestos.

## 🚦 Resumen

```
🔴 HIGH: 0     🟠 MEDIUM: 2     🟡 LOW: 4     ·     Sospechas sin confirmar: 0
```

La historia cumple lo que pide: tope de 10 $, 6 usos como máximo y 3 intentos de búsqueda con espera de 5 segundos. Lo que falla son las respuestas rotas del modelo.

## 1️⃣ Hallazgos y cómo probarlos

### #1 · 🟠 MEDIUM · Una respuesta rota cuenta como «ya puedo decidir»

**Qué pasa:** si la respuesta del paso `agent` llega estropeada, la detective decide sin haber buscado y nadie avisa.

```
pide buscar, con el texto cortado → «no pide herramientas» → decide sin el dato
                                    debería: repetir la llamada
```

- 📍 **Dónde:** `server/src/detective_on_trial/agent/graph.py:138-139`; el arreglo va en `_call`, de `model_client.py`
- ⚠️ **Por qué importa:** parece un fallo de criterio de la detective, y en H5 bajaría la nota del modelo sin motivo. `ARCHITECTURE.md` dice que no decide sin poder buscar.
- 🧪 **Cómo lo pruebas tú:** no se puede a mano: depende de que el modelo o el proveedor fallen en ese momento.
- 🤖 **Prueba automática:** se reprodujo con un programa temporal ya borrado, con `FakeOpenRouter` y tres segundas respuestas distintas: petición de herramienta con el texto cortado, `finish_reason: "length"` y `finish_reason: "error"`. En las tres, los pasos fueron `announce`, `agent`, `decide`, sin ninguna búsqueda. Para repetirlo en `test_graph.py`: `FakeModel([AIMessage("", invalid_tool_calls=[...])])`.
- 🔧 **Estado:** arreglado el 2026-12-29. Confirmado con 7 casos de prueba que fallaban antes: `_call` rechaza la respuesta rota, con su gasto apuntado, y `announce` y `agent` se repiten hasta 3 veces, como `decide`

### #2 · 🟠 MEDIUM · Un fallo que llega con código 200 no se reintenta

**Qué pasa:** OpenRouter a veces contesta «todo bien» (código 200) con un error dentro. Ahí hay un solo intento, y no tres.

```
código 503           → 3 intentos
200 con error dentro → 1 intento, y se pierde el turno
```

- 📍 **Dónde:** `server/src/detective_on_trial/model_client.py:115-116`
- ⚠️ **Por qué importa:** `ARCHITECTURE.md` (sección 6) y `SPEC.md` (flujo 1) piden 3 intentos. Se pierde también lo ya pagado en ese turno.
- 🧪 **Cómo lo pruebas tú:** no se puede a mano: depende de un fallo del proveedor. [OpenRouter lo documenta](https://openrouter.ai/docs/api/reference/errors-and-debugging).
- 🤖 **Prueba automática:** `uv run pytest -v tests/test_model_client.py -k failure_inside`. Pasa con una sola respuesta preparada, y eso demuestra que no hay segundo intento.
- 🔧 **Estado:** arreglado el 2026-12-29. Confirmado con 3 casos de prueba que fallaban antes: el error dentro de un 200, una respuesta sin contenido y una con la lista vacía. Ahora son `UnusableAnswerError`, y el grafo repite el paso hasta 3 veces, igual que en #1. Si esa respuesta rota tuvo coste, no se puede apuntar: la librería no lo entrega

### #3 · 🟡 LOW · Una llamada colgada nunca se reintenta

**Qué pasa:** cada llamada puede esperar 60 segundos, lo mismo que el turno entero. El turno se acaba siempre antes.

- 📍 **Dónde:** `server/src/detective_on_trial/model_client.py:25`, y `TURN_SECONDS` en `agent/graph.py:31`
- ⚠️ **Por qué importa:** ese límite no sirve de nada, y una sola llamada colgada pierde el turno.
- 🧪 **Cómo lo pruebas tú:** no se puede a mano: haría falta que OpenRouter se quedara colgado.
- 🤖 **Prueba automática:** no disponible: se ha visto leyendo el código, sin reproducirlo.
- 🔧 **Estado:** arreglado por la usuaria el 2026-12-29: `TIMEOUT_SECONDS` baja de 60 a 15 segundos, y los 3 intentos caben en el turno. Es un ajuste, sin prueba propia. Si otro modelo es más lento, se verá en H5

### #4 · 🟡 LOW · Cualquier fallo inesperado se achaca al buscador

**Qué pasa:** un error que el programa no conoce sale como «No se ha podido buscar en el archivo», aunque sea del modelo.

- 📍 **Dónde:** `server/src/detective_on_trial/terminal.py:142`
- ⚠️ **Por qué importa:** manda a mirar donde no es. El error de verdad sí sale debajo.
- 🧪 **Cómo lo pruebas tú:** no se puede a mano: hace falta una respuesta rara de OpenRouter.
- 🤖 **Prueba automática:** se reprodujo con un programa temporal ya borrado: una respuesta con `"choices": null` sale de `_decide` como `ExceptionGroup` con un `TypeError` dentro, que es lo que recoge esta línea.
- 🔧 **Estado:** arreglado el 2026-12-29. El ejemplo del revisor (`choices: null`) ya lo resolvía #2. Quedaba cualquier otro error inesperado: confirmado con una prueba que fallaba antes. Ahora solo se culpa al buscador si el fallo es suyo

### #5 · 🟡 LOW · No se sabe qué búsqueda encontró cada lista

**Qué pasa:** con varias búsquedas a la vez salen todas las preguntas y después todas las listas, sin título.

```
Busco A · Busco B · 1-5 · 1-5        debería: «A»: 1-5 · «B»: 1-5
```

- 📍 **Dónde:** `server/src/detective_on_trial/terminal.py:192`
- ⚠️ **Por qué importa:** la historia pide ver los pasos «para entender cómo piensa».
- 🧪 **Cómo lo pruebas tú:** se ve en cualquier ejecución de `show-decision` con varias búsquedas a la vez. No hace falta gastar en otra: sirve una salida que ya tengas.

    ➜ Si falla ves: listas seguidas sin su pregunta. Si está bien ves: cada lista debajo de la suya
- 🤖 **Prueba automática:** no hay. Bastaría pedir dos búsquedas en `test_show_decision.py` y mirar el orden.
- 🔧 **Estado:** arreglado el 2026-12-29: cada lista lleva encima su pregunta. El orden no cambia, a petición de la usuaria: varios «Busco» seguidos siguen queriendo decir que se pidieron a la vez. Lo comprueba una prueba que fallaba antes

### #6 · 🟡 LOW · La prueba del turno entero comprueba solo una parte de A1

**Qué pasa:** busca frases de la solución, pero no pruebas posteriores, y no mira las descripciones de los campos de `Decision`, que también recibe el modelo.

- 📍 **Dónde:** `server/tests/test_agent_never_sees_the_solution.py:98`
- ⚠️ **Por qué importa:** es la prueba que vigila la regla P1, y `BACKLOG.md` pide comprobar A1 en todo lo que recibe el modelo. **Hoy no se filtra nada:** se comprobó que ninguna prueba posterior llega en las 12 peticiones.
- 🧪 **Cómo lo pruebas tú:**
    1. Copia en `INVESTIGATE`, de `instructions.py`, el texto de una prueba posterior a la petición 1.
    2. Lanza `uv run pytest -v tests/test_agent_never_sees_the_solution.py`.
    3. Deshaz el cambio.

    ➜ Si falla ves: todo pasa. Si está bien ves: la prueba del turno entero falla
- 🤖 **Prueba automática:** se reprodujo con un programa temporal ya borrado, en la petición 1: con una prueba posterior en las instrucciones, o con una frase de la solución en `Decision`, la prueba sigue pasando.
- 🔧 **Estado:** arreglado el 2026-12-29. La prueba mira ahora también las pruebas posteriores y los formularios que recibe el modelo: las fichas de las herramientas y los campos de `Decision`. Confirmado colando una pista en memoria: antes no avisaba en esos dos casos, y ahora sí

## 2️⃣ Confianza

- ✅ **Verificados:** #1, #2, #4 y #6, reproducidos sin gastar. #3 y #5, leyendo el código y a quien lo llama; #5 encaja también con la salida real que pegó la usuaria.
- ❓ **Sospechas sin confirmar:** ninguna numerada. Dentro de #1, que la API rechace la petición rota reenviada no está comprobado.
- 🗑️ **Descartado:**
    - Horas que no cuadran con la decisión (pedir la orden con 0 horas): es un fallo del modelo que la nota tiene que medir (R9).
    - El tope se mira solo al empezar la petición: es lo que dice `ARCHITECTURE.md`.
    - Coste de una llamada cortada a los 60 segundos: ya está documentado.
    - Claves en los mensajes: el error de la base de datos enseña solo el motivo, y al buscador no se le pasan las claves del juego.
    - Código muerto y dependencias: no se encontró nada que reportar, y `uv.lock` cuadra con `pyproject.toml`.

**Con los comentarios puestos:** `ruff check`, `ruff format --check` y `pyright`, sin errores. `pytest`: 155 pasan.

## 3️⃣ No revisado

- **Llamadas reales a los modelos:** cuestan dinero. Queda por ver si `meta/muse-ember` y `anthropic/claude-haiku-5.5` aceptan el paso `decide`, que manda la conversación con herramientas usadas pero sin volver a ofrecerlas. Lo puede lanzar la usuaria, por menos de 1 céntimo según el README: `uv run show-decision 1 --model anthropic/claude-haiku-5.5`.
- **Calidad de las instrucciones:** si llevan a decidir bien se mide en H5.
- **Definición de hecho:** la carpeta de aprendizaje, las horas y el roadmap, por contexto limpio.
- **`uv.lock`:** solo se comprobó que cuadra, sin leerlo.
- **Cortar la conexión con Supabase o con Qdrant a mitad de un turno real.**

Ficheros abiertos:

- Skill `review-and-qa`: `references/code-review.md`, `references/analysis-checklist.md`, `references/scope-and-quality-bar.md`, `references/comment-format.md`, `assets/review-comment.template.md`, `assets/summary-report.template.md`
- Raíz: `CLAUDE.md` (ya venía en el contexto), `README.md` (el cambio y desde «Pasar las pruebas»), `.env.example`, `.github/workflows/check.yml`, `.github/workflows/estado-del-proceso.yml`
- `docs/proyecto/`: `CONSTITUTION.md`
- `docs/piloto-1/`: `BACKLOG.md` (en parte), `SPEC.md` (en parte), `ARCHITECTURE.md`, `adr/ADR-001-agent-graph.md`, `adr/ADR-002-archive-search.md`, `adr/ADR-006-models.md`
- `data/`: `regulations.md`, `cases/last_chime/expected.json` (el principio)
- `server/`: `pyproject.toml`, `README.md`
- `server/src/detective_on_trial/`: `agent/context.py`, `agent/graph.py`, `agent/instructions.py`, `agent/tools.py`, `archive_search.py`, `case_reader.py`, `database.py`, `hours_calculator.py`, `model_client.py`, `settings.py`, `solutions.py`, `spending_tracker.py`, `terminal.py`
- `server/tests/`: `conftest.py`, `fake_model.py`, `test_agent_never_sees_the_solution.py`, `test_archive_search.py`, `test_graph.py`, `test_model_client.py`, `test_show_decision.py`, `test_spending_tracker.py`
- Fuera del proyecto: `langchain_openai/chat_models/base.py` (en parte) y la página de errores de OpenRouter. En `agent-eval-playbook` solo se buscaron nombres de ficheros

---

**Nota de quien coordinó la revisión (2026-12-29), añadida después:** el contexto del revisor no estaba del todo limpio. El sistema le copió los últimos mensajes de la usuaria: la salida de la petición 12, las filas de `model_calls` y sus preguntas. No recibió las respuestas de quien construyó, y dice que no abrió ningún fichero prohibido. No se ha podido confirmar con su registro, que está vacío. Según él, solo influyó en #5, que se fijó en esa salida, y en los tiempos que cita en el comentario de #3.
