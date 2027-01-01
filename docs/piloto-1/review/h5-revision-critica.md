# Revisión crítica: H5

Fecha: 2026-12-30 · Historia: H5, «Comparar modelos» · Diff: rama `h5-compare-models`, sin commit, contra `HEAD` (`0b06fee`) · Contestada por: agente juez nuevo, Claude Opus 5.6 · Revisión de código: hecha, en `h5-revision-codigo.md`

> La contesta un agente juez nuevo, no quien construyó. Las rutas de código parten de `server/src/detective_on_trial/`, y las de pruebas, de `server/tests/`. Las pruebas propias se hicieron fuera del repositorio, sin claves ni gasto.

**En resumen:** cumple lo pedido. A9, A12, A13, A15 y P1 tienen prueba, y la tabla real coincide con la del ADR-006. Hay 5 problemas. El 1 y el 2 pueden dar notas engañosas y conviene arreglarlos antes de fusionar; los otros 3 son mensajes o textos que confunden.

**Controles, ejecutados por el juez:** `pytest` ➜ 246 pasan, con 55 avisos de librerías · `ruff check` ➜ «All checks passed!» · `ruff format --check` ➜ 47 ficheros bien · `pyright` ➜ 0 errores.

## 1️⃣ Las 7 preguntas

### 1. ¿Sigue los patrones del repo y las normas de código limpio?

- **Imité** (deducido del código, porque no lo construí yo): `terminal.py`, `show_decision` · cada comando lee sus opciones, llama a las piezas y convierte los errores en un mensaje. `evaluate_model`, `compare_searches` y `compare_models` hacen lo mismo. `case/scoring.py` sigue a `case/hours_calculator.py`: reglas del caso, sin red.
- **Patrón nuevo (y por qué):** la carpeta `evaluation/`, que junta lo que mide a la detective (decidido, en `DECISIONES.md`). Y un LangSmith inventado que contesta en el propio ordenador (`fake_langsmith.py`), para probar con la librería de verdad sin mandar nada fuera.

### 2. ¿Cambió más de lo pedido?

- `case/scoring.py` · nuevo · corrige una respuesta y saca las notas de una vuelta
- `case/solutions.py` · modificado · lee también `needs`, el dato que hacía falta
- `evaluation/experiment.py` · nuevo · sube las peticiones, lanza la evaluación, la vuelve a leer y calcula el coste previsto
- `evaluation/search_comparison.py` · nuevo · repite las búsquedas con cada buscador
- `evaluation/result_tables.py` · nuevo · informe y tablas de la terminal
- `terminal.py` · modificado · los tres comandos y la confirmación
- `services/model_client.py` · modificado · lista de modelos con su esfuerzo de razonar, precio y corte a los 15 segundos
- `services/archive_search.py` · modificado · deja elegir el buscador y la carpeta
- `services/spending_tracker.py` · modificado · dice cuánto queda del mes
- `agent/graph.py` · modificado · saca `start_conversation` a una función, sin cambiar lo que hace
- `server/pyproject.toml` y `uv.lock` · modificados · `langsmith` y los tres comandos
- `server/tests/` · 8 ficheros nuevos y 3 modificados · pruebas y servicios inventados
- Documentos · modificados · los dos README, `SPEC.md`, `ARCHITECTURE.md`, `BACKLOG.md`, `PLAN-ACTUAL.md`, ADR-006, ADR-007, `CASO-Y-JUEGO.md`, `DECISIONES.md`, `BRAINSTORMING.md`, `CLAUDE.md`, `.gitignore` y `docs/aprendizaje/` (esta última no la abrí)
- **Fuera de lo pedido:** poco. «Borrarlo todo cuando ya no se use», en los dos README, y la norma de vocabulario de `CLAUDE.md` no son de H5. El corte a los 15 segundos cambia también `show-decision`, pero hace falta: sin él, una llamada atascada estropea el tiempo que se mide.
- **Duplicados o lógica mezclada:** no hay ficheros duplicados. Hay tres repeticiones pequeñas: `terminal.py:239` crea el cliente que ya crea `connect_to_langsmith` (línea 320); `result_tables.py:253-254` repite `_score_answered` (línea 174); y la «respuesta perfecta» está escrita en `fake_experiments.py:16` y en `test_result_tables.py:14`.
- ⚠️ Problema 5: dos textos dicen que contestar `n` no gasta, y sí gasta la llamada de prueba. Son `docs/piloto-1/PLAN-ACTUAL.md`, paso 3 («Con `n` no se gasta nada»), y el nombre de la prueba `test_without_a_yes_nothing_is_uploaded_or_spent` (`test_evaluate_model.py:170`), que no comprueba el gasto. `SPEC.md` y el README sí lo dicen bien. 🧪 Cómo verlo: `terminal.py:233` llama al modelo antes de preguntar, en la 234. **Resuelto:** corregido el plan, y la prueba se llama ahora `test_without_a_yes_no_request_is_launched`.

