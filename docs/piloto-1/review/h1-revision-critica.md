# Revisión crítica: H1, «Todo encaja»

Fecha: 2026-12-25 · Historia: H1, «Todo encaja» · Diff: rama `h1-walking-skeleton`, commit `eb5f8a3`, contra `origin/main` · Contestada por: agente juez nuevo (Claude Opus 5.6) · Revisión de código: hecha, 6 hallazgos, en `h1-revision-codigo.md`

> La contesta un agente juez nuevo, no quien construyó. Describe el código del commit indicado. Los hallazgos de la revisión de código no se copian aquí: están en su informe.

**Resultado:** un problema pequeño, en la pregunta 7. Las pruebas y comprobaciones pasan en este ordenador. En GitHub no se han ejecutado todavía.

| Criterio | ¿Se cumple? | Evidencia |
|---|---|---|
| 1. La página dice si hay conexión | Sí, salvo el caso raro de la pregunta 7 | En el navegador, con la base de datos real: «Base de datos: conectada». Con una dirección donde no contesta nadie: «Base de datos: sin conexión», y qué mirar |
| 2. Si falta una variable, no arranca y dice cuál | Sí | Arranqué el servidor con cada clave vacía: «Falta DATABASE_URL en .env. Mira .env.example.», y lo mismo con las otras dos. Siempre termina con código 1 (error) |
| 3. Las pruebas corren en cada PR, sin claves y sin gastar | Sin confirmar hasta que haya PR | Ver debajo |

**Criterio 3, lo que se puede comprobar leyendo `.github/workflows/check.yml`:**

- Se lanza en cada PR (línea 4) y ejecuta las pruebas del servidor y de la página.
- Las claves son inventadas (líneas 28 a 30) y la base de datos es un Postgres temporal (línea 20). No usa secretos de GitHub, y ninguna prueba llama a un modelo ni a LangSmith.
- Las tres acciones de GitHub que usa existen en la versión escrita (consultado en GitHub), y `package-lock.json` incluye las piezas de Vite para Linux.
- Ejecuté aquí el guion de `estado-del-proceso.yml` con los commits de la rama ➜ «El roadmap refleja el hito.»

**Lo que no se puede comprobar:** que salga en verde en GitHub, donde el sistema es Linux y la base de datos es otra. Tampoco sé cuántos minutos gratuitos de GitHub Actions quedan en la cuenta.

## 1️⃣ Las 7 preguntas

### 1. ¿Sigue los patrones del repo y las normas de código limpio?

- **Parecido a:** `experiments/4-agent_langgraph_checkpoints/database.py`, del playbook · se abre la conexión con `with`, que la cierra sola, y todo va en un esquema propio (una carpeta aparte dentro de la base de datos). Este repositorio no tenía código que imitar.
- **Sigue la arquitectura:** `gameApi.ts` es la única puerta de la página al servidor (`ARCHITECTURE.md`, sección 3). Colores y letras coinciden con `BRAND.md`, sección 2, comprobado en el navegador.
- **Patrón nuevo:** `create_app` recibe la dirección de la base de datos desde fuera (`api.py:16`). Así las pruebas le dan una dirección falsa o el esquema de pruebas.
- **Detalle, no es un fallo:** la terminal dice «Mira» (`settings.py:27`) y la página, «Mire» (`api.py:9`). El primer texto es el que aprobó el plan.

### 2. ¿Cambió más de lo pedido?

Todos los ficheros son nuevos, salvo los documentos que ya existían.

- `server/src/detective_on_trial/settings.py` · lee las tres claves y dice cuál falta
- `server/src/detective_on_trial/main.py` · arranca el servidor, o se para si falta una clave
- `server/src/detective_on_trial/database.py` · abre la conexión y crea el esquema
- `server/src/detective_on_trial/api.py` · contesta a `/api/health`
- `server/tests/` · 13 pruebas
- `web/src/App.vue`, `gameApi.ts`, `main.ts`, `style.css` · la página, su pregunta al servidor, el arranque y el aspecto
- `web/src/App.test.ts` · 4 pruebas
- `.github/workflows/` · `check.yml` pasa las comprobaciones; `estado-del-proceso.yml` vigila que el roadmap esté al día
- `.env.example`, `.gitattributes`, `README.md` y los ficheros de configuración de `server/` y `web/`
- `CLAUDE.md` y `docs/` · estado, decisiones, horas, la ruta nueva y aprendizaje

**Fuera de lo pedido:** no está en el plan el cambio de cómo se escriben los ficheros de aprendizaje (`CLAUDE.md`, `docs/aprendizaje/` y `BACKLOG.md`). Está anotado como decisión de la usuaria en `DECISIONES.md`, el 2026-12-25. · **Duplicados o lógica mezclada:** ninguno.

**Tamaño:** `server/`, `web/` y `.github/` suman 596 líneas, sin los ficheros que generan las herramientas. El plan decía que avisaría si pasaba de 400. En su registro no consta ese aviso; no lo sé.

### 3. ¿Qué alternativas descartó y por qué?

Salen de `PLAN-ACTUAL.md` y `DECISIONES.md`:

- Un script para arrancar los dos programas a la vez → no existiría en producción y es otro fichero que estudiar.
- Un script propio para las comprobaciones → por lo mismo: GitHub ejecuta los comandos directamente.
- Un contenedor de Docker → la usuaria lo descartó por ahora; no sé el motivo.
- `httpx` para las pruebas → FastAPI avisa de que ya no es la recomendada, y se usa `httpx2`.

