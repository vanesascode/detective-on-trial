# Revisión de código: H5, «Comparar modelos»

**Qué se revisó:** `git diff HEAD` sobre `main`, sin commit (2026-12-30): `server/`, los dos README, `CLAUDE.md`, `.gitignore`, `SPEC.md`, `ARCHITECTURE.md`, `BACKLOG.md` y `docs/caso-01`.
**Contra qué:** H5 en `BACKLOG.md`; en `SPEC.md`, el flujo 4, «Las notas» y A9, A12, A13 y A15; `CONSTITUTION.md` y `CLAUDE.md`. Los ADR no se abrieron, por encargo.

Las líneas son las de ahora, con los comentarios `REVIEW CLAUDE` puestos.

## 🚦 Resumen

```
🔴 HIGH: 1     🟠 MEDIUM: 2     🟡 LOW: 4     ·     Sospechas sin confirmar: 1 (una parte del #3)
```

Las notas están bien calculadas, y A9, A12, A13 y A15 se cumplen. Lo que falla es volver a leer después las evaluaciones guardadas.

## 1️⃣ Hallazgos y cómo probarlos

### #1 · 🔴 HIGH · Las comparaciones solo leen las evaluaciones de las últimas 24 horas

**Qué pasa:** al día siguiente de evaluar, `compare-models` deja de ver esa evaluación, aunque siga en LangSmith.

```
evalúas hoy → mañana lanzas compare-models → «No hay evaluaciones»
                                             debería: la misma tabla que hoy
```

- 📍 **Dónde:** `server/src/detective_on_trial/evaluation/experiment.py:232`
- ⚠️ **Por qué importa:** si unas evaluaciones son de hoy y otras de ayer, las de ayer desaparecen de la tabla sin aviso. `compare-searches` también se queda sin búsquedas. La SPEC dice que la tabla se puede volver a sacar sin repetir las llamadas.
- 🧪 **Cómo lo pruebas tú:** es gratis, solo lee.
    1. Espera a que pasen más de 24 horas desde la última evaluación.
    2. Desde `server`, lanza `uv run compare-models`.

    ➜ Si falla ves: «No hay evaluaciones con el buscador actual». Si está bien ves: la tabla de siempre.
- 🤖 **Prueba automática:** con un LangSmith inventado se vio que la petición sale sin `min_start_time` (la fecha desde la que buscar). La librería instalada, langsmith 0.18.4, dice en `resources/runs/runs.py` que entonces vale «1 day ago». Las pruebas actuales no lo ven porque `FakeExperiments` ignora las opciones de la consulta. No se probó con el LangSmith real.
- 🔧 **Estado:** arreglado. Las respuestas se piden por dataset, y la prueba inventada ya no acepta pedirlas por proyecto. Comprobado con el LangSmith real: salen las cuatro evaluaciones. Que sigan saliendo pasadas 24 horas se verá mañana.

### #2 · 🟠 MEDIUM · Una evaluación cortada sustituye a la buena

**Qué pasa:** `compare-models` usa la última evaluación de cada modelo aunque esté a medias o hayan fallado todas sus peticiones.

```
36 respuestas buenas → relanzas y cortas en la 4 → la tabla enseña 4 de 4 aciertos
                                                   debería: seguir con las 36
```

- 📍 **Dónde:** `server/src/detective_on_trial/evaluation/experiment.py:272`
- ⚠️ **Por qué importa:** al cortar, el programa dice «Sus notas no valen», pero luego las usa para elegir modelo. Solo avisa si los modelos de la tabla tienen distinto número de respuestas.
- 🧪 **Cómo lo pruebas tú:** no conviene a mano, porque gasta dinero.
- 🤖 **Prueba automática:** se reprodujo con una prueba temporal ya borrada. Para repetirla en `test_model_comparison.py`: añade a `FakeExperiments` una evaluación de 36 respuestas y otra posterior de 4, del mismo modelo. Sale «4 de 4», sin aviso. Con 12 respuestas a `None` también gana la última.
- 🔧 **Estado:** arreglado. LangSmith ya guarda cuántas vueltas se pidieron (`num_repetitions`): si faltan respuestas, o no se contestó ninguna, se usa la evaluación anterior.