### 3. ¿Qué alternativas descartó y por qué?

Salen de `DECISIONES.md` y de los ADR:

- Que `precision` mire también las horas → mezcla dos fallos, y las horas ya las mide `accuracy`.
- Una prueba corta de 5 peticiones → ahorra 1 céntimo y deja fuera la de «Sal de Orín».
- Un cuarto buscador, `multilingual-e5-large` → necesita unas palabras delante de cada texto que el servidor no pone: compararlo sería injusto.
- Seguir con `all-MiniLM-L6-v2` → encontró 19 de 20 datos; el elegido, 20 de 20.
- Todos los modelos con `low` → no todos admiten lo mismo, y Luna `low` casi no falla.
- Jugar con el que más acierta, Ember → no habría nada que pillar.
- Los tres ficheros de evaluación sueltos → no se entendía la estructura.
- **Sin explicar:** no encontré escrito por qué se descartó un tope fijo por petición, que era la suposición 1 del plan, a cambio de la llamada de prueba. El README explica para qué sirve la prueba, pero no está en `DECISIONES.md`.

### 4. ¿Hay casos límite probados?

- **Entrada vacía:** `test_a_run_without_answers_has_no_rates`, `test_when_every_request_fails_there_are_no_scores` y `test_without_evaluations_it_says_what_to_do_first` ➜ pasan: sale «-», no un 0, y dice qué lanzar antes.
- **Datos corruptos:** `test_a_reply_that_looks_correct_but_failed_can_be_asked_for_again`, `test_an_experiment_whose_examples_were_deleted_is_left_out` y `test_an_evaluation_launched_from_the_website_is_ignored` ➜ pasan.
- **Fallo de red o timeout:** `test_a_call_is_cut_even_if_it_keeps_sending_signs_of_life` y `test_an_experiment_with_a_right_a_wrong_and_a_failed_request` ➜ pasan: la petición sale «sin respuesta».
- **Permisos insuficientes:** `test_a_failure_says_why_and_what_was_spent`, con la clave de LangSmith rechazada ➜ pasa: «Comprueba LANGSMITH_API_KEY» y lo gastado.
- **Sin dinero:** `test_without_enough_money_it_does_not_even_ask` y `test_at_the_limit_the_target_calls_no_model` ➜ pasan.
- ⚠️ Problema 1: si se corrige una petición o una solución, LangSmith se queda con la vieja y nadie avisa. `upload_dataset` solo sube las que faltan (`evaluation/experiment.py:131-141`), y después se evalúa y se corrige con lo que hay allí. `PILOT-BRIEF.md` prevé este caso («si hay que corregir algo, se repiten todas»), pero repetirlas daría notas con la solución antigua. 🧪 Cómo verlo: subí las 12 a un LangSmith inventado, cambié las horas de la 12 a 60 y volví a subirlas ➜ «LOCAL 60, LANGSMITH 67». **Resuelto:** `upload_dataset` compara cada petición y su solución con la de LangSmith, corrige las que han cambiado y la terminal dice cuáles.
- ⚠️ Problema 2: una evaluación casi vacía sustituye a la buena en `compare-models`. `_is_valid` se conforma con una sola respuesta (`evaluation/experiment.py:259-260`). Pasa si se cae la red o se llega a los 10 $ a mitad: las demás quedan «sin respuesta», pero cuentan como hechas. La tabla avisa con «Sin respuesta», pero las notas salen de muy pocas: `accuracy` puede ser 1,00 (1 de 1). 🧪 Cómo verlo: una evaluación con 12 de 12 y, después, otra con 1 de 12 ➜ `pick_latest` elige la de 1. La prueba que hay solo cubre 0 respuestas y las cortadas. **Resuelto:** una evaluación solo cuenta si se contestó al menos la mitad.

