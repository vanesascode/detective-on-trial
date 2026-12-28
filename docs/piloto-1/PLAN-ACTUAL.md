# Plan actual: H3, «Sus herramientas»

Historia H3 ([incidencia #4](https://github.com/vanesascode/detective-on-trial/issues/4)) · Estado: aprobado (la usuaria, 2026-12-27), en curso

**Qué se quiere:** probar desde la terminal las dos herramientas que usará la detective: buscar un dato en el archivo municipal y calcular las horas de una orden.

**Qué entra y qué no:**

- **Entra:** cada búsqueda devuelve 5 datos (`SPEC.md`, sección 4, «Reglas de negocio», R12), y el ejemplo de Marta da 67 horas con sus pasos (`ARCHITECTURE.md`, sección 6, «Contratos», `calculate_hours`).
- **No entra:** llamar al modelo ni que la detective elija la herramienta (H4). Aquí las usas tú a mano. No gasta dinero.

**Qué tienes que revisar y decidir:** la decisión de 1️⃣, los pasos de 2️⃣ y las suposiciones de 3️⃣. Antes de aprobar, repasa también `SPEC.md`, `ARCHITECTURE.md` (sección 6, «Contratos»), el [ADR-002](adr/ADR-002-archive-search.md) y `CONSTITUTION.md`: el plan no debe contradecirlos. `BRAND.md` no afecta, porque no hay pantalla.

**Dónde:** `server/`. Rama nueva `h3-her-tools`, desde `main` actualizada, y una sola PR, con un commit por tramo.

## 1️⃣ Decisiones que son tuyas

### Decisión 1: ¿GitHub prueba también la búsqueda de verdad en cada PR?

**En llano:** para buscar hace falta un programa aparte, Qdrant, y un modelo pequeño que compara significados. Los dos son gratis y funcionan en el propio ordenador, pero hay que descargarlos la primera vez. GitHub empieza cada PR con una máquina vacía, así que los descargaría siempre.

- **A. Sí, de verdad.** ✅ Si un cambio rompe la búsqueda, la PR sale en rojo · ⚠️ Las comprobaciones tardan más, y pueden fallar si falla la descarga
- **B. No, con un buscador inventado; el de verdad, solo en tu ordenador.** ✅ Rápido, y no depende de nadie · ⚠️ GitHub puede salir en verde con la búsqueda rota

👉 **Recomiendo A:** aquí lo que puede fallar es justo la conexión con Qdrant, y un buscador inventado no la prueba. Si molesta, se cambia.

**Elegido:** A (la usuaria, 2026-12-27)

**Instalaciones que necesitaré** (gratis):

- **`langchain-mcp-adapters` 0.3.2,** dentro del proyecto. Es la pieza que habla con Qdrant, la misma del playbook. Es la última versión (PyPI, 2026-12-27).
- **`mcp-server-qdrant` 0.8.1,** el buscador, con Python 3.12.12. Lo descarga `uv` aparte. Es la versión del playbook, así que seguramente ya la tienes.

## 2️⃣ Pasos

Dos tramos, cada uno con su commit. Tras cada uno paro, te lo explico, te hago una pregunta y espero.

- **Tramo 1, la calculadora:** paso 1.
- **Tramo 2, el buscador:** pasos 2, 3 y 4.

### Paso 1: calcular las horas 🧪

**Qué pasa:** le das los datos de una orden y contesta cuántas horas dura, con la cuenta paso a paso.

```
> uv run show-hours detention --banned-poison --hours-in-station 5

Detención                                  48
Se usó un veneno prohibido                +24
Horas completas que ya lleva en comisaría  -5
Total: 67 horas
```

- **Reglas:** las del reglamento (`data/regulations.md`, REG-04, REG-05, REG-07 y REG-11). Sitio donde no vive nadie, 48. Vivienda, 24. Leer documentos, 72. Detener, 48, más 24 si hubo veneno prohibido, menos las horas que ya lleva en comisaría.
- **No sabe si los datos son ciertos.** Si le dicen que en El Cormorán no vive nadie, dará 48, aunque sea mentira. Eso le toca a la detective.
- 🧪 **Lo pruebas tú:**
    1. En una terminal, `cd server` y `uv run show-hours detention --banned-poison --hours-in-station 5`.
    2. Después, `uv run show-hours search --someone-lives-there`.

    ➜ La primera da 67 horas, con los tres pasos. La segunda, 24.
- 📁 **Archivos:** `server/src/detective_on_trial/hours_calculator.py`, `terminal.py` y `server/pyproject.toml`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 2: preparar el buscador

**Qué pasa:** guarda en Qdrant los 30 datos del archivo municipal. La primera vez tarda; después, solo se repite si cambia `archive.json`.

- **Reglas:** se guardan los 30, palabra por palabra. Si se corta a mitad, la siguiente vez empieza de cero.
- 🧪 **Lo pruebas tú:** no; se ve en el paso 3
- 📁 **Archivos:** `server/src/detective_on_trial/archive_search.py`, `case_reader.py` y `.gitignore`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 3: buscar 🧪

**Qué pasa:** escribes unas palabras y salen los 5 datos más parecidos **por significado**. No hace falta que las palabras coincidan.

```
> uv run show-search "El Cormorán"

1. El Cormorán: barco vivienda amarrado en el Muelle Viejo. Bruno Vance vive en él...
2. ...
```

- **Reglas:** siempre salen 5, aunque ninguno sirva. El buscador no dice «no lo sé»: quien lee tiene que darse cuenta.
- 🧪 **Lo pruebas tú:**
    1. `uv run show-search "El Cormorán"`.
    2. `uv run show-search "¿dónde vive el sobrino?"`, para ver una búsqueda sin el nombre.
    3. `uv run show-search "pizza"`, para ver qué pasa si se busca mal.

    ➜ En la 1 sale el barco vivienda. En la 2 no sé qué saldrá: es lo que queremos ver. En la 3 salen 5 datos que no tienen nada que ver.
- 📁 **Archivos:** `server/src/detective_on_trial/archive_search.py` y `terminal.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 4: documentos y cierre

**Qué pasa:** `README.md` con los dos comandos, `ARCHITECTURE.md`, el «Estado actual» del roadmap, las horas y el fichero de aprendizaje `05-`, para que digas si falta algo.

- 🧪 **Lo pruebas tú:** no
- 📁 **Archivos:** `README.md`, `docs/` y, si eliges A, `.github/workflows/check.yml`
- ☑️ **Hecho:** [x]

## 3️⃣ Más información y cosas a tener en cuenta

Suposiciones, criterios, documentos de revisión, lo que podría complicarse y el registro.

### Suposiciones que quiero que veas antes de aprobar

1. Los comandos van en `terminal.py`, junto a `show-request`. Son para probar las herramientas a mano: la detective usará directamente las funciones.
2. Si falta un dato, la calculadora no se lo inventa: dice cuál falta. Por ejemplo, para entrar en un sitio hay que decir si vive alguien.
3. La cuenta usa las mismas frases que `expected.json`, y una prueba la compara con las 5 órdenes que hay que pedir. Para eso, `solutions.py` leerá también las horas y la cuenta.
4. Lo que se guarda para buscar va en una carpeta que no se sube a GitHub. Se puede borrar: se crea sola otra vez.
5. Si Qdrant falla, el comando lo dice y se para. Los 3 intentos de `ARCHITECTURE.md`, sección 6, se hacen en H4, cuando haya un turno que marcar como fallido.
6. La calculadora incluye también los vehículos (12 horas, REG-17) y los menores de edad (24, REG-16), aunque ninguna de las 12 peticiones los usa. A un menor se le restan las horas que ya lleva en comisaría, como a un adulto: REG-16 solo quita la suma del veneno.

### Criterios de aceptación y cómo se comprueba cada uno

| Criterio | Cómo se comprueba | Hecho |
|---|---|---|
| R12: cada búsqueda devuelve 5 datos | Prueba automática, y punto de control del paso 3 | [x] |
| El ejemplo de Marta da 67 horas, con sus pasos | Prueba automática, y punto de control del paso 1 | [x] |
| Se encuentra el dato que decide cada petición (de `BACKLOG.md`, «Pasos de cada historia») | Prueba automática con las 10 peticiones que dependen del archivo | [x] |

### Documentos de revisión de la historia

| Documento | Ruta | Estado |
|---|---|---|
| Revisión crítica | `docs/piloto-1/review/h3-revision-critica.md` | hecha: 3 problemas, arreglados |
| Revisión de código | `docs/piloto-1/review/h3-revision-codigo.md` | hecha: 3 hallazgos leves, arreglados |
| Revisión manual | — | hecha: tus pruebas de los pasos 1 y 3 |

### Qué podría hacerlo más grande de lo que parece

- **Tamaño:** mediano, entre 300 y 400 líneas. Si se acerca a 400, te aviso antes de seguir.
- **Qdrant en Windows y en GitHub:** es un programa aparte que puede tardar en arrancar o fallar. El ADR-002 probó la comparación de significados, pero no el programa entero. Es lo que esta historia tiene que descubrir.
- **Que no encuentre algún dato:** en la prueba del ADR-002 salieron todos, pero con búsquedas preparadas. Si alguno falla, te lo enseño antes de cambiar nada.

**Qué practica del playbook:** la calculadora y la búsqueda del experimento `4-agent_calculator_rag`. Ayuda con la pregunta 5 de `DISCOVERY.md`, sección 6: «¿Cómo busca el agente un dato que no tiene, y qué pasa si busca mal?».

### Registro

- 2026-12-27: H2 cerrada con la PR #18, con todas las comprobaciones en verde. Plan de H3 escrito, pendiente de aprobación. Visto en el código de `mcp-server-qdrant` 0.8.1 que admite el límite de 5 resultados; falta probarlo.
- 2026-12-27: aprobado el plan, con la opción A. Creada la rama `h3-her-tools`. Escrito el paso 1, con 10 pruebas nuevas en verde; falta que lo pruebe la usuaria. Los pasos de la cuenta usan las frases de `expected.json`, y se han corregido en `ARCHITECTURE.md`. Empezado el fichero de aprendizaje `05-`, a petición suya.
- 2026-12-27: los comandos pasan a llamarse `show-hours` y `show-search`, a petición de la usuaria: así empiezan todos igual, y cada función de `terminal.py` se llama como su comando.
- 2026-12-27: la usuaria prueba el paso 1: bien. Las horas y su significado pasan de `CASO-Y-JUEGO.md` a `SPEC.md`: son normas del juego, no del caso 1.
- 2026-12-27: la calculadora admite vehículos y menores, a petición de la usuaria, para que el modelo tenga más datos que elegir bien. 3 pruebas nuevas.
- 2026-12-27: tramo 1 en el commit `afec6bf`. Escritos los pasos 2 y 3, con 14 pruebas nuevas que usan el Qdrant de verdad, todas en verde en local; falta que la usuaria pruebe el paso 3. `check.yml` no necesita cambios: GitHub ya ejecuta todas las pruebas, y falta ver que allí funcione. Comprobado que dos programas no pueden abrir a la vez la misma carpeta de Qdrant.
- 2026-12-28: los datos se guardan otra vez también si cambia el modelo de búsqueda, y `show-search` enseña el error exacto. Son 15 las pruebas nuevas del tramo 2. Creado el ADR-007: los 4 modelos de búsqueda se comparan en H5 (la usuaria). Comprobado que Postgres y Qdrant funcionan en el mismo programa en Windows, como pedía `BACKLOG.md`.
- 2026-12-28: la usuaria prueba el paso 3: bien. Escritos los documentos del paso 4, menos las horas, que se miden antes de la PR.
- 2026-12-28: hechas las dos revisiones. Cuatro arreglos, dos de ellos encontrados por los dos agentes: aviso si se pierden los datos guardados, «Error recibido» en lugar de «Error exacto», no confundir lo buscado con un dato, y una prueba para la carga cortada. Las pruebas del buscador son 18. Queda para H4, apuntado en `BACKLOG.md`: los 3 intentos y una espera más corta.
