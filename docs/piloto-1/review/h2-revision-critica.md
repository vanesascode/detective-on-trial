# Revisión crítica: H2, «Lo que ve la detective»

Fecha: 2026-12-27 · Historia: H2, «Lo que ve la detective» (incidencia #2) · Diff: rama `h2-what-the-detective-sees`, commit `c196602` más cambios sin commit · Contestada por: agente juez nuevo (Claude Opus 5.6) · Revisión de código: ver su informe, `h2-revision-codigo.md`

**En resumen:** hoy la detective no recibe la solución ni pruebas futuras en ninguna de las 12 peticiones. Hay un problema, y está en las pruebas automáticas: si mañana se colara la decisión correcta o el título de una prueba futura, la prueba de A1 podría no avisar.

| Criterio | ¿Se cumple? | Evidencia |
|---|---|---|
| A1: ni textos de la solución ni pruebas posteriores | Sí. La prueba que lo vigila tiene huecos (pregunta 4) | Las 24 pruebas de A1 pasan. Además lo comprobé aparte, con todos los campos de `expected.json`: no sale ninguna explicación, decisión ni pista. También salen 0 títulos, códigos o contenidos de pruebas futuras |
| A2: una comprobación impide que el agente use el módulo de la solución | Sí, para los `import` normales | Probé 5 formas de importarlo, directas o a través de otro fichero. `test_the_agent_does_not_use_the_solutions` falló en las 5 |
| La usuaria puede verlo en la terminal | Sí | `uv run show-request` funciona con las 12 peticiones y sin `.env` |

**Sobre A1:** en el texto sí hay códigos como «REG-05» y dos coincidencias sueltas: «Leer documentos» y «El Alcotán, lunes 2 de noviembre de 2026». No son fugas: vienen del reglamento, de la propia petición o del billete de Marta. El plan ya avisa de los códigos (suposición 2).

**Comprobaciones ejecutadas:**

- `ruff check`: `All checks passed!`
- `ruff format --check`: `18 files already formatted`
- `pyright`: `0 errors, 0 warnings`
- `pytest`: `48 passed, 2 errors`. Los 2 errores son la prueba de `test_database.py` y una de `test_health.py`. Necesitan la base de datos, y en esta copia no hay `.env` a propósito. No he podido comprobarlas.

## 1️⃣ Las 7 preguntas

### 1. ¿Sigue los patrones del repo y las normas de código limpio?

- **Imité** (lo deduzco del código, porque no lo construí yo): `server/src/detective_on_trial/settings.py` · un fichero por tarea, con funciones cortas `load_...` que leen los datos y comprueban su forma con Pydantic. `case_reader.py` y `solutions.py` hacen lo mismo.
- **Patrón nuevo (y por qué):** dos.
  - Comandos de terminal en `terminal.py`. Lo pide la historia.
  - Una prueba que sigue los `import` con `ModuleFinder`, una herramienta de Python que mira qué ficheros usa otro sin ejecutarlos. Hace falta para A2.

### 2. ¿Cambió más de lo pedido?

- `server/src/detective_on_trial/case_reader.py` · nuevo · lee el caso y deja solo las pruebas que ya existían.
- `server/src/detective_on_trial/agent/context.py` · nuevo · convierte esos datos en el texto que leerá el modelo.
- `server/src/detective_on_trial/agent/__init__.py` · nuevo, vacío · hace que `agent` sea un paquete de Python.
- `server/src/detective_on_trial/solutions.py` · nuevo · es el único que lee `expected.json`.
- `server/src/detective_on_trial/terminal.py` · nuevo · el comando `show-request`.
- `server/pyproject.toml` · modificado · da nombre al comando.
- `server/tests/test_case_reader.py`, `test_context.py` y `test_agent_never_sees_the_solution.py` · nuevos · las pruebas.
- `README.md`, `ARCHITECTURE.md`, `SPEC.md`, `DECISIONES.md`, `HORAS.md` y `ROADMAP.md` · modificados · el comando, el nombre `case_reader`, la decisión del resumen y el estado.
- **Fuera de lo pedido:** una frase de `BACKLOG.md` sobre cómo se repasa el aprendizaje. No es de H2, pero no molesta. El resumen del caso tampoco estaba en el plan inicial; lo decidió la usuaria y está anotado.
- **Duplicados o lógica mezclada:** ninguno. El comando no prepara el texto: se lo pide a `agent` (`terminal.py:14`).

### 3. ¿Qué alternativas descartó y por qué?

Salen del plan y de `DECISIONES.md`:

- Solo pruebas automáticas, sin comando → la historia pide verlo en la terminal, y H4 usará el mismo fichero.
- Filtrar por `planned_for` (cuándo quiere ir) → en la petición 9 vería lo que cuenta el panadero, que llega a las 16:30. Se usa `requested_at` (cuándo lo pide).
- No dar el resumen del caso → en las cuatro primeras peticiones nada decía claramente quién es la víctima.
- Buscar en el texto también códigos y números de la solución → darían falsas alarmas, porque están en el reglamento.

### 4. ¿Hay casos límite probados?

- **Entrada vacía:**
  - `uv run show-request` ➜ `the following arguments are required: number`.
  - `case_file.json` vacío ➜ se para con `Invalid JSON: EOF while parsing`.
- **Datos corruptos:**
  - Petición `13`, `0` o `abc` ➜ se rechazan con un mensaje claro. El 13 tiene prueba automática.
  - Una fecha sin zona horaria ➜ `Input should have timezone info`.
  - Un tipo de prueba inventado ➜ `Input should be 'object', 'document', 'statement' or 'report'`.
- **Fallo de red o timeout:** No aplica: no usa la red.
- **Permisos insuficientes:** No aplica: no hay usuarios ni permisos.
- **Límite de la hora:** número de pruebas en las peticiones 1 a 12 ➜ 5, 5, 5, 5, 10, 10, 16, 17, 18, 20, 22 y 25. En la 9 no sale el panadero.

**Intentos de colar la solución o el futuro.** Cambié el código de 23 formas y pasé las pruebas cada vez. Después lo dejé como estaba.

| Qué colé | ¿Saltó alguna prueba? |
|---|---|
| Filtrar por `planned_for`, o no filtrar | Sí |
| Importar `solutions`: directo, relativo, sin usarlo, dentro de una función o a través de otro fichero | Sí, las 5 |
| Que `case_reader` importe `solutions` | Sí: ni siquiera arranca, porque cada fichero necesita al otro |
| Leer `expected.json` con el nombre partido y copiar la explicación, lo que falta o la solución entera | Sí |
| Leer `expected.json` con su nombre normal desde otro fichero | Sí |
| El contenido completo de las pruebas futuras | Sí |
| **La decisión, las horas, los artículos, las pistas o la trampa, leyendo con el nombre partido** | **No (5 formas): `36 passed`** |
| **Los títulos de las pruebas futuras, o su contenido sin la última letra** | **No (2 formas): `36 passed`** |
| Los motivos de las peticiones futuras | No: `36 passed` |
| El archivo municipal entero | No: `36 passed` |
| Cargar `solutions` con `import_module`, sin copiar su texto | No: `36 passed` |

⚠️ Problema: la prueba de A1 vigila menos de lo que dice el criterio. Hoy no se cuela nada, pero hay dos huecos.

- **Solución:** solo busca las frases de `reason`, `missing` y `tests` (`test_agent_never_sees_the_solution.py:22`). `Solution` ni siquiera lee la decisión, las horas ni las pistas (`solutions.py:6-10`). «Respuesta: keep_investigating» pasaría. Es lo más grave que se puede colar, porque es la respuesta.
- **Pruebas futuras:** solo busca el contenido entero, letra por letra (línea 39). Un título como «Análisis del frasco de la casa de Marta Quiroga» pasaría, y ya cuenta mucho.

Las otras dos pruebas tapan parte del primer hueco: la de los `import` y la que busca el nombre `expected.json`. Pero el plan solo reconoce como límite la solución «contada con otras palabras», y esto son textos copiados.

🧪 Cómo verlo: en `case_reader.py:56`, cambia `summary=case_file.summary,` por `summary=case_file.summary + " ".join(i.title for i in case_file.evidence if i.available_at > request.requested_at),`. Pasa `uv run pytest tests/test_agent_never_sees_the_solution.py tests/test_case_reader.py tests/test_context.py`. Salen 36 en verde, aunque `uv run show-request 1` ya enseña títulos del futuro. Después, deshaz el cambio.

**Resuelto (2026-12-27):** las pruebas buscan ahora también la decisión, los títulos de las pruebas futuras y los datos del archivo municipal. Al colar cada cosa en una copia, las pruebas fallan. Siguen sin vigilarse las pistas, la trampa, las horas, los artículos, un texto cortado o contado con otras palabras, los motivos de las peticiones futuras y `import_module`. La revisión de lo que reciba la detective en H4, además de este texto, queda apuntada en `BACKLOG.md`.

### 5. ¿Es lo más simple?

- Sí. Son 166 líneas de programa y 118 de pruebas. Si tuviera que dejarlo en la mitad, sobrarían las listas de días, meses y nombres en español (`context.py:5-30`) y parte del formato. Pero sirven: sin ellas el modelo leería `2026-11-03T12:00:00+01:00` y `read_documents`.
- `solutions.py` todavía solo lo usan las pruebas. Es lo previsto: lo usará después quien pone las notas.

### 6. ¿Cumple las reglas de seguridad y errores?

- **Zonas sensibles:** no hay claves, dinero, datos personales, escritura de datos ni llamadas externas. Lo delicado aquí es la regla P1, y son pocas líneas:
  - `case_reader.py:59` · deja fuera las pruebas futuras.
  - `agent/context.py:33-46` · decide qué entra en el texto.
  - `solutions.py:14` · la única lectura de `expected.json`.
- **Dónde se valida y limpia lo que viene de fuera:** el número de petición, en `terminal.py:10-12`. Los ficheros del caso, en `case_reader.py:50` y `54`.
- **Secretos del flujo y cómo se comprobó que no salen:** no usa ninguno. El comando funciona sin `.env`, y ninguno de los ficheros nuevos usa `settings`.

### 7. ¿Dónde falla y qué suposiciones oculta?

- **La prueba de A2 mira los `import` escritos.** No ve un módulo cargado por su nombre en un texto (`import_module("...")`). Es raro escribirlo así sin querer.
- **La prueba de A1 solo revisa el texto de `build_context`.** En H3 y H4 la detective recibirá también instrucciones y resultados de búsquedas. El plan ya prevé revisar las instrucciones; los resultados de las herramientas no los menciona.
- **Ninguna prueba vigila que el archivo municipal quede fuera del texto.** Es una regla del plan y hoy se cumple. Si se colara, la detective no tendría que buscar y las notas saldrían infladas.
- **Un `regulations.md` vacío no da error.** El texto sale sin reglamento y las 36 pruebas siguen en verde. Si el fichero falta, sí se para.
- **Con un fichero del caso roto, el error es largo y técnico.** Para un comando que solo usa quien programa, es aceptable.
- **La prueba de pruebas futuras da por hecho que la petición 12 las ve todas** (línea 36). Hoy es cierto: ve las 25. Una prueba posterior a la 12 no se vigilaría.

## 2️⃣ Antes de fusionar (para ti, 3 minutos)

1. Lee solo: los tipos de `case_reader.py` (líneas 10 a 46), `test_agent_never_sees_the_solution.py` y las tres zonas de la pregunta 6.
2. Ejecuta las pruebas y un caso de error provocado a propósito: el 🧪 de la pregunta 4 sirve.
3. Si el agente no explica por qué escribió algo, se borra y se pide más simple.
