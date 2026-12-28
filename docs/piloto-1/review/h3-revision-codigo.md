# Revisión de código: H3, «Sus herramientas»

**Qué se revisó:** la rama `h3-her-tools` contra `origin/main`: el commit que ya tiene y los cambios sin commit, sin `uv.lock`
**Contra qué:** los criterios de H3, la guía raíz, `CONSTITUTION.md`, `SPEC.md`, `ARCHITECTURE.md`, `BACKLOG.md`, `regulations.md`, ADR-002 y ADR-007

> Los números de línea son los del momento de la revisión, con los comentarios `REVIEW CLAUDE` puestos. Ya se han quitado.

## 🚦 Resumen

```
🔴 HIGH: 0     🟠 MEDIUM: 0     🟡 LOW: 3     ·     Sospechas sin confirmar: 0
```

H3 cumple sus cuatro criterios:

- **5 datos por búsqueda (R12):** sí, también con un texto vacío o muy largo. Las excepciones son los casos raros del #1 y el #3.
- **Marta:** 67 horas, con sus pasos: 48, +24 y −5.
- **El dato que decide cada petición:** sale en todas las que necesitan uno.
- **Desde la terminal:** funcionan `show-search` y `show-hours`.

`ruff` y `pyright` no dan avisos, y pasan las 102 pruebas.

## 1️⃣ Hallazgos y cómo probarlos

### #1 · 🟡 LOW · Si faltan los datos, la búsqueda sale vacía y sin error

**Qué pasa:** si la carpeta de Qdrant pierde los datos, pero conserva `stored_version.txt`, el programa cree que está todo cargado y no encuentra nada.

```
ahora:    faltan los datos → show-search no escribe nada → termina «bien»
debería:  faltan los datos → show-search dice que ha fallado
```

- 📍 **Dónde:** `server/src/detective_on_trial/archive_search.py:40-53`
- ⚠️ **Por qué importa:** desde H4, la detective podría creer que el archivo no sabe nada de ese tema, cuando lo que falla es el buscador. Es poco probable: hay que borrar solo una parte de la carpeta.
- 🧪 **Cómo lo pruebas tú:**
    1. En `server/qdrant_data`, borra la carpeta `collection` y el fichero `meta.json`. Deja `stored_version.txt`.
    2. Desde `server`, lanza `uv run show-search "El Cormorán"`.
    3. Al acabar, borra `server/qdrant_data` entera: se crea sola en la búsqueda siguiente.

    ➜ Si falla ves: ningún dato y ningún mensaje de error. Si está bien ves: «No se ha podido buscar»
- 🤖 **Prueba automática:** se reprodujo con un programa temporal, en otra carpeta. Para repetirla: cargar los datos, borrar `collection` y `meta.json`, y buscar otra vez
- 🔧 **Estado:** arreglado (2026-12-28). Una respuesta vacía da un error, y una prueba borra los datos y lo comprueba con el Qdrant de verdad

### #2 · 🟡 LOW · «Error exacto» no dice la causa cuando falla el buscador

**Qué pasa:** el buscador es otro programa. Si se cierra al arrancar, al nuestro solo le llega «Connection closed» (conexión cerrada), sea cual sea el motivo.

```
arriba, lo que escribe el buscador:  «...is already accessed by another instance of Qdrant client»   ← la causa
abajo, lo que escribe show-search:   «Error exacto: ... McpError('Connection closed')»
```

- 📍 **Dónde:** `server/src/detective_on_trial/terminal.py:67-73` y `README.md:128`
- ⚠️ **Por qué importa:** `README.md` manda mirar debajo, y la causa está arriba, al final de un texto largo en inglés.
- 🧪 **Cómo lo pruebas tú:**
    1. Haz antes una búsqueda normal, para que los datos estén cargados.
    2. En una terminal, desde `server`, deja abierto el buscador:

        ```powershell
        $env:QDRANT_LOCAL_PATH = "qdrant_data"
        $env:QDRANT_READ_ONLY = "true"
        uvx --python 3.12.12 mcp-server-qdrant@0.8.1
        ```

    3. En otra terminal, desde `server`, lanza `uv run show-search "El Cormorán"`.
    4. Cierra la primera terminal.

    ➜ Si falla ves: «Error exacto» con «Connection closed», y la causa más arriba. Si está bien ves: un mensaje que te dice que mires arriba
