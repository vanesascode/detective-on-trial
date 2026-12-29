# Revisión crítica: H3, «Sus herramientas»

Fecha: 2026-12-28 · Historia: H3, «Sus herramientas» (incidencia #3) · Diff: rama `h3-her-tools`, commit `18a0fda` más cambios sin commit · Contestada por: agente juez nuevo, Claude Opus 5.6 · Revisión de código: ver su informe, `h3-revision-codigo.md`

**Resumen:** los cuatro criterios se cumplen. Hay 3 problemas, y ninguno impide usar los comandos hoy. El que más conviene arreglar antes de H4 es el primero de la pregunta 4: si la base de datos de búsqueda pierde los datos, la búsqueda devuelve 0 datos sin avisar.

| Criterio | ¿Se cumple? | Evidencia |
|---|---|---|
| R12: cada búsqueda devuelve 5 datos | Sí, con la base de datos sana | `test_every_search_finds_five_facts` pasa. Mis 23 búsquedas, también una vacía y una de 20.000 letras, dieron 5. Excepción: el primer problema de la pregunta 4 |
| Marta: 67 horas, con sus pasos | Sí | `uv run show-hours detention --banned-poison --hours-in-station 5` ➜ `48`, `24`, `-5`, `Total: 67 horas`. Detalle: sale `24`, sin el `+` del ejemplo del plan |
| Se encuentra el dato que decide cada petición (`needs`) | Sí, buscando por el nombre que figura en `needs` | `test_finds_the_fact_that_decides_a_request` pasa con los 9 datos distintos, que cubren 10 peticiones. Con otras palabras no siempre sale: pregunta 7 |
| La usuaria puede buscar y calcular desde la terminal | Sí | Ejecuté `show-hours` y `show-search`. «El Cormorán» da el barco vivienda en el puesto 1. «pizza» da 5 datos que no vienen a cuento, como está previsto |

**Comprobaciones:**

- `ruff check`, `ruff format --check` y `pyright`: sin errores.
- `pytest`: 100 pasan y 2 dan error. Son la de `test_database.py` y una de `test_health.py`. Necesitan la base de datos, y en esta copia no hay `.env`: es lo esperado.

## 1️⃣ Las 7 preguntas

### 1. ¿Sigue los patrones del repo y las normas de código limpio?

- **Imité** (deducido del código, no lo construí yo):
  - `server/src/detective_on_trial/case_reader.py` · un fichero lee los datos, comprueba su forma y los entrega con tipos. `load_archive` (línea 60) hace lo mismo que `load_requests` (línea 56).
  - `show_request`, en `terminal.py:11` · cada comando es una función corta que lee lo escrito, llama a otra función y enseña el resultado.
- **Patrón nuevo (y por qué):** arrancar un programa aparte y hablar con él por MCP, una forma común de conectar herramientas (`archive_search.py:49`). Hace falta por el ADR-002. `open_archive` lo abre y lo cierra solo, y permite hacer muchas búsquedas con un solo arranque.

### 2. ¿Cambió más de lo pedido?

- `server/src/detective_on_trial/hours_calculator.py` · nuevo · calcula las horas y guarda los pasos.
- `server/src/detective_on_trial/archive_search.py` · nuevo · prepara la base de datos de búsqueda y busca.
- `server/src/detective_on_trial/terminal.py` · modificado · añade `show-hours` y `show-search`.
- `server/src/detective_on_trial/case_reader.py` · modificado · lee el archivo municipal y da nombre a los tipos de orden.
- `server/src/detective_on_trial/solutions.py` · modificado · lee también horas, cuenta y `needs`.
- `server/tests/test_hours_calculator.py` y `test_archive_search.py` · nuevos · pruebas de las dos herramientas.
- `server/pyproject.toml` y `.gitignore` · modificados · la librería, los dos comandos y la carpeta que no se sube.
- `README.md` · modificado · cómo usar los comandos y qué mirar si fallan.
- `docs/` · modificados `ARCHITECTURE.md`, `BACKLOG.md`, `SPEC.md`, `PLAN-ACTUAL.md`, `ADR-002`, `DECISIONES.md`, `ROADMAP.md` y `CASO-Y-JUEGO.md`; nuevo `ADR-007` · recogen lo construido y lo decidido.
- **Fuera de lo pedido:** nada sin explicar. Vehículos, menores y el ADR-007 no estaban en los criterios, pero constan como decisiones de la usuaria en `DECISIONES.md` (2026-12-27 y 2026-12-28).
- **Duplicados o lógica mezclada:** ninguno.

### 3. ¿Qué alternativas descartó y por qué?

- Buscar por palabras con una función propia → se eligió Qdrant, que busca por significado, para practicar esa técnica (ADR-002).
- Dar el archivo entero al modelo → no se aprendería a buscar (ADR-002).
- Un buscador inventado en GitHub → podría salir en verde con la búsqueda rota (`DECISIONES.md`, 2026-12-27).
- Comparar ya los modelos de búsqueda → se deja para H5, con las búsquedas reales de la detective (ADR-007).
- Modelos de pago, como los de OpenAI → este servidor de Qdrant solo admite los que funcionan en local (ADR-007).

### 4. ¿Hay casos límite probados?

- **Entrada vacía:**
  - Buscar `""` o espacios ➜ 5 datos cualesquiera, sin error.
  - `show-hours search` ➜ «Para entrar en un sitio, hay que decir si vive alguien en él».
- **Datos raros en la calculadora:**
  - `--hours-in-station -3` ➜ «no pueden ser negativas».
  - `--hours-in-station 5.5` ➜ `invalid int value: '5.5'`.
  - `--hours-in-station 48` ➜ «Ya lleva en comisaría todas las horas que puede durar la detención».
- **Carga cortada a mitad:** la corté tras 12 de los 30 datos ➜ no quedó la marca de «completa», y la segunda vez empezó de cero y dio 5 datos. Bien.
- **Falta un programa:** sin `uvx`, que es quien arranca el buscador ➜ «No se ha podido buscar… Error exacto: FileNotFoundError». Bien.
- **Fallo de red o timeout:** no lo probé cortando internet. El límite de espera es de 5 minutos (`archive_search.py:19`).
- **Permisos insuficientes:** no aplica: no hay usuarios ni permisos.

⚠️ **Problema: si la base de datos pierde los datos, la búsqueda devuelve 0 y no avisa** (`archive_search.py:29-31` y `39`). El programa solo mira si existe la marca `stored_version.txt`, no si los datos siguen ahí. Tampoco comprueba que la respuesta traiga datos. Es poco probable, pero en H4 la detective creería que el archivo no dice nada.
🧪 Cómo verlo: haz una búsqueda, borra solo la carpeta `server/qdrant_data/collection` y repite `uv run show-search "El Cormorán"`. No sale ningún dato ni ningún aviso, y el comando termina como si todo fuera bien (`salida=0`). Se arregla a mano borrando `server/qdrant_data` entera.
**Resuelto (2026-12-28):** una respuesta vacía da un error que dice qué carpeta borrar. Hay prueba, con el Qdrant de verdad.

⚠️ **Problema: falta una prueba para la marca de «completa»** (`tests/test_archive_search.py:54-61`). El código está bien: escribe la marca al final. Pero la prueba de la carga cortada solo usa una carpeta sin marca. Si alguien moviera la marca al principio, una carga a medias pasaría por buena y ninguna prueba lo diría.
🧪 Cómo verlo: en `_store_facts`, crea la carpeta y escribe la marca antes de guardar los datos. Lo hice en una copia ➜ `15 passed`. Tendría que fallar alguna.
**Resuelto (2026-12-28):** prueba nueva, que corta la carga y comprueba que se empieza otra vez. Falla si la marca se escribe antes.

Las demás pruebas sí vigilan. Metí otros 5 fallos a propósito y todos se detectaron: 4 resultados en lugar de 5, sumar el veneno a un menor, aceptar 0 horas, 24 horas para un vehículo y restar 5 horas como máximo.

### 5. ¿Es lo más simple?

- Sí: 60 líneas la calculadora y 78 la búsqueda. Para dejarlo en la mitad sobrarían los vehículos y los menores, que pidió la usuaria, y la marca que evita guardar los datos en cada búsqueda. Yo no quitaría ninguno.

### 6. ¿Cumple las reglas de seguridad y errores?

- **Zonas sensibles:**
  - `archive_search.py:41-42` · borra una carpeta entera. Es siempre `server/qdrant_data`: nada de lo que escribe la usuaria cambia esa ruta.
  - `archive_search.py:49-70` · arranca un programa descargado de internet, con la versión fijada (0.8.1). Para buscar lo abre en modo de solo lectura.
  - `solutions.py:18` · lee la solución. La calculadora y la búsqueda no la usan, y la prueba que vigila el código de `agent` sigue pasando.
- **Dónde se valida y limpia lo que viene de fuera:** opciones de la terminal, `terminal.py:22-35`. Horas, `hours_calculator.py:32`, `40` y `48`. Forma de `archive.json`, `case_reader.py:61`. Error que devuelve Qdrant, `archive_search.py:76`.
- **Secretos del flujo y cómo se comprobó que no salen en registros, errores ni interfaz:** no usa ninguno. Los dos comandos funcionaron sin `.env`. Además, la librería solo pasa al buscador una lista corta de variables del ordenador y las 7 de `archive_search.py:57-65`. Lo vi en su código: no le llegan las claves.

⚠️ **Problema: «Error exacto» a veces no dice la causa** (`terminal.py:58-64`, y la fila «No se ha podido buscar» del `README.md`). Cuando el buscador se cierra al arrancar, tras esas palabras sale `McpError('Connection closed')`, que significa «conexión cerrada». La causa real sale más arriba, al final de un bloque largo en inglés. La prueba no lo ve porque usa otro error, `FileNotFoundError`.
🧪 Cómo verlo: con la carpeta de datos abierta en otro programa, lanza `show-search`. La causa, `already accessed by another instance of Qdrant client`, queda encima de «No se ha podido buscar». Con un modelo de búsqueda que no existe pasa lo mismo, y la frase apunta a internet o a otro programa, que no es la causa.
**Resuelto (2026-12-28):** pone «Error recibido» y dice que la causa está más arriba, también en `README.md`.

### 7. ¿Dónde falla y qué suposiciones oculta?

- **Buscar con otras palabras no siempre encuentra el dato.** Hice 17 búsquedas escritas por mí, casi todas distintas de las de las pruebas. En 14 salió el dato que yo esperaba y en 3 no:
  - «productos con velarina» encuentra Rojo Carey, pero no Sal de Orín, que es la que decide la petición 5.
  - «¿salió el barco a Cabo Sereno el lunes?» no encuentra el dato del Alcotán de esa noche.
  - «coartada de Marta» tampoco lo encuentra. Es una búsqueda vaga: el archivo no usa esas palabras.

  No es un fallo de esta historia: el ADR-007 ya prevé medirlo en H5. Son pocas búsquedas, así que no sirven para dar una nota.
- **La calculadora no avisa de datos que se contradicen.** `search --vehicle --someone-lives-there` da 12 horas y no dice nada de que allí vive alguien. Según REG-17, un barco o una caravana no son vehículos. Si la detective marca mal «vehículo», saldrán 12 en lugar de 24 o 48. También ignora datos que no tocan, como el veneno al leer documentos.
- **Un solo programa por carpeta.** Si se abren dos a la vez, el segundo falla con un mensaje y el primero sigue bien. Lo probé en Windows, también durante la primera carga y con el archivo cambiado. En Linux no lo he probado.
- **`archive.json` mal escrito:** `show-search` enseña un error largo de Python, sin la frase en español. La causa se lee al final: `Invalid JSON`.
- **Cambiar la versión del buscador** no vuelve a guardar los datos: la marca solo depende del modelo y de los textos (`archive_search.py:36`).
- **Tiempo:** la primera carga tardó unos 15 segundos, con el buscador y el modelo ya descargados. Con el buscador abierto, cada búsqueda tarda menos de 0,1 segundos. Casi toda la espera de `show-search` es arrancarlo.
- **GitHub:** no he podido ver si allí funciona la descarga. Se sabrá con la PR.

**Revisión de código:** ver su informe, `h3-revision-codigo.md`.

## 2️⃣ Antes de fusionar (para ti, 3 minutos)

1. Lee solo: `Step` y `OrderHours` (`hours_calculator.py:6-13`), el contrato de `calculate_hours` (`ARCHITECTURE.md`, sección 6), las dos pruebas nuevas y las zonas sensibles de la pregunta 6.
2. Ejecuta `uv run pytest -v tests/test_hours_calculator.py` y provoca el primer problema de la pregunta 4: borra solo `server/qdrant_data/collection` y busca. Después borra `server/qdrant_data` entera, y se creará sola otra vez.
3. Si el agente no explica por qué escribió algo, se borra y se pide más simple.
