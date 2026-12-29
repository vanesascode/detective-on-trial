English | [Español](README.md)

# Detective on Trial

A game in which an AI agent investigates a fictional crime and you, the police chief, decide whether to trust it.

![A police station at night, with rain on the windows and detectives at work](docs/comisaria-noir-cover.jpeg)

**In progress.** For now there is a page that says whether the game is connected to its database, and four commands: to see what the detective receives, to try her two tools and to watch her decide on a request. The game, its documentation and its messages are in Spanish.

## Setting up the project (only once)

1. Install [`uv`](https://docs.astral.sh/uv/getting-started/installation/) and [Node.js](https://nodejs.org) 24 or later. `uv` downloads Python 3.13 and the server's libraries the first time you use it.
2. In the project folder, copy the template for the keys. If you already have a `.env`, skip this step:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Open `.env` and fill in the three keys. The file itself says where to get each one. `.env` is never uploaded to GitHub.
4. Install the page's libraries:

   ```powershell
   cd web
   npm ci
   cd ..
   ```

## Starting the game

There are two programs, each in its own terminal. Open both terminals in the project folder.

Terminal 1, the server:

```powershell
cd server
uv run server
```

Terminal 2, the page:

```powershell
cd web
npm run dev
```

Open <http://127.0.0.1:5180>. If all is well, it says «Base de datos: conectada» (database: connected).

To close it, press `Ctrl+C` in each terminal. If you change `.env`, stop the server and start it again.

## Seeing what the detective receives

From the `server` folder, with the number of a request, from 1 to 12:

```powershell
uv run show-request 1
```

It shows the text the model will read: the regulations, the summary of the case, the request, the suspects and the evidence that already existed. It calls no model, costs nothing and does not need `.env`.

## Trying the detective's tools

From the `server` folder. They cost nothing and do not need `.env`.

**Working out how many hours an order lasts:**

```powershell
uv run show-hours detention --banned-poison --hours-in-station 5
```

It gives 67 hours, with the sum. `uv run show-hours --help` shows the other options.

**Searching the city archive:**

```powershell
uv run show-search "El Cormorán"
```

It shows the 5 facts closest in meaning, even if none of them helps. The first time, it downloads the search program and its model, needs the internet and takes longer. The data is kept in `server/qdrant_data`, which you can delete: it is created again by itself.

## Watching the detective decide

**This command costs money:** less than 1 cent per request. Requests 1 and 12, with `openai/gpt-6-luna`, cost between 0.0012 and 0.0020 dollars. It needs a filled-in `.env`. From the `server` folder, with the number of a request, from 1 to 12:

```powershell
uv run show-decision 1
```

It shows a drawing of the graph and then what she wants to do, what she searches for, what she works out and what she decides, with the time and the cost. It does not say whether she is right. Use `--model` to choose another model: `uv run show-decision --help` shows which ones.

Once 10 dollars have been spent in the month, it calls no model.

Every call is recorded in Supabase, in the `model_calls` table. To see it on their website, in Table Editor, change the schema from `public` to `detective_on_trial`.

## Running the tests

The page's tests, from the `web` folder. They need neither the internet nor `.env`:

```powershell
npm test
```

The server's tests, from the `server` folder:

```powershell
uv run pytest -v
```

If all is well, the last line says `passed` and there is no `failed`. They cost nothing. They need the internet and a filled-in `.env`: they create a separate space in Supabase, `detective_on_trial_test`, and delete it at the end.

To run only some of them:

| What is tested | Command |
|---|---|
| The keys, without touching Supabase | `uv run pytest -v tests/test_settings.py` |
| That the detective sees neither the solution nor future evidence, without touching Supabase | `uv run pytest -v tests/test_agent_never_sees_the_solution.py` |
| The hours calculator, without touching Supabase | `uv run pytest -v tests/test_hours_calculator.py` |
| The search, with the real Qdrant and without touching Supabase | `uv run pytest -v tests/test_archive_search.py` |
| The connection to the model, with made-up answers and without touching Supabase | `uv run pytest -v tests/test_model_client.py` |
| The limit of 10 dollars a month | `uv run pytest -v tests/test_spending_tracker.py` |
| The detective's steps, with a made-up model and without touching Supabase | `uv run pytest -v tests/test_graph.py` |
| The `show-decision` command, with a made-up model | `uv run pytest -v tests/test_show_decision.py` |
| The database | `uv run pytest -v tests/test_database.py` |
| The answer from `/api/health` | `uv run pytest -v tests/test_health.py` |

To check the code without changing anything, from `web`:

```powershell
npm run format:check
npm run lint
npm run build
```

And from `server`:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

## If something fails

| What happens | What to check |
|---|---|
| «Falta DATABASE_URL en .env» (missing from `.env`), or the name of another key | Fill in that key in `.env` |
| «No se puede conectar con la base de datos» (cannot connect to the database) | If Supabase is paused, wake it up on their website. Otherwise, check `DATABASE_URL` |
| On starting, an error says that port 8010 or 5180 is already in use | The game is already open in another terminal. Close it there with `Ctrl+C` and start again |
| «Falla la base de datos» (the database fails) | Look at the error shown below it. If it says that a column does not exist, the table is from an earlier version: delete it in Supabase and it will be created again. Otherwise, check `DATABASE_URL` |
| «Ha fallado algo que no esperábamos» (something unexpected failed) | It is a bug in the program. The error received is shown below it |
| «El servidor no contesta» (the server does not answer) | Check that the server is running and whether its terminal shows an error. Then reload the page |
| «No se ha podido buscar» (the search failed) | If the search program is open in another terminal, close it. The first time, it needs the internet. The error received is shown below it. If it says «Connection closed», the cause is further up |
| The database tests fail and the ones for the keys pass | The same: Supabase, the internet or `DATABASE_URL` |

Before copying an error anywhere else, check that your password is not in it.

## More information (in Spanish)

- Where the project stands: [`ROADMAP.md`](docs/proyecto/ROADMAP.md)
- What the game does: [`SPEC.md`](docs/piloto-1/SPEC.md)
- How it is built: [`ARCHITECTURE.md`](docs/piloto-1/ARCHITECTURE.md)

## Licence

Source available for non-commercial use, under the [PolyForm Noncommercial 1.0.0](LICENSE) licence. You may use, copy and modify it for studying, for personal projects or in non-profit organisations, keeping the licence and the authorship notice. You may not sell it or put it to commercial use.