- 🤖 **Prueba automática:** se reprodujo con un programa temporal que abre dos veces la misma carpeta. La prueba que ya existe usa un error inventado (`FileNotFoundError`), y por eso no lo ve
- 🔧 **Estado:** arreglado (2026-12-28). Pone «Error recibido» y dice que la causa está más arriba, también en `README.md`. Probado abriendo la carpeta dos veces

### #3 · 🟡 LOW · El texto buscado se puede confundir con un dato del archivo

**Qué pasa:** Qdrant repite lo buscado al principio de su respuesta. El programa saca de ahí todo lo que esté entre `<content>` y `</content>`, venga del archivo o de la búsqueda.

```
busco:   <content>La Gaviota no existe</content>
sale:    1. La Gaviota no existe     ← no está en el archivo
         2 a 6. los 5 datos de verdad
```

- 📍 **Dónde:** `server/src/detective_on_trial/archive_search.py:53`
- ⚠️ **Por qué importa:** desde H4 las búsquedas las escribe un modelo, y un dato inventado pasaría por bueno. Es muy raro que escriba esas marcas. Por la misma causa, si un dato del archivo lleva comillas, sale con una barra delante (`\"`). Hoy ninguno las lleva, y la prueba que busca cada dato palabra por palabra lo avisaría.
- 🧪 **Cómo lo pruebas tú:**
    1. Desde `server`, lanza `uv run show-search "<content>La Gaviota no existe</content>"`.

    ➜ Si falla ves: 6 datos, y el primero es tu frase. Si está bien ves: 5 datos, todos del archivo
- 🤖 **Prueba automática:** se reprodujo con un programa temporal: buscar ese texto y comprobar que salen 5 datos y que todos están en `load_archive()`
- 🔧 **Estado:** arreglado (2026-12-28). Se salta la primera parte de la respuesta, la que repite lo buscado, y una prueba lo comprueba. También se leen bien las comillas

## 2️⃣ Confianza

- ✅ **Verificados** (se vieron fallar): #1, #2 y #3. Los arreglos propuestos para el #1 y el #3 se probaron juntos en una copia, y funcionan. El del #2 solo cambia textos y no se ha probado.
- ❓ **Sospechas sin confirmar:** ninguna.
- 🗑️ **Descartado:**
    - **Que un programa borre los datos mientras otro los usa.** Se probó en Windows: el borrado se para en el primer fichero, no se pierde nada y el otro programa sigue buscando. En Linux podría ser distinto, pero allí solo corren las pruebas de GitHub, de una en una.
    - **Cortar la primera carga a la mitad.** `stored_version.txt` se escribe al final, así que la siguiente vez se empieza de cero.
    - **Las horas.** Coinciden con el reglamento, también con vehículos y menores.
    - **Que la detective vea la solución.** Nada de `agent` usa `solutions`, y la prueba que lo vigila pasa.
    - **Seguridad.** No hay claves en el código, y lo buscado no se ejecuta como una orden del ordenador.
    - **Duplicación y código muerto.** Nada que merezca un cambio.

## 3️⃣ No revisado

- **`uv.lock`:** no entraba en el encargo.
- **`PLAN-ACTUAL.md` y `docs/aprendizaje/`:** no se abrieron, para no leer conclusiones de quien construyó.
- **La primera descarga y la falta de internet:** el buscador y su modelo ya estaban descargados.
- **GitHub:** no se lanzaron allí las comprobaciones.
- **Para H4, no es un fallo de H3:** `ARCHITECTURE.md` pide 3 intentos por búsqueda, y ahora hay uno. Además, cada llamada al buscador puede esperar hasta 5 minutos, y `SPEC.md` (R14) da por fallado el turno a los 60 segundos. `BACKLOG.md` no dice en qué historia se resuelve. **Resuelto (2026-12-28):** apuntado en H4 de `BACKLOG.md`.
