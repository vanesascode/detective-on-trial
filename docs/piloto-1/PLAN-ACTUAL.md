# Plan actual: H1, «Todo encaja»

Historia H1 ([incidencia #2](https://github.com/vanesascode/detective-on-trial/issues/2)) · Estado: aprobado (la usuaria, 2026-12-23), en curso

**Qué se quiere:** escribir un comando, abrir una página casi vacía y leer en ella si el juego está conectado con la base de datos. Todavía no hay detective ni partida: se comprueba que las piezas funcionan juntas.

**Qué entra y qué no:**

- **Entra:** los tres criterios de H1 (`BACKLOG.md`, sección «Historias») y las versiones de `ARCHITECTURE.md`, sección 8, «Stack y entorno».
- **Entra y es nuevo:** la ruta `GET /api/health`, por la que la página pregunta si hay conexión. No está en la lista de rutas de `ARCHITECTURE.md`, sección 6; se añade al terminar.
- **No entra:** el agente, la búsqueda, llamar a modelos (H2 a H4), ni las tablas de la partida (H6).

**Qué tienes que revisar y decidir:** los pasos de 2️⃣ y las suposiciones de 3️⃣. Antes de aprobar, repasa también `SPEC.md`, `ARCHITECTURE.md`, `BRAND.md` y `CONSTITUTION.md`: el plan no debe contradecirlos.

**Dónde:** carpetas nuevas `server/` y `web/`, y `scripts/`. Rama `h1-walking-skeleton` y una sola PR, con un commit por tramo.

## 1️⃣ Decisiones que son tuyas

Ninguna pendiente. La comprobación que avisa si una PR cierra una historia sin actualizar el roadmap se pone siempre (la usuaria, 2026-12-23): no es una opción.

**Instalaciones que necesitaré** (todas gratis, dentro de la carpeta del proyecto salvo Python):

- **Python 3.13,** que descarga `uv`. No toca tu Python 3.14.
- **Servidor:** FastAPI 0.168.4, uvicorn 0.58.0, Pydantic 2.14.4, pydantic-settings 2.16.4 y psycopg 3.3.11.
- **Página:** Vue 3.5.48, Vite 8.4.5 y TypeScript 6.0.3.
- **Comprobaciones:** Ruff, pyright, pytest, ESLint, Prettier, vue-tsc y Vitest.

Versiones consultadas en PyPI y npm el 2026-12-23.

## 2️⃣ Pasos

Tres tramos, cada uno con su commit. Tras cada uno paro, te lo explico, te hago una pregunta y espero.

- **Tramo 1, el servidor:** pasos 1 y 2.
- **Tramo 2, la página:** paso 3.
- **Tramo 3, las comprobaciones y los documentos:** pasos 4 y 5.

### Paso 1: el servidor arranca, o dice qué falta 🧪

**Qué pasa:** al arrancar, lee las claves de `.env`. Si falta alguna, no arranca y dice cuál.

```
Falta DATABASE_URL en .env. Mira .env.example.
```

- **Reglas:** dice el nombre de la variable, nunca su valor (`CONSTITUTION.md`, «Límites de coste, privacidad y seguridad», «Claves»).
- 🧪 **Lo pruebas tú:** sin fichero `.env` todavía
    1. Arranca el servidor con el comando que te daré.
    2. Copia `.env.example` como `.env` y rellena tus tres claves.
    3. Arráncalo otra vez.

    ➜ La primera vez dice qué falta. La segunda, arranca.
- 📁 **Archivos:** `.env.example`, `server/pyproject.toml`, `server/src/detective_on_trial/settings.py` y `main.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 2: el servidor habla con la base de datos

**Qué pasa:** se conecta a Supabase y crea su espacio propio, `detective_on_trial`, separado del que usa el playbook. `GET /api/health` responde si hay conexión.

- **Reglas:** si la base de datos no contesta, el servidor sigue abierto y dice qué mirar, por ejemplo si Supabase está en pausa.
- 🧪 **Lo pruebas tú:** no; se ve en el paso 3
- 📁 **Archivos:** `server/src/detective_on_trial/database.py` y `api.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 3: la página dice si hay conexión 🧪

**Qué pasa:** con el servidor y la página arrancados, cada uno en su terminal, la página dice si hay conexión.

```
┌──────────────────────────────────────┐
│ DETECTIVE ON TRIAL                   │
│ Base de datos: conectada             │
└──────────────────────────────────────┘
```

- **Reglas:** colores y letras de `BRAND.md`, sección 2, «Sistema visual». El estado se dice con palabras, no solo con color.
- 🧪 **Lo pruebas tú:** con tu `.env` relleno
    1. En una terminal, `cd server` y `uv run server`. En otra, `cd web` y `npm run dev`. Abre la dirección que salga en la segunda.
    2. Para el programa, cambia una letra de la contraseña en `DATABASE_URL` y vuelve a arrancar el servidor.
    3. Deja la contraseña como estaba.

    ➜ Primero dice «conectada». Después, que no hay conexión y qué mirar.
- 📁 **Archivos:** `web/`
- ☑️ **Hecho:** [x]

### Paso 4: GitHub lo comprueba todo en cada PR 🧪

**Qué pasa:** en cada PR, GitHub revisa el formato, los tipos y las pruebas del servidor y de la página, a la vez para tardar menos. Ejecuta directamente los comandos de cada herramienta, los mismos que explica el `README.md`.

- **Reglas:** sin claves de verdad y sin gastar. En GitHub se usa una base de datos temporal que se borra al terminar.
- 🧪 **Lo pruebas tú:** con la PR abierta
    1. Entra en la PR y baja hasta las comprobaciones.

    ➜ «Check» y «Estado del proceso» salen en verde.
- 📁 **Archivos:** `.github/workflows/check.yml` y `estado-del-proceso.yml`, `.gitattributes` y `web/eslint.config.js`
- ☑️ **Hecho:** [ ]

### Paso 5: documentos y cierre

**Qué pasa:** `README.md` corto, la ruta nueva en `ARCHITECTURE.md`, el «Estado actual» del roadmap, las horas, y el fichero de aprendizaje `03-`, para que digas si falta algo. Incluye las dudas que la usuaria aclaró en el tramo 2: qué llega a producción, proxy, origen y CORS, y la diferencia entre 500, 502 y 503.

- 🧪 **Lo pruebas tú:** no
- 📁 **Archivos:** `README.md` y `docs/`
- ☑️ **Hecho:** [x]

## 3️⃣ Más información y cosas a tener en cuenta

Suposiciones, criterios, documentos de revisión, lo que podría complicarse y el registro.

### Suposiciones que quiero que veas antes de aprobar

1. Las tres claves son obligatorias desde ahora, aunque en H1 solo se use la de la base de datos. Así no aparece más tarde que falta una.
2. `.env` va en la raíz del proyecto. `DATABASE_URL` puede ser la misma dirección que usas en el playbook («Session pooler» de Supabase).
3. En H1 solo se crea el espacio en la base de datos. Cada tabla se crea en la historia que la usa.
4. Las pruebas que necesitan base de datos usan en tu ordenador un espacio aparte en tu Supabase, `detective_on_trial_test`, y lo borran al terminar. No cuesta dinero. Está en los riesgos de `BACKLOG.md`, que aprobaste.
5. El servidor usa el puerto 8010 y la página el 5180, para que puedas tener abierta a la vez `ready-room`.
6. No hay comprobaciones antes de cada commit, como dice `ARCHITECTURE.md`, sección 8. Corren en la PR, y yo las ejecuto antes de pedirte el commit.
7. `.gitattributes` es nuevo: evita que Windows cambie los finales de línea de los ficheros.

### Criterios de aceptación y cómo se comprueba cada uno

| Criterio | Cómo se comprueba | Hecho |
|---|---|---|
| La página dice si hay conexión con la base de datos | Prueba automática con y sin conexión, y punto de control del paso 3 | [x] |
| Si falta una variable, no arranca y dice cuál | Prueba automática con cada una de las tres, y punto de control del paso 1 | [x] |
| Las pruebas corren en cada PR, sin claves y sin gastar | La propia PR de H1 | [ ] |

### Documentos de revisión de la historia

| Documento | Ruta | Estado |
|---|---|---|
| Revisión crítica | `docs/piloto-1/review/h1-revision-critica.md` | hecha, 1 problema, resuelto |
| Revisión de código | `docs/piloto-1/review/h1-revision-codigo.md` | hecha, 6 hallazgos, arreglados |
| Revisión manual | — | no se hace en H1 (la usuaria, 2026-12-26) |

### Qué podría hacerlo más grande de lo que parece

- **Tamaño:** mediano. Es sobre todo configuración. Puede pasar de 400 líneas sin contar los ficheros que generan las herramientas; si ocurre, te aviso antes de seguir.
- **Supabase en pausa:** si llevas una semana sin usarlo, habrá que reactivarlo en su web.
- **Versiones que no encajen entre sí:** es lo que esta historia tiene que descubrir. Si una falla, te digo cuál y qué propongo.

**Qué practica del playbook:** la conexión con Postgres del experimento 4 (`database.py`). No responde por sí sola a ninguna de las 8 preguntas; prepara el terreno para la 3, qué se pierde si el programa se corta.

### Registro

- 2026-12-23: plan escrito, pendiente de aprobación. La comprobación del roadmap deja de ser una decisión.
- 2026-12-23: aprobado el plan. Creada la rama `h1-walking-skeleton`. Escrito el paso 1, con sus pruebas en verde; falta que lo pruebe la usuaria.
- 2026-12-23: la usuaria prueba el paso 1: bien. Escrito el paso 2. Se usa `httpx2` en lugar de `httpx` para las pruebas, porque la versión actual de FastAPI avisa de que `httpx` ya no es la recomendada.
- 2026-12-24: 13 pruebas del servidor en verde y tramo 1 guardado en un commit. Adelantado el `README.md`, que era del paso 5, a petición de la usuaria.
- 2026-12-24: escrito el paso 3, con 4 pruebas en verde. Comprobado en el navegador con conexión y con una dirección falsa; falta que lo pruebe la usuaria. `npm audit` da 5 avisos moderados en `@vue/test-utils`, que solo se usa en las pruebas; se deja, porque la solución que propone es volver a una versión anterior.
- 2026-12-24: la usuaria descarta `scripts/dev.mjs`, que arrancaba los dos programas a la vez: no existirá en producción y es un fichero más que estudiar. Se arrancan en dos terminales. Quitado también el `package.json` de la raíz.
- 2026-12-24: la usuaria quita del plan `scripts/check.mjs`, por el mismo motivo. GitHub ejecuta las comprobaciones directamente.
- 2026-12-25: tramo 2 guardado en un commit. La usuaria descarta el contenedor por ahora. Escrito el paso 4. En su ordenador pasan todas las comprobaciones. Las de base de datos fallaron al principio porque la contraseña de `.env` seguía cambiada de la prueba del paso 3. En GitHub no se ha ejecutado todavía.
- 2026-12-25: paso 4 guardado en un commit. La usuaria confirma el paso 3: vio «sin conexión» con la contraseña cambiada. Escrito el paso 5. El paso 4 se marca como hecho cuando las comprobaciones salgan en verde en la PR.
- 2026-12-25: hechas las revisiones crítica y de código, por dos agentes nuevos. Ningún fallo grave según ellos; la usuaria considera graves el 1, el 2 y el 4. Arreglados los seis hallazgos. H1 suma unas 600 líneas de código y configuración: se pasó de las 400 y se avisó tarde, con todo construido. Queda sin confirmar una sospecha: dos conexiones a la vez podrían chocar al crear el esquema por primera vez.
- 2026-12-26: la usuaria decide que H1 no lleva revisión manual. Ya había probado los pasos 1 y 3 en sus puntos de control. Falta la PR, donde se comprueba el paso 4.
