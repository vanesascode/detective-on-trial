# Plan actual: H2, «Lo que ve la detective»

Historia H2 ([incidencia #3](https://github.com/vanesascode/detective-on-trial/issues/3)) · Estado: aprobado (la usuaria, 2026-12-26), en curso

**Qué se quiere:** escribir un comando con el número de una petición y leer lo mismo que recibirá la detective, para comprobar que no ve la solución ni pruebas futuras.

**Qué entra y qué no:**

- **Entra:** A1 y A2 (`SPEC.md`, sección 6, «Criterios de aceptación»), que vigilan la regla P1 de `CONSTITUTION.md`: el agente nunca ve la solución.
- **No entra:** buscar en el archivo y calcular horas (H3), ni llamar al modelo (H4). No gasta y no usa la base de datos.

**Qué tienes que revisar y decidir:** la decisión de 1️⃣, los pasos de 2️⃣ y las suposiciones de 3️⃣. Antes de aprobar, repasa también `SPEC.md`, `ARCHITECTURE.md` (sección 4, «El agente») y `CONSTITUTION.md`: el plan no debe contradecirlos. `BRAND.md` no afecta, porque no hay pantalla.

**Dónde:** `server/`. Rama nueva `h2-what-the-detective-sees`, desde `main` actualizada, y una sola PR, con un commit por tramo.

## 1️⃣ Decisiones que son tuyas

### Decisión 1: ¿quieres un comando para ver lo que recibe la detective?

**En llano:** las pruebas automáticas ya vigilan que no vea la solución. El comando sirve para que lo veas tú. El juego en el navegador no lo usa.

- **A. Sí, en `terminal.py`.** ✅ Lo ves con tus ojos, y en H4 el mismo fichero servirá para pedirle que decida · ⚠️ Es un fichero más que estudiar
- **B. No, solo pruebas automáticas.** ✅ Un fichero menos · ⚠️ La historia pide verlo en la terminal: habría que cambiarla

👉 **Recomiendo A:** es lo que pide la historia, y H4 lo va a necesitar.

**Elegido:** A (la usuaria, 2026-12-26)

**Instalaciones que necesitaré:** ninguna.

## 2️⃣ Pasos

Dos tramos, cada uno con su commit. Tras cada uno paro, te lo explico, te hago una pregunta y espero.

- **Tramo 1, lo que recibe:** pasos 1 y 2.
- **Tramo 2, la demostración de que no ve la solución:** pasos 3 y 4.

### Paso 1: leer el caso y filtrar las pruebas por fecha

**Qué pasa:** el programa lee una petición y se queda solo con las pruebas que ya existían en ese momento.

- **Reglas:** cuenta `requested_at`, cuando la detective lo pide, y no `planned_for`, cuando quiere ir. En la petición 9 se nota: pide a las 16:00 para ir a las 16:30, y a las 16:30 llega lo que cuenta el panadero. No debe verlo.
- 🧪 **Lo pruebas tú:** no; se ve en el paso 2
- 📁 **Archivos:** `server/src/detective_on_trial/case_reader.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 2: preparar lo que recibe y enseñarlo 🧪

**Qué pasa:** junta en un texto el reglamento entero, el resumen del caso, la petición, los sospechosos y las pruebas de ese momento, y lo enseña en la terminal.

```
Petición 1 · martes 3 de noviembre, 12:00
Quiere entrar en El Cormorán a las 12:30
Sospechosos: Bruno Vance, Irene Salcedo, Teo Lamas, Marta Quiroga
Pruebas (5): Cómo estaba el taller, Lo que cuenta Irene Salcedo...
```

- **Reglas:** el archivo no va en el texto. La detective tendrá que buscar en él.
- 🧪 **Lo pruebas tú:** si eliges la opción A
    1. En una terminal, `cd server` y `uv run show-request 1`.
    2. Después, `uv run show-request 9`.

    ➜ En la 1 salen 5 pruebas y no está el informe de huellas. En la 9 salen 18 y no está lo que cuenta el panadero.
- 📁 **Archivos:** `server/src/detective_on_trial/agent/context.py` y `terminal.py`, `server/pyproject.toml`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 3: leer la solución aparte y vigilar que no se cuele

**Qué pasa:** un fichero, y solo ese, lee `expected.json`. Dos pruebas automáticas vigilan que nada de ahí llegue a la detective.

- **Reglas:** la prueba de A2 falla si el código de `agent` usa `solutions`, directamente o a través de otro fichero. La hago fallar una vez a propósito, para ver que vigila de verdad.
- 🧪 **Lo pruebas tú:** no
- 📁 **Archivos:** `server/src/detective_on_trial/solutions.py`, y sus pruebas
- ☑️ **Hecho:** [x]

### Paso 4: documentos y cierre

**Qué pasa:** `README.md` con el comando, `ARCHITECTURE.md`, el «Estado actual» del roadmap, las horas y el fichero de aprendizaje `04-`, para que digas si falta algo.

- 🧪 **Lo pruebas tú:** no
- 📁 **Archivos:** `README.md` y `docs/`
- ☑️ **Hecho:** [x]

## 3️⃣ Más información y cosas a tener en cuenta

Suposiciones, criterios, documentos de revisión, lo que podría complicarse y el registro.

### Suposiciones que quiero que veas antes de aprobar

1. Las instrucciones para el modelo se escriben en H4. Entonces, la prueba de A1 las revisará también.
2. A1 busca las explicaciones de la solución, pero no códigos como «REG-05» ni números como «48»: también están en el reglamento, que la detective sí debe leer.
3. El comando funciona sin `.env`, porque no usa ninguna clave.
4. Como revisión manual vale tu prueba del paso 2, sin otro guion.

### Criterios de aceptación y cómo se comprueba cada uno

| Criterio | Cómo se comprueba | Hecho |
|---|---|---|
| A1: lo que recibe no contiene textos de la solución ni pruebas posteriores | Prueba automática con las 12 peticiones, y punto de control del paso 2 | [x] |
| A2: el código del agente no usa el módulo que lee la solución | Prueba automática | [x] |

### Documentos de revisión de la historia

| Documento | Ruta | Estado |
|---|---|---|
| Revisión crítica | `docs/piloto-1/review/h2-revision-critica.md` | hecha, 1 problema, resuelto |
| Revisión de código | `docs/piloto-1/review/h2-revision-codigo.md` | hecha, 1 hallazgo, arreglado |
| Revisión manual | — | tu prueba del paso 2, hecha (2026-12-26) |

### Qué podría hacerlo más grande de lo que parece

- **Tamaño:** pequeño, por debajo de 400 líneas. Si se acerca, te aviso antes de seguir.
- **Que se cuele por un camino indirecto:** `agent` podría usar un fichero que a su vez use la solución. Por eso la prueba de A2 mira también eso.

**Qué practica del playbook:** separar lo que hace el código de lo que hace el modelo. Ayuda con la pregunta 4 de `DISCOVERY.md`, sección 6: «¿Qué decide el modelo, qué decide el código, y por qué?».

### Registro

- 2026-12-26: H1 cerrada con la PR #17, con todas las comprobaciones del proyecto en verde. Plan de H2 escrito, pendiente de aprobación.
- 2026-12-26: aprobado el plan, con la opción A. Creada la rama `h2-what-the-detective-sees`. Escritos los pasos 1 y 2, con 10 pruebas nuevas en verde; falta que la usuaria pruebe el paso 2.
- 2026-12-26: la usuaria decide añadir el resumen del caso a lo que recibe la detective. Sin él, en las cuatro primeras peticiones nada decía claramente quién es la víctima.
- 2026-12-26: `cases.py` pasa a llamarse `case_reader.py`, a petición de la usuaria: el plural hacía pensar que había varios casos.
- 2026-12-26: tramo 1 guardado en un commit. La usuaria prueba el paso 2: bien. Escrito el paso 3, con 26 pruebas nuevas en verde. En una copia aparte se coló la solución o una prueba futura de seis formas, y las seis hicieron fallar alguna prueba. Límite: la prueba de A1 busca frases copiadas; no reconocería la solución contada con otras palabras.
- 2026-12-27: escrito el paso 4. El fichero de aprendizaje `04-` lleva también las dudas de la usuaria: la memoria del modelo, system y user, y las herramientas. Faltan las revisiones.
- 2026-12-27: hechas las revisiones crítica y de código, por dos agentes nuevos. Los dos vieron que las pruebas no buscaban la decisión correcta. La usuaria pide cerrar tres huecos: la decisión, los títulos de las pruebas futuras y el archivo municipal. Ahora, al colar cada uno a propósito, las pruebas fallan. Son 74 en total.
