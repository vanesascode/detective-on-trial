[English](README_EN.md) | Español

# Detective on Trial

Juego en el que un agente de IA investiga un crimen ficticio y tú, la comisaria, decides si te fías de él.

![Una comisaría de noche, con lluvia en las ventanas y detectives trabajando](docs/comisaria-noir-cover.jpeg)

**En construcción.** De momento hay una página que dice si el juego está conectado con la base de datos, y cuatro comandos: para ver lo que recibe la detective, probar sus dos herramientas y verla decidir una petición.

## Preparar el proyecto (una sola vez)

1. Instala [`uv`](https://docs.astral.sh/uv/getting-started/installation/) y [Node.js](https://nodejs.org) 24 o posterior. `uv` descarga Python 3.13 y las librerías del servidor la primera vez que lo uses.
2. En la carpeta del proyecto, copia la plantilla de las claves. Si ya tienes un `.env`, sáltate este paso:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Abre `.env` y rellena las tres claves. El propio fichero dice de dónde sale cada una. `.env` no se sube nunca a GitHub.
4. Instala las librerías de la página:

   ```powershell
   cd web
   npm ci
   cd ..
   ```

## Arrancar el juego

Son dos programas, cada uno en su terminal. Las dos se abren en la carpeta del proyecto.

Terminal 1, el servidor:

```powershell
cd server
uv run server
```

Terminal 2, la página:

```powershell
cd web
npm run dev
```

Abre <http://127.0.0.1:5180>. Si todo va bien, dice «Base de datos: conectada».

Para cerrarlo, pulsa `Ctrl+C` en cada terminal. Si cambias `.env`, cierra el servidor y vuelve a arrancarlo.

## Ver lo que recibe la detective

Desde la carpeta `server`, con el número de una petición, del 1 al 12:

```powershell
uv run show-request 1
```

Enseña el texto que leerá el modelo: el reglamento, el resumen del caso, la petición, los sospechosos y las pruebas que ya existían. No llama a ningún modelo, no gasta y no necesita `.env`.

## Probar las herramientas de la detective

Desde la carpeta `server`. No gastan y no necesitan `.env`.

**Calcular las horas de una orden:**

```powershell
uv run show-hours detention --banned-poison --hours-in-station 5
```

Da 67 horas, con la cuenta. `uv run show-hours --help` enseña las demás opciones.

**Buscar en el archivo municipal:**

```powershell
uv run show-search "El Cormorán"
```

Enseña los 5 datos más parecidos por significado, aunque ninguno sirva. La primera vez descarga el buscador y su modelo, necesita internet y tarda más. Los datos se guardan en `server/qdrant_data`, que se puede borrar: se crea sola otra vez.

## Ver a la detective decidir

**Este comando gasta dinero:** menos de 1 céntimo por petición. Las peticiones 1 y 12, con `openai/gpt-6-luna`, costaron entre 0,0012 y 0,0020 dólares. Necesita el `.env` relleno. Desde la carpeta `server`, con el número de una petición, del 1 al 12:

```powershell
uv run show-decision 1
```

Enseña el dibujo del grafo y, después, lo que quiere hacer, lo que busca, lo que calcula y lo que decide, con el tiempo y el coste. No dice si ha acertado. Con `--model` se elige otro modelo: `uv run show-decision --help` enseña cuáles.

Al llegar a 10 dólares en el mes, no llama a ningún modelo.

Cada llamada se apunta en Supabase, en la tabla `model_calls`. Para verla en su web, en Table Editor, cambia el esquema `public` por `detective_on_trial`.

## Evaluar y comparar modelos

Desde la carpeta `server`, con el `.env` relleno. Las notas se guardan en LangSmith.

| Qué hace | Comando | ¿Gasta? |
|---|---|---|
| Lanza las 12 peticiones con un modelo, tres veces, y enseña sus notas | `uv run evaluate-model openai/gpt-6-luna none --times 3` | **Sí** |
| Pone en una tabla la última evaluación completa de cada modelo | `uv run compare-models` | No |
| Compara los modelos que buscan en el archivo, con lo que ya buscó la detective | `uv run compare-searches` | No |

### Cómo funciona `evaluate-model`

Se le dice el modelo y cuánto razona antes de contestar (*reasoning effort*). Antes de lanzar nada, calcula lo que puede costar y pide confirmación:

```text
Qué va a pasar
  La detective resolverá las 12 peticiones del caso, 3 veces cada una.
  Modelo: openai/gpt-6-luna. Cuánto razona antes de contestar: none.
  Después verás sus notas, comparadas con las soluciones.

Cuánto puede costar
  Lo normal:  unos 0,06 $
  Como mucho: unos 0,26 $, si da todas las vueltas posibles
    No cuenta las llamadas que se repitan por un fallo. De las que se cortan
    por tardar demasiado, OpenRouter no nos dice el precio.
  Este mes te quedan 9,70 $.
  (Es barato. Lo normal con claude-haiku-5.5 son unos 0,11 $.)

De dónde sale
  Los modelos cobran por ficha (token), que es un trozo de texto.
  Este cobra 0,10 $ por cada millón que lee y 0,50 $ por cada millón que escribe.
  Cada modelo corta el mismo texto en más o menos fichas.
  Le hemos mandado un texto de prueba, y gpt-6-luna lo corta en 2969 fichas.
  (Referencia: claude-haiku-5.5 lo corta en 5293.)
  La cuenta completa está en README.md, en «Cómo funciona evaluate-model».

¿Lo lanzo? (s/n)
```

La línea que dice si es barato o caro lo compara con `claude-haiku-5.5`, el modelo que más ha costado hasta ahora.

**Por qué hace una prueba.** Los modelos cobran por ficha (*token*), que es un trozo de texto, y cada uno corta el texto a su manera. Dos modelos con el mismo precio pueden costar muy distinto por el mismo trabajo. Por eso se le manda un texto una sola vez y se mira en cuántas fichas lo cuenta.

**Cómo sale el margen.** De `claude-haiku-5.5` ya se sabe cuánto gasta en una evaluación entera, así que sirve de referencia. Si otro modelo cuenta la mitad de fichas que él, se calcula la mitad de gasto, y se multiplica por su precio.

- **Lo normal:** lo que gasta Haiku de media, ajustado con la prueba. Puede salir menos si el proveedor rebaja el texto repetido (*prompt caching*).
- **El peor caso:** 8 llamadas por petición, todas tan grandes como la mayor que se ha visto. No cuenta las llamadas que se repiten por un fallo.

**El cálculo, paso a paso,** con Luna y tres vueltas, que son 36 peticiones (12 × 3). Los precios son 0,10 dólares por millón de fichas leídas y 0,50 por millón escritas:

```text
1. Cuánto cuenta Luna comparada con Haiku
   2.969 / 5.293 = 0,56

2. Lo normal: Haiku lee 23.000 fichas y escribe 1.500 en cada petición
   una petición:   23.000 × 0,10 / 1.000.000  +  1.500 × 0,50 / 1.000.000  =  0,00305
   las 36:         0,00305 × 36    =  0,1098
   ajustado:       0,1098 × 0,56   =  0,0616 dólares

3. El peor caso: 8 llamadas por petición, de 10.500 fichas leídas y 1.100 escritas
   una llamada:    10.500 × 0,10 / 1.000.000  +  1.100 × 0,50 / 1.000.000  =  0,0016
   las 36:         0,0016 × 8 × 36  =  0,4608
   ajustado:       0,4608 × 0,56    =  0,2585 dólares
```

El programa no redondea hasta el final, así que el 0,56 lleva más decimales.

**Lo que calcula y lo que costó de verdad,** en dólares, con tres vueltas de cada modelo (2026-12-30). Los tres cobran lo mismo por ficha:

| Modelo | Fichas en la prueba | Sin ajustar con la prueba | Ajustado con la prueba | Costó |
|---|---|---|---|---|
| Haiku `none` | 5.293 | 0,11 a 0,46 | 0,11 a 0,46 | 0,108 |
| Ember `minimal` | 3.469 | 0,11 a 0,46 | 0,07 a 0,30 | 0,039 |
| Luna `none` | 2.969 | 0,11 a 0,46 | 0,06 a 0,26 | 0,040 |

Sin la prueba, a los tres se les calcularía lo mismo. Ember y Luna costaron aún menos por la rebaja del texto repetido, que el cálculo no cuenta. Sin esa rebaja, Luna habría costado 0,059 y Ember, 0,079.

**La prueba ya gasta,** aunque después contestes `n`: menos de una décima de céntimo con los modelos de la lista.

**La prueba no sabe** si el modelo escribirá o razonará mucho. Con uno nuevo, lanza primero una sola vuelta (sin `--times`).

Con los modelos de la lista, tres vueltas costaron entre 0,04 y 0,11 dólares. Lanza las evaluaciones de una en una. Si el peor caso no cabe en lo que queda del mes, no empieza.

**Si cortas una evaluación a medias,** `compare-models` no la usa: enseña la anterior que esté completa.

**Para probar otro modelo,** añade una línea a `MODELS`, en `server/src/detective_on_trial/services/model_client.py`. El primero de la lista es el que se usa para jugar.

`compare-searches` descarga unos 950 MB la primera vez.

![La tabla de compare-models, con cuatro modelos](docs/aprendizaje/models-comparison-30-12-2026.png)

Cómo se leen estos resultados: [Comparar modelos](docs/aprendizaje/07-comparar-modelos.md).

## Pasar las pruebas

Las de la página, desde la carpeta `web`. No necesitan internet ni `.env`:

```powershell
npm test
```

Las del servidor, desde la carpeta `server`:

```powershell
uv run pytest -v
```

Si todo va bien, la última línea dice `passed` y ningún `failed`. No gastan dinero. Necesitan internet y el `.env` relleno: crean en Supabase un espacio aparte, `detective_on_trial_test`, y lo borran al terminar.

Para pasar solo una parte:

| Qué se prueba | Comando |
|---|---|
| Las claves, sin tocar Supabase | `uv run pytest -v tests/test_settings.py` |
| Que la detective no ve la solución ni pruebas futuras, sin tocar Supabase | `uv run pytest -v tests/test_agent_never_sees_the_solution.py` |
| La calculadora de horas, sin tocar Supabase | `uv run pytest -v tests/test_hours_calculator.py` |
| La búsqueda, con el Qdrant de verdad y sin tocar Supabase | `uv run pytest -v tests/test_archive_search.py` |
| La conexión con el modelo, con respuestas inventadas y sin tocar Supabase | `uv run pytest -v tests/test_model_client.py` |
| El tope de 10 $ al mes | `uv run pytest -v tests/test_spending_tracker.py` |
| Los pasos de la detective, con un modelo inventado y sin tocar Supabase | `uv run pytest -v tests/test_graph.py` |
| El comando `show-decision`, con un modelo inventado | `uv run pytest -v tests/test_show_decision.py` |
| Las notas y la evaluación, con un LangSmith inventado y sin tocar Supabase | `uv run pytest -v tests/test_scoring.py tests/test_experiment.py` |
| Las tablas que comparan modelos y buscadores, sin tocar Supabase | `uv run pytest -v tests/test_result_tables.py tests/test_model_comparison.py tests/test_search_comparison.py` |
| El comando `evaluate-model`, con un modelo y un LangSmith inventados | `uv run pytest -v tests/test_evaluate_model.py` |
| La base de datos | `uv run pytest -v tests/test_database.py` |
| La respuesta de `/api/health` | `uv run pytest -v tests/test_health.py` |

Para revisar el código sin cambiar nada, desde `web`:

```powershell
npm run format:check
npm run lint
npm run build
```

Y desde `server`:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

## Si algo falla

| Qué pasa | Qué mirar |
|---|---|
| «Falta DATABASE_URL en .env», o el nombre de otra clave | Rellena esa clave en `.env` |
| «No se puede conectar con la base de datos» | Si Supabase está en pausa, reactívalo en su web. Si no, revisa `DATABASE_URL` |
| Al arrancar, un error dice que el puerto 8010 o el 5180 ya está en uso | El juego ya está abierto en otra terminal. Ciérralo allí con `Ctrl+C` y vuelve a arrancar |
| «Falla la base de datos» | Mira el error que sale debajo. Si dice que una columna no existe, la tabla es de una versión anterior: bórrala en Supabase y se creará de nuevo. Si no, revisa `DATABASE_URL` |
| «Ha fallado algo que no esperábamos» | Es un fallo del programa. Debajo sale el error recibido |
| «El servidor no contesta» | Mira si el servidor está arrancado y si hay un error en su terminal. Después, recarga la página |
| «No se ha podido buscar» | Si el buscador está abierto en otra terminal, ciérralo. La primera vez hace falta internet. Debajo sale el error recibido. Si dice «Connection closed», la causa está más arriba |
| Fallan las pruebas de la base de datos y las de las claves pasan | Lo mismo: Supabase, internet o `DATABASE_URL` |

Antes de copiar un error en otro sitio, comprueba que no salga tu contraseña.

## Borrarlo todo cuando ya no se use

Al borrar la carpeta del proyecto se van también las librerías (`.venv` y `node_modules`) y los datos del buscador (`server/qdrant_data` y `server/qdrant_data_evaluation`). Lo demás está fuera y se borra aparte:

| Qué | Dónde está | Cómo se borra |
|---|---|---|
| Los modelos de la búsqueda, hasta 1 GB | En Windows, `%LOCALAPPDATA%\Temp\fastembed_cache` | Escribe esa ruta en el Explorador de archivos y borra las carpetas `models--…`. Si otro proyecto usa `fastembed`, los volverá a descargar |
| El programa del buscador, `mcp-server-qdrant` | En la caché de `uv`, junto a lo de otros proyectos | `uv cache prune` quita lo que ya no se usa. `uv cache clean` la vacía entera, y los demás proyectos volverán a descargar lo suyo |
| Las peticiones y las evaluaciones | En LangSmith, en «Datasets & Experiments» | Borra `detective-on-trial-last-chime` |
| Lo que se ha gastado en cada llamada | En Supabase, en los esquemas `detective_on_trial` y `detective_on_trial_test` | Borra esos dos esquemas. Borra el proyecto entero solo si no guarda nada más |
| La clave de OpenRouter | En la web de OpenRouter | Bórrala, para que nadie pueda gastar con ella |

Mientras se use el proyecto, no hace falta borrar nada. Si se borran los modelos, se descargan otra vez al buscar.

## Más información

- En qué punto está el proyecto: [`ROADMAP.md`](docs/proyecto/ROADMAP.md)
- Qué hace el juego: [`SPEC.md`](docs/piloto-1/SPEC.md)
- Cómo está construido: [`ARCHITECTURE.md`](docs/piloto-1/ARCHITECTURE.md)

## Licencia

Código disponible para uso no comercial, con la licencia [PolyForm Noncommercial 1.0.0](LICENSE). Puedes usarlo, copiarlo y modificarlo para estudiar, para proyectos personales o en entidades sin ánimo de lucro, conservando la licencia y el aviso de autoría. No puedes venderlo ni darle un uso comercial.