### 5. ¿Es lo más simple?

- Son 1.111 líneas nuevas de código y 1.244 de pruebas. No vi piezas sin uso.
- Si tuviera que dejarlo en la mitad de código, sobraría:
  1. El informe de `evaluate-model` (`show_report` y lo que usa, unas 80 líneas de `result_tables.py`): LangSmith ya enseña esas notas. Lo pidió la usuaria.
  2. `compare-searches` entero (`search_comparison.py`, su tabla y su comando, unas 130 líneas): el buscador ya está elegido, y solo hará falta si se reabre el ADR-007.
  3. La explicación larga del coste (`terminal.py:336-379`): bastarían lo normal, el máximo y lo que queda. El resto ya está en el README.
  4. Los colores y las guías de lectura.
- Lo que no quitaría: `scoring.py`, `create_target`, la confirmación y la tabla de modelos.

### 6. ¿Cumple las reglas de seguridad y errores?

- **Zonas sensibles:**
  - `terminal.py:221` · dinero · mira el límite antes de la llamada de prueba
  - `terminal.py:233` · dinero · la llamada de prueba, antes de confirmar
  - `terminal.py:366-368` · dinero · no empieza si el peor caso no cabe, y pide la «s»
  - `evaluation/experiment.py:150` · dinero · vuelve a mirar el límite antes de cada petición
  - `services/model_client.py:121-163` · llamada externa y dinero · llama a OpenRouter y apunta el coste
  - `services/spending_tracker.py:36-59` · escritura · guarda cada llamada y suma el mes
  - `evaluation/experiment.py:122-141` y `179-204` · escritura externa · sube a LangSmith peticiones, soluciones y resultados; todo es inventado
  - `evaluation/experiment.py:149-162` · P1 · la detective recibe solo la petición. Lo comprueban `test_the_inputs_of_an_example_are_only_the_request` y `test_the_agent_does_not_use_the_solutions`
- **Dónde se valida y limpia lo que viene de fuera:** opciones del comando, `terminal.py:205-214` · precio, `model_client.py:68` · respuesta del modelo, `model_client.py:117` · lo leído de LangSmith, `experiment.py:318-322`.
- **Secretos del flujo y cómo se comprobó que no salen en registros, errores ni interfaz:** `OPENROUTER_API_KEY`, `LANGSMITH_API_KEY` y `DATABASE_URL`. Se guardan como `SecretStr` (`settings.py:16-18`), que no enseña su valor al imprimirse. De un fallo de la base de datos solo sale el motivo (`terminal.py:307-310`), y de LangSmith, solo el tipo de error (`313-317`). Lo comprobé leyendo el código; no provoqué errores con claves reales.
- ⚠️ Problema 3: si LangSmith falla al empezar la evaluación, el mensaje culpa a la búsqueda. El error ocurre con el archivo abierto (`terminal.py:392-394`), y esa conexión lo mete en un grupo que no llega al aviso de LangSmith (línea 253), sino al de la búsqueda (línea 255). `show_decision` ya evita esto en `_decide`. 🧪 Cómo verlo: con el buscador real y un fallo de conexión de LangSmith provocado ➜ «No se ha podido evaluar. Si falla la búsqueda, prueba antes con show-search», y un `ExceptionGroup`. **Resuelto:** el fallo de LangSmith sale fuera de la conexión con el archivo, como en `_decide`, y el aviso habla de LangSmith.
- ⚠️ Problema 4: si se llega a los 10 $ a mitad de una evaluación, el informe no dice por qué hay peticiones «sin respuesta». A12 pide que se explique. El modelo no se llama, que es lo importante, pero el motivo solo sale perdido entre avisos técnicos de la librería, porque `show_report` no lo recibe (`evaluation/experiment.py:318-322`). Pasa igual con cualquier otro fallo. 🧪 Cómo verlo: con el límite agotado tras la primera de 3 peticiones ➜ el informe dice «Sin respuesta» dos veces y nunca «límite»; la frase aparece solo en la salida de errores, dentro de un `Traceback`. **Resuelto:** el informe dice el motivo de las peticiones sin respuesta y cuántas veces se repite.

### 7. ¿Dónde falla y qué suposiciones oculta?

