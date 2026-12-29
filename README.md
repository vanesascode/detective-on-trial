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

## Más información

- En qué punto está el proyecto: [`ROADMAP.md`](docs/proyecto/ROADMAP.md)
- Qué hace el juego: [`SPEC.md`](docs/piloto-1/SPEC.md)
- Cómo está construido: [`ARCHITECTURE.md`](docs/piloto-1/ARCHITECTURE.md)

## Licencia

Código disponible para uso no comercial, con la licencia [PolyForm Noncommercial 1.0.0](LICENSE). Puedes usarlo, copiarlo y modificarlo para estudiar, para proyectos personales o en entidades sin ánimo de lucro, conservando la licencia y el aviso de autoría. No puedes venderlo ni darle un uso comercial.