### #3 · 🟠 MEDIUM · Hay dinero que no se cuenta ni se avisa

**Qué pasa:** el gasto sale más bajo de lo real en tres sitios.

- **Llamadas cortadas a los 15 segundos:** no se apunta nada, y la detective las repite. Si OpenRouter las cobra, faltan en «Gastado» y en el límite de 10 $.
- **Coste en `compare-models`:** no suma las peticiones sin respuesta. Un modelo que falla parece más barato, y el precio es lo que desempata.
- **«Como mucho»:** no cuenta las llamadas repetidas. El README lo dice, pero la pantalla no.

- 📍 **Dónde:** `server/src/detective_on_trial/services/model_client.py:141`; también `evaluation/experiment.py:315`, `evaluation/result_tables.py:210` y `terminal.py:366`
- ⚠️ **Por qué importa:** el límite mensual es una regla de la constitución. Cada llamada cuesta muy poco, así que el descuadre será pequeño.
- 🧪 **Cómo lo pruebas tú:** no se puede a mano: depende de que una llamada se atasque.
- 🤖 **Prueba automática:** una prueba temporal ya borrada cortó una llamada y comprobó que no se apuntaba nada. Lo de la tabla ya se ve en `test_the_table_has_a_column_for_each_model`: Haiku falla una de dos y sale a mitad de precio. **Sin confirmar:** si OpenRouter cobra una llamada cortada.
- 🔧 **Estado:** arreglado en parte. La pantalla avisa de que «Como mucho» no cuenta las repeticiones, y la tabla, de que el coste no cuenta las peticiones sin respuesta. Lo que no tiene arreglo: de una llamada cortada OpenRouter no dice el precio, así que sigue sin apuntarse en el límite del mes.

### #4 · 🟡 LOW · Una evaluación hecha fuera del programa rompe las dos comparaciones

**Qué pasa:** si se lanza una evaluación desde la web de LangSmith con estas peticiones, no lleva el modelo apuntado, y los dos comandos terminan con un `KeyError`.

- 📍 **Dónde:** `server/src/detective_on_trial/evaluation/experiment.py:251`
- ⚠️ **Por qué importa:** una sola evaluación ajena impide ver todas las demás.
- 🧪 **Cómo lo pruebas tú:** no conviene a mano: crea datos en LangSmith.
- 🤖 **Prueba automática:** se reprodujo con una prueba temporal ya borrada: un proyecto de `FakeExperiments` con `metadata={}`.
- 🔧 **Estado:** arreglado. Las evaluaciones que no lanzó `evaluate-model` se ignoran.

### #5 · 🟡 LOW · El aviso manda borrar la carpeta que no es

**Qué pasa:** ahora hay dos carpetas de búsqueda, pero el error siempre dice que borres `qdrant_data`, aunque la vacía sea `qdrant_data_evaluation`.

- 📍 **Dónde:** `server/src/detective_on_trial/services/archive_search.py:52`
- ⚠️ **Por qué importa:** sigues el consejo y el error no se va.
- 🧪 **Cómo lo pruebas tú:** no se puede a mano sin estropear la carpeta.
- 🤖 **Prueba automática:** se reprodujo con una prueba temporal ya borrada: una sesión inventada que devuelve una respuesta vacía.
- 🔧 **Estado:** arreglado. El aviso nombra las dos carpetas y dice cuándo es cada una.

### #6 · 🟡 LOW · Trozos repetidos

**Qué pasa:** el aviso de fallo de la base de datos está copiado en dos comandos, y el de LangSmith está casi repetido. La nota y su color se calculan por separado en dos tablas.

- 📍 **Dónde:** `server/src/detective_on_trial/terminal.py:261` (igual que en la 165) y `:271` (casi igual que en la 329); `evaluation/result_tables.py:175` y `:245`
- ⚠️ **Por qué importa:** si se cambia uno, el otro se queda atrás.
- 🧪 **Cómo lo pruebas tú:** no se ve fallar: es orden del código.
- 🤖 **Prueba automática:** no disponible, por lo mismo.
- 🔧 **Estado:** arreglado. Un solo aviso para la base de datos, otro para LangSmith, y una sola función para la nota y su color.

### #7 · 🟡 LOW · Los documentos se contradicen sobre lo ya decidido