- **El gasto apuntado puede ser menor que el real.** De una llamada cortada a los 15 segundos no se sabe el precio, y no se apunta (`model_client.py:131-132`). El tope de 10 $ no la cuenta. El programa lo avisa antes de lanzar.
- **El «como mucho» no es un máximo seguro.** Se midió con Haiku y no cuenta repeticiones. Un modelo que razone mucho puede pasarlo. El README lo dice, y el límite se vuelve a mirar en cada petición.
- **«Gastado» es una resta de lo que queda del mes** (`terminal.py:245`). Si se juega a la vez, suma lo del juego. Si la evaluación cruza la medianoche del último día del mes, puede salir negativo.
- **Si la búsqueda se cae a mitad, se sigue pagando:** cada petición que queda llama al modelo antes de descubrir que no puede buscar.
- **Si se corta con Ctrl+C en la pregunta,** dice «Evaluación cortada. Sus notas no valen», aunque no se había lanzado nada. Y sin teclado (por ejemplo, desde otro programa) acaba en un `EOFError` sin explicar.
- **Una vuelta de prueba sustituye a tres.** `compare-models` usa la última completa, aunque sea de 12 peticiones. Avisa de que no se pueden comparar bien.
- **Suposición sobre LangSmith:** que siga guardando `num_repetitions` con ese nombre (`experiment.py:250`). Hoy funciona.
- **12 peticiones son pocas.** Luna `none` falla 3 de 36, y 2 de esas 3 son la petición 11. La elección es razonable, pero otra tanda puede dar otro número. El ADR-006 lo dice.
- **Pendiente del paso 6:** `ROADMAP.md` todavía dice que lo siguiente es construir H5.

**Lo que no pude comprobar:** la confirmación y la evaluación con dinero real, `compare-searches` con los tres buscadores (escribe en el repositorio) y las notas vistas en la web de LangSmith. Sí lancé `compare-models`, que es gratis y solo lee: sus números son los del ADR-006.

**Revisión de código:** hecha, en `h5-revision-codigo.md`. No la abrí.

## 2️⃣ Antes de fusionar (para ti, 3 minutos)

1. Lee solo: `Solution`, `Answer` y `RunScores` (`case/solutions.py` y `case/scoring.py`), `test_scoring.py`, `test_evaluate_model.py` y las zonas sensibles de la pregunta 6.
2. Ejecuta `uv run pytest -q` desde `server`, y pide ver los problemas 1 y 2 antes y después de arreglarlos.
3. Si el agente no explica por qué escribió algo, se borra y se pide más simple.

Ficheros abiertos: `CLAUDE.md` (cargado al empezar) · skill `review-and-qa`: `SKILL.md`, `references/critical-review.md`, `assets/critical-review.template.md` · `docs/piloto-1/`: `PLAN-ACTUAL.md` (líneas 1 a 208), `SPEC.md` (secciones 4 a 8, en parte), `BACKLOG.md` (filas de H5 y su diff), `ARCHITECTURE.md` (diff y líneas sueltas), `PILOT-BRIEF.md` (una línea, con un buscador), `adr/ADR-006-models.md` y `adr/ADR-007-embedding-model.md` (en parte) · `docs/proyecto/`: `CONSTITUTION.md`, `DECISIONES.md` y `BRAINSTORMING.md` (diff), `ROADMAP.md` (dos líneas, con un buscador) · `docs/caso-01/CASO-Y-JUEGO.md` (diff) · `README.md` y `README_EN.md` (diff y algunas líneas) · `.gitignore` y `server/pyproject.toml` (diff) · `.env.example` · `data/cases/last_chime/expected.json` (principio) · `server/src/detective_on_trial/`: `terminal.py`, `settings.py`, `agent/graph.py`, `case/scoring.py`, `case/solutions.py`, `evaluation/experiment.py`, `evaluation/result_tables.py`, `evaluation/search_comparison.py`, `services/archive_search.py`, `services/database.py`, `services/model_client.py`, `services/spending_tracker.py` · `server/tests/`: `conftest.py`, `fake_experiments.py`, `fake_langsmith.py`, `fake_model.py`, `test_agent_never_sees_the_solution.py`, `test_evaluate_model.py`, `test_experiment.py`, `test_model_comparison.py`, `test_result_tables.py`, `test_scoring.py`, `test_search_comparison.py`, y el diff de `test_archive_search.py`, `test_model_client.py` y `test_show_decision.py` · librería `langsmith`: `evaluation/_arunner.py` (líneas sueltas)