### 4. ¿Hay casos límite probados?

Resultado de las comprobaciones:

```
server:  pytest 13 passed · ruff check: All checks passed! · ruff format: 10 files already formatted · pyright: 0 errors
web:     npm test 4 passed · lint sin avisos · format:check correcto · build correcto
```

- **Entrada vacía:** `test_an_empty_variable_counts_as_missing` ➜ PASSED con las tres claves. Con las tres vacías a la vez, el servidor dice «Faltan OPENROUTER_API_KEY, LANGSMITH_API_KEY, DATABASE_URL en .env».
- **Datos corruptos:** pruebas `wrong port` y `not an address` ➜ PASSED. También probé contraseñas con `@`, `/`, `#` y `%` ➜ 503 y qué mirar. Falla con dos puntos seguidos: pregunta 7.
- **Fallo de red o timeout:** prueba `nobody answers` ➜ PASSED. Con un ordenador que nunca contesta ➜ 503 a los 5,0 segundos. Con el servidor apagado, la página dice «sin comprobar» y «El servidor no contesta».
- **Permisos insuficientes:** no hay prueba. Simulé ese error ➜ 503, con el mismo texto sobre la pausa y la dirección, que en ese caso no ayudaría. Con el usuario normal de Supabase no debería pasar.

### 5. ¿Es lo más simple?

- El código del servidor son 95 líneas y se lee de arriba abajo. A la mitad no se puede dejar sin perder un criterio o la protección de la contraseña.
- Si hubiera que recortar: en `gameApi.ts`, el mismo resultado `server-down` se devuelve en dos sitios (líneas 15 y 17).

### 6. ¿Cumple las reglas de seguridad y errores?

- **Zonas sensibles:**
    - `settings.py:16-18` · guarda las claves como `SecretStr`, un tipo que se enseña como asteriscos si alguien lo imprime
    - `main.py:18` · el único sitio del programa donde se saca el valor real de una clave
    - `database.py:13-20` · llama a Supabase y crea el esquema, lo único que escribe el programa
    - `api.py:23-26` · decide qué se cuenta de un error
    - `conftest.py:16-19` · borra un esquema entero, pero solo el de pruebas, `detective_on_trial_test`
- **Sin autenticación, a propósito:** el servidor solo escucha en `127.0.0.1` (`main.py:8`), así que no se entra desde otro ordenador. Es lo que dice `ARCHITECTURE.md`, sección 6.
- **Dónde se valida lo que viene de fuera:** las claves, en `settings.py:21-27`. La página no envía ningún dato.
- **Secretos, y cómo se comprobó:** `.env` está en `.gitignore` y no aparece en la historia de git. Probé 12 direcciones mal escritas o sin respuesta que llevaban una contraseña inventada ➜ no salió en ninguna respuesta, registro ni error. Las pruebas del proyecto también lo comprueban.

### 7. ¿Dónde falla y qué suposiciones oculta?

- **⚠️ Problema (pequeño):** si en `DATABASE_URL` el nombre del servidor lleva dos puntos seguidos, o un trozo de más de 63 letras, la página no dice que falla la base de datos. Dice «sin comprobar» y «El servidor no contesta», aunque el servidor sí contesta, con un 500. `api.py:23` solo recoge los errores de `psycopg`, y este es de otro tipo (`UnicodeEncodeError`). En la terminal sale un error largo que no nombra `DATABASE_URL`.
  🧪 **Cómo verlo:**
    1. En `server/tests/test_health.py`, añade a la lista de direcciones `"postgresql://someone:secret-word@aws..pooler.invalid:5432/nothing"`, y a `ids`, `"two dots"`.
    2. Desde `server/`, ejecuta `uv run pytest -v --tb=no tests/test_health.py`.

  ➜ La prueba nueva falla, y debería pasar con un 503. Lo comprobé con un programa aparte y en el navegador, sin tocar esa prueba.

  **Resuelto:** `api.py` trata también ese error y responde «sin conexión», con su prueba en `test_health.py`.
- **Una sola causa posible para todo:** cualquier error de la base de datos enseña el mismo texto, y no menciona internet. La tabla del `README.md` tampoco lo dice en esa fila.
- **La página pregunta una sola vez, al abrirse:** si la conexión se corta después, sigue diciendo «conectada» hasta que se recarga.
- **Solo se comprueba que las claves no estén vacías:** una clave de OpenRouter o LangSmith mal copiada no se nota en H1. Se notará cuando se use.
- **Las pruebas comparten un esquema en Supabase:** si se lanzan dos veces a la vez, pueden chocar. Si se cortan a mitad, la tabla `notes` puede quedarse, y la siguiente vez falla una prueba; al terminar se limpia, y la otra vez pasa. Lo deduzco de `test_database.py:8` y `conftest.py:16-19`; no lo he provocado.

## 2️⃣ Antes de fusionar (para ti, 3 minutos)

1. Lee solo: `settings.py`, `api.py`, `database.py`, las pruebas de `server/tests/` y las zonas sensibles de la pregunta 6. Todavía no hay tablas.
2. Ejecuta las pruebas y el caso de error de la pregunta 7. En la PR, mira que «Check» y «Estado del proceso» salgan en verde: es lo que falta del criterio 3.
3. Si el agente no explica por qué escribió algo, se borra y se pide más simple.