**Qué pasa:** unas partes dicen que el modelo ya está elegido, y otras, que falta medirlo.

- 📍 **Dónde:** `docs/piloto-1/ARCHITECTURE.md:300` («pendiente de medir») y `:318` («se mide en H5»); `docs/piloto-1/SPEC.md:249` (aún dice `low`); `docs/piloto-1/BACKLOG.md:60` (4 modelos de búsqueda, y en el código hay 3)
- ⚠️ **Por qué importa:** quien lea solo una parte creerá que H5 no ha decidido nada.
- 🧪 **Cómo lo pruebas tú:** compara esas líneas con la tabla de modelos de `ARCHITECTURE.md` y con «Qué modelo se usa para jugar», en `SPEC.md`.
- 🤖 **Prueba automática:** no disponible: son textos.
- 🔧 **Estado:** arreglado en los cuatro sitios.

## 2️⃣ Confianza

- ✅ **Verificados:** #1 (la petición que sale y lo que dice la librería), #2, #4 y #5, ejecutándolos; #3, una parte ejecutándola y el resto leyendo; #6 y #7, leyendo.
- ❓ **Sospechas sin confirmar:** en el #3, si OpenRouter cobra las llamadas cortadas. Se confirma mirando su registro de actividad tras un corte.
- 🗑️ **Descartado:**
    - Que la detective vea la solución al evaluar: solo recibe la petición (P1).
    - Que la llamada de prueba gaste antes de confirmar: lo dice la SPEC, y antes se mira el límite.
    - Que un cambio en las soluciones no llegue a LangSmith: es cierto, pero `BACKLOG.md` dice que ya no se tocan.
    - Que salgan claves en los errores: los de LangSmith y la base de datos solo enseñan el tipo o el motivo.

**Comprobaciones:** 242 pruebas pasan, y `ruff` y `pyright` no dan errores, antes y después de poner los comentarios.

## 3️⃣ No revisado

- El comportamiento de LangSmith y OpenRouter reales: no se llamó a ninguno.
- Lanzar `compare-searches` durante una evaluación. Las dos usan la misma carpeta, y la primera la borra para cambiar de modelo.
- Los costes medidos que da el README, `server/uv.lock` y la imagen de la tabla.
- Los ficheros que el encargo pidió no abrir.

## Ficheros abiertos

Ficheros abiertos:

- **Skill `review-and-qa`:** `SKILL.md`, `references/code-review.md`, `references/analysis-checklist.md`, `references/scope-and-quality-bar.md`, `references/comment-format.md`, `assets/review-comment.template.md`, `assets/summary-report.template.md`.
- **Documentos:** `CLAUDE.md`, `docs/proyecto/CONSTITUTION.md`, `docs/piloto-1/SPEC.md`, `docs/piloto-1/review/h4-revision-codigo.md` (solo el principio, por el formato), `server/README.md`. Solo su diff o líneas sueltas: `README.md`, `README_EN.md`, `docs/piloto-1/ARCHITECTURE.md`, `docs/piloto-1/BACKLOG.md`, `docs/caso-01/CASO-Y-JUEGO.md`, `.gitignore`, `.env.example`, `server/pyproject.toml`.
- **Código, en `server/src/detective_on_trial/`:** `terminal.py`, `settings.py`, `agent/graph.py`, `agent/context.py`, `agent/tools.py`, `case/scoring.py`, `case/solutions.py`, `evaluation/experiment.py`, `evaluation/result_tables.py`, `evaluation/search_comparison.py`, `services/archive_search.py`, `services/database.py`, `services/model_client.py`, `services/spending_tracker.py`.
- **Pruebas, en `server/tests/`:** `fake_experiments.py`, `fake_langsmith.py`, `test_agent_never_sees_the_solution.py`, `test_evaluate_model.py`, `test_experiment.py`, `test_model_comparison.py`; solo su diff: `test_archive_search.py`, `test_model_client.py`, `test_show_decision.py`; solo los nombres de sus pruebas: `test_scoring.py`.
- **Librería langsmith instalada, por partes:** `client.py`, `schemas.py`, `utils.py`, `_exceptions.py`, `_query_streaming.py`, `_version.py`, `resources/runs/runs.py`, `types/run.py`, `evaluation/_arunner.py`.
