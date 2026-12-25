# Revisión de código: H1, «Todo encaja»

**Qué se revisó:** la rama `h1-walking-skeleton` contra `origin/main`, sin los ficheros de aprendizaje, el plan ni los ficheros de versiones (*lock*).
**Contra qué:** los tres criterios de H1, `CLAUDE.md`, `CONSTITUTION.md`, `ARCHITECTURE.md`, ADR-003 y `BACKLOG.md`.

Los números de línea son los del código **sin** los comentarios `REVIEW CLAUDE`.

## 🚦 Resumen

```
🔴 HIGH: 0     🟠 MEDIUM: 1     🟡 LOW: 5     ·     Sospechas sin confirmar: 1
```

| Criterio | Resultado |
|---|---|
| 1. La página dice si hay conexión | Se cumple, según el código y las pruebas de la página. Con una errata concreta en la dirección, el aviso despista (#3) |
| 2. Si falta una variable, no arranca y dice cuál | Se cumple. Pasan sus 8 pruebas |
| 3. Las pruebas corren en cada PR, sin claves y sin gastar | Está bien preparado: claves inventadas y base de datos temporal. Falta verlo funcionar en GitHub, porque la rama aún no se ha subido |

## 1️⃣ Hallazgos y cómo probarlos

### #1 · 🟠 MEDIUM · Si falla una prueba, la contraseña puede salir en la terminal

**Qué pasa:** cuando una prueba falla, pytest enseña los valores que recibió, y uno es la dirección de Supabase con su contraseña.

```
Supabase en pausa → uv run pytest -v tests/test_health.py → falla → database_url = 'postgresql://...:TU-CONTRASEÑA@...'
```

- 📍 **Dónde:** `server/pyproject.toml:33-34` y `README.md:68-69`
- ⚠️ **Por qué importa:** el comando general del README lleva `--tb=short`, que lo evita. Los de pasar solo una parte no lo llevan, y son los que se usan cuando algo falla. Lo que sale en la terminal es fácil de copiar en otro sitio.
- 🧪 **Cómo lo pruebas tú:** sin usar tu clave.
    1. En una terminal nueva, dentro de `server`, escribe `$env:DATABASE_URL = "postgresql://nadie:inventada@127.0.0.1:1/x"`. Tiene prioridad sobre `.env`.
    2. Ejecuta `uv run pytest -v tests/test_health.py`.
    3. Cierra esa terminal al acabar.

    ➜ Fallará, porque esa base de datos no existe. Si el problema sigue, verás la palabra `inventada` en el texto del error. Si está arreglado, no sale.
- 🤖 **Prueba automática:** se reprodujo con una prueba temporal de la misma forma, fuera del proyecto y con una contraseña inventada: sin la opción, sale; con `--tb=short`, no.
- 🔧 **Estado:** arreglado el 2026-12-25: `addopts = "--tb=short"` en `pyproject.toml`. Con una clave inventada y un fallo provocado, no sale

### #2 · 🟡 LOW · La conexión con Supabase puede ir sin cifrar y nadie se entera

**Qué pasa:** el programa intenta cifrar la conexión, pero si el otro lado dice que no, sigue sin cifrar y no avisa.

- 📍 **Dónde:** `server/src/detective_on_trial/database.py:13-19` y `.env.example:9-10`
- ⚠️ **Por qué importa:** en una red manipulada (por ejemplo, un wifi público), alguien que se haga pasar por Supabase puede quedarse con la contraseña. Es poco probable, por eso es LOW.
- 🧪 **Cómo lo pruebas tú:** no se puede probar a mano con facilidad: hace falta un servidor falso.
- 🤖 **Prueba automática:** se reprodujo con un servidor falso en este ordenador que rechaza el cifrado y pide la contraseña. La recibió entera. Con `?sslmode=require` al final de la dirección, el programa cortó antes de mandarla.
- 🔧 **Estado:** arreglado el 2026-12-25: explicado en `.env.example`. Comprobado que Supabase acepta `sslmode=require`. La usuaria tiene que añadirlo a su `.env`

`sslmode=require` obliga a cifrar, pero no comprueba que quien contesta sea Supabase. Para eso hace falta `verify-full` y su certificado.

### #3 · 🟡 LOW · Con una errata en la dirección, la página culpa al servidor

**Qué pasa:** si en `DATABASE_URL` el nombre del servidor tiene dos puntos seguidos, o un trozo de más de 63 letras, el error no es del tipo que el código espera.

```
DATABASE_URL con "a..b" → error 500 → la página dice «El servidor no contesta»
                                      debería decir «sin conexión» y «mire DATABASE_URL»
```

- 📍 **Dónde:** `server/src/detective_on_trial/api.py:23`; el texto sale de `web/src/gameApi.ts:9-17`
- ⚠️ **Por qué importa:** el aviso manda a mirar donde no es. Otras erratas probadas (puerto imposible, texto que no es una dirección, símbolos en la contraseña) sí dan el aviso correcto.
- 🧪 **Cómo lo pruebas tú:**
    1. Con el juego cerrado, en una terminal nueva dentro de `server`, escribe `$env:DATABASE_URL = "postgresql://nadie:inventada@a..b:5432/x"`.
    2. Ejecuta `uv run server` y, en otra terminal, arranca la página como siempre.
    3. Abre <http://127.0.0.1:5180>. Al acabar, cierra las dos terminales.

    ➜ Si falla ves: «sin comprobar» y «El servidor no contesta». Si está bien ves: «sin conexión» y el consejo sobre `DATABASE_URL`.
- 🤖 **Prueba automática:** se reprodujo llamando a `/api/health` con esa dirección: `UnicodeEncodeError` en vez de un 503. Para repetirla, añade la dirección a la lista de `server/tests/test_health.py`.
- 🔧 **Estado:** arreglado el 2026-12-25: `api.py` trata también `UnicodeError`, con su prueba en `test_health.py`

### #4 · 🟡 LOW · Los restos de una ejecución cortada hacen fallar la siguiente

**Qué pasa:** las pruebas crean la tabla `notes` y solo la borran al terminar. Si se cortan antes, la tabla se queda en Supabase.

- 📍 **Dónde:** `server/tests/conftest.py:12-19` y `server/tests/test_database.py:8`
- ⚠️ **Por qué importa:** la siguiente vez falla una prueba aunque el código esté bien. Se arregla sola a la segunda, porque al terminar sí se borra. Dos ejecuciones a la vez también pueden estorbarse: usan el mismo nombre y una puede borrar lo de la otra. En GitHub no pasa, porque cada vez hay una base de datos nueva.
- 🧪 **Cómo lo pruebas tú:** crea datos en tu Supabase, así que es opcional.
    1. En el editor de SQL de Supabase, ejecuta `CREATE SCHEMA detective_on_trial_test; CREATE TABLE detective_on_trial_test.notes (content TEXT);`. Imita lo que deja una ejecución cortada.
    2. En `server`, ejecuta `uv run pytest -v --tb=short tests/test_database.py`.

    ➜ Si falla ves: `relation "notes" already exists`. Si está bien ves: `passed`.
- 🤖 **Prueba automática:** no se ejecutó, para no estorbar a otras pruebas que usaban la misma base de datos. Se comprobó leyendo el código: `CREATE TABLE` da error si la tabla existe, y nada la borra antes.
- 🔧 **Estado:** arreglado el 2026-12-25: `conftest.py` borra el esquema antes de empezar y al terminar. Comprobado dejando restos a propósito. Dos ejecuciones a la vez pueden seguir estorbándose

### #5 · 🟡 LOW · La comprobación del roadmap mira cambios que no son de la PR

**Qué pasa:** si `main` cambia después de abrir la rama, esos cambios también cuentan como si fueran de la PR.

```
main cambia el roadmap y el backlog; la PR no toca ninguno de los dos
con "BASE" "HEAD":    salen el roadmap y el backlog   ← no son de la PR
con "BASE...HEAD":    sale solo lo que cambia la PR
```

- 📍 **Dónde:** `.github/workflows/estado-del-proceso.yml:33` y `:47`
- ⚠️ **Por qué importa:** puede dar un error sin motivo o, peor, dar por actualizado un roadmap que la PR no ha tocado. Solo ocurre si la rama se queda atrasada.
- 🧪 **Cómo lo pruebas tú:** no se puede probar a mano sin crear PR de prueba.
- 🤖 **Prueba automática:** los dos `git diff` se reprodujeron en un repositorio temporal con el resultado de arriba. No se ha visto en una PR real.
- 🔧 **Estado:** arreglado el 2026-12-25: los dos `git diff` usan `BASE...HEAD`. La plantilla de `ai-engineering-skills` sigue igual

El fichero viene de una plantilla de `ai-engineering-skills`: si se arregla, conviene arreglar también la plantilla.

### #6 · 🟡 LOW · Faltan dos módulos en la lista de componentes

**Qué pasa:** H1 crea `database` y `settings`, y `ARCHITECTURE.md` no los nombra.

- 📍 **Dónde:** `docs/piloto-1/ARCHITECTURE.md:36-50`
- ⚠️ **Por qué importa:** ese documento promete «un módulo por componente» y es donde se mira qué hace cada pieza y qué no debe hacer. La definición de hecho pide tener al día los documentos afectados.
- 🧪 **Cómo lo pruebas tú:** compara la tabla con los ficheros de `server/src/detective_on_trial/`.
- 🤖 **Prueba automática:** no disponible: es un documento.
- 🔧 **Estado:** arreglado el 2026-12-25: añadidas las dos filas

## 2️⃣ Confianza

- ✅ **Verificados con una prueba:** #1, #2 y #3. En #5 se verificó el comportamiento de Git, no una PR real.
- ✅ **Verificados leyendo el código:** #4 y #6.
- ❓ **Sospecha sin confirmar, sin comentario en el código:** cada conexión ejecuta `CREATE SCHEMA IF NOT EXISTS` (`database.py:20`). La primera vez, con dos conexiones a la vez, una podría fallar y la página diría «sin conexión» sin ser verdad. Al recargar se arreglaría. Falta probarlo con un Postgres vacío.
- 🗑️ **Descartado:**
    - La contraseña en los avisos del servidor: solo se escribe el tipo de error.
    - `httpx2` parece un nombre mal escrito, pero es la librería que pide la herramienta de pruebas de FastAPI.
    - Las versiones de las acciones de GitHub (`v7`, `v7` y `v10.4.2`): existen.
    - La página da por buena cualquier respuesta correcta sin leer su contenido. Solo engañaría si otro programa ocupara el puerto 8010 y contestara a esa misma ruta.
    - Código muerto o duplicado: no se ha encontrado.

También pasan las 8 pruebas de las claves, las 4 de la página, el formato, el linter y los tipos de las dos partes.

## 3️⃣ No revisado

- Las pruebas que usan la base de datos (`test_database.py` y `test_health.py`): se leyeron, pero no se ejecutaron, porque otro agente las estaba pasando.
- La conexión real con Supabase y la página abierta en el navegador.
- Las comprobaciones de GitHub funcionando: la rama aún no está subida.
- La construcción de la página (`npm run build`): solo se comprobaron los tipos, para no escribir en la carpeta `dist`.
- Los ficheros de versiones y los de aprendizaje, que quedaban fuera del encargo.
