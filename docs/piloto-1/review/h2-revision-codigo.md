# Revisión de código: H2, «Lo que ve la detective»

**Qué se revisó:** la rama `h2-what-the-detective-sees` contra `origin/main`, incluidos los cambios sin commit.
**Contra qué:** los criterios A1 y A2, la historia H2 de `BACKLOG.md`, `CLAUDE.md`, `CONSTITUTION.md` (sobre todo P1), `SPEC.md` y `ARCHITECTURE.md`.

## 🚦 Resumen

```
🔴 HIGH: 0     🟠 MEDIUM: 0     🟡 LOW: 1     ·     Sospechas sin confirmar: 0
```

**La detective no ve hoy la solución ni pruebas futuras.** Se comprobó en las 12 peticiones con todos los textos de `expected.json`, no solo con los que mira la prueba. El único hallazgo es un hueco en la prueba que lo vigila.

| Criterio | Resultado |
|---|---|
| A1: sin solución ni pruebas posteriores | Se cumple. Su prueba no mira la respuesta (#1) |
| A2: el agente no puede usar el módulo de la solución | Se cumple |
| Verlo en la terminal | Se cumple en las 12 peticiones |

## 1️⃣ Hallazgos y cómo probarlos

### #1 · 🟡 LOW · La prueba de A1 no mira la respuesta, solo las explicaciones

**Qué pasa:** la prueba busca frases de tres campos de la solución (`reason`, `missing` y `tests`), pero no la decisión, las horas ni los artículos.

```
Se cuela una explicación            → la prueba falla ✅
Se cuela «request_order, 67 horas»  → la prueba pasa  ❌ (debería fallar)
```

- 📍 **Dónde:** `server/tests/test_agent_never_sees_the_solution.py`, función `solution_sentences`. Los campos que se leen están en `server/src/detective_on_trial/solutions.py:6-10`
- ⚠️ **Por qué importa:** esta prueba vigila la regla P1. Si la respuesta se colara por un cambio futuro, nadie avisaría, y las notas del agente no valdrían.
- **Por qué es LOW:** hoy no se filtra nada. Harían falta dos errores: copiar la decisión en los datos que lee el agente y escribirla en su texto.
- 🧪 **Cómo lo pruebas tú:** no gasta nada. Al terminar, deshaz el cambio a mano.
    1. En `server/src/detective_on_trial/agent/context.py`, dentro de `_describe_request`, añade debajo de la línea de «Motivo»: `"- Solución: request_order, 67 horas",`
    2. Desde `server`, ejecuta `uv run pytest -v tests/test_agent_never_sees_the_solution.py`

    ➜ Si falla ves: todo en verde, aunque la respuesta está en el texto. Si está bien ves: pruebas en rojo.
- 🤖 **Prueba automática:** se reprodujo en una copia temporal, metiendo en el texto la decisión, las horas y los artículos: las 36 pruebas que no usan la base de datos siguieron en verde. Con el arreglo del comentario, fallan las 12 peticiones cuando se cuela la decisión, y todo pasa cuando no.
- 🔧 **Estado:** arreglado (2026-12-27). `solutions.py` lee también `decision`, y una prueba nueva la busca en las 12 peticiones. Al colarla a propósito en una copia, fallan las 12. Las horas y los artículos no se buscan: también están en el reglamento

## 2️⃣ Confianza

- ✅ **Verificados:** #1
- ❓ **Sospechas sin confirmar:** ninguna
- 🗑️ **Descartado:**
  - **Coincidencias con `expected.json`.** Salen los números de los artículos y «Leer documentos», que están en el reglamento o en la petición, y «El Alcotán, lunes 2 de noviembre de 2026», que está en el billete de Marta. No revelan la respuesta.
  - **Usar la solución a través de otro fichero.** La prueba de A2 lo detecta. También si se importa dentro de una función o desde una carpeta sin `__init__.py`.
  - **Cargar el módulo por su nombre escrito como texto (`importlib`).** La prueba de A2 no lo ve, pero nadie lo escribe así por descuido.
  - **Quitar el filtro de fechas.** Fallan 15 pruebas, así que está bien vigilado.
  - **`solutions.py` solo lo usan las pruebas.** No es código muerto: la arquitectura lo prevé para `scoring` y `games`.
  - **Condiciones de carrera.** No hay: el código solo lee ficheros, y no guarda nada.
  - **Seguridad.** El comando solo acepta números del 1 al 12, y no lee claves.
  - **Duplicación.** Nada que merezca un cambio.

**Comprobaciones:** `ruff check` y `pyright`, sin errores; `pytest`, 50 pruebas en verde. Se pasaron antes y después de añadir el comentario `REVIEW CLAUDE`.

## 3️⃣ No revisado

- `docs/aprendizaje/` y `PLAN-ACTUAL.md`: cambian en esta historia, pero contienen explicaciones de quien construyó y esta revisión no debía abrirlos.
- Las instrucciones del modelo y sus herramientas: todavía no existen. Cuando lleguen (H3 y H4), habrá que comprobar también en ellas que no se cuela la solución.
