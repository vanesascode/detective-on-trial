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

## Evaluating and comparing models

From the `server` folder, with a filled-in `.env`. The scores are saved in LangSmith.

| What it does | Command | Does it cost money? |
|---|---|---|
| Runs the 12 requests with one model, three times, and shows its scores | `uv run evaluate-model openai/gpt-6-luna none --times 3` | **Yes** |
| Puts the latest complete evaluation of each model in one table | `uv run compare-models` | No |
| Compares the models that search the archive, using what the detective already searched for | `uv run compare-searches` | No |

### How `evaluate-model` works

It takes the model and its reasoning effort. Before running anything, it works out how much it may cost and asks for confirmation (the program speaks Spanish):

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

It says what will happen, the usual cost and the worst case, and whether that is cheap or expensive compared with `claude-haiku-5.5`, the model that has cost the most so far. Then it explains where the figures come from.

**Why it makes a trial call.** Models charge per token, which is a piece of text, and each one splits the text in its own way. Two models with the same price can cost very different amounts for the same work. So it sends one text, once, and looks at how many tokens the model counts.

**Where the range comes from.** We already know how much `claude-haiku-5.5` spends on a whole evaluation, so it is the reference. If another model counts half as many tokens, the estimate is half as much use, multiplied by its price.

- **The usual cost:** what Haiku spends on average, adjusted with the trial. It can be lower if the provider charges less for repeated text (prompt caching).
- **The worst case:** 8 calls per request, all as big as the biggest one seen. It does not include calls repeated because of a failure.

**The calculation, step by step,** with Luna and three rounds, which are 36 requests (12 × 3). The prices are 0.10 dollars per million tokens read and 0.50 per million written:

```text
1. How much Luna counts compared with Haiku
   2,969 / 5,293 = 0.56

2. The usual cost: Haiku reads 23,000 tokens and writes 1,500 in each request
   one request:   23,000 × 0.10 / 1,000,000  +  1,500 × 0.50 / 1,000,000  =  0.00305
   all 36:        0.00305 × 36    =  0.1098
   adjusted:      0.1098 × 0.56   =  0.0616 dollars

3. The worst case: 8 calls per request, with 10,500 tokens read and 1,100 written
   one call:      10,500 × 0.10 / 1,000,000  +  1,100 × 0.50 / 1,000,000  =  0.0016
   all 36:        0.0016 × 8 × 36  =  0.4608
   adjusted:      0.4608 × 0.56    =  0.2585 dollars
```

The program only rounds at the end, so its 0.56 has more decimals.

**What it estimates and what it really cost,** in dollars, with three rounds of each model (2026-12-30). All three charge the same per token:

| Model | Tokens in the trial | Not adjusted with the trial | Adjusted with the trial | Real cost |
|---|---|---|---|---|
| Haiku `none` | 5,293 | 0.11 to 0.46 | 0.11 to 0.46 | 0.108 |
| Ember `minimal` | 3,469 | 0.11 to 0.46 | 0.07 to 0.30 | 0.039 |
| Luna `none` | 2,969 | 0.11 to 0.46 | 0.06 to 0.26 | 0.040 |

Without the trial, all three would get the same estimate. Ember and Luna cost even less because of the discount on repeated text, which the estimate leaves out. Without that discount, Luna would have cost 0.059 and Ember 0.079.

**The trial already costs money,** even if you then answer `n`: less than a tenth of a cent with the models in the list.

**The trial cannot tell** whether the model will write or reason a lot. With a new one, run a single round first (without `--times`).

With the models in the list, three rounds cost between 0.04 and 0.11 dollars. Run the evaluations one at a time. If the worst case does not fit in what is left of the month, it does not start.

**If you stop an evaluation halfway,** `compare-models` does not use it: it shows the previous complete one.

**To try another model,** add a line to `MODELS`, in `server/src/detective_on_trial/services/model_client.py`. The first one in the list is the one that plays.

`compare-searches` downloads about 950 MB the first time.

![The compare-models table, with four models](docs/aprendizaje/models-comparison-30-12-2026.png)

How to read these results (in Spanish): [Comparar modelos](docs/aprendizaje/07-comparar-modelos.md).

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
| The scores and the evaluation, with a made-up LangSmith and without touching Supabase | `uv run pytest -v tests/test_scoring.py tests/test_experiment.py` |
| The tables that compare models and searches, without touching Supabase | `uv run pytest -v tests/test_result_tables.py tests/test_model_comparison.py tests/test_search_comparison.py` |
| The `evaluate-model` command, with a made-up model and LangSmith | `uv run pytest -v tests/test_evaluate_model.py` |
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

## Removing everything when you no longer use it

Deleting the project folder also removes the libraries (`.venv` and `node_modules`) and the search data (`server/qdrant_data` and `server/qdrant_data_evaluation`). The rest is outside, and is removed separately:

| What | Where it is | How to remove it |
|---|---|---|
| The search models, up to 1 GB | On Windows, `%LOCALAPPDATA%\Temp\fastembed_cache` | Type that path in File Explorer and delete the `models--…` folders. If another project uses `fastembed`, it will download them again |
| The search program, `mcp-server-qdrant` | In the `uv` cache, next to other projects' files | `uv cache prune` removes what is no longer used. `uv cache clean` empties it, and your other projects will download theirs again |
| The requests and the evaluations | In LangSmith, under "Datasets & Experiments" | Delete `detective-on-trial-last-chime` |
| What each call cost | In Supabase, in the schemas `detective_on_trial` and `detective_on_trial_test` | Delete those two schemas. Delete the whole project only if it holds nothing else |
| The OpenRouter key | On the OpenRouter website | Delete it, so that nobody can spend with it |

While you use the project, there is nothing to delete. If the models are deleted, they are downloaded again on the next search.

## More information (in Spanish)

- Where the project stands: [`ROADMAP.md`](docs/proyecto/ROADMAP.md)
- What the game does: [`SPEC.md`](docs/piloto-1/SPEC.md)
- How it is built: [`ARCHITECTURE.md`](docs/piloto-1/ARCHITECTURE.md)

## Licence

Source available for non-commercial use, under the [PolyForm Noncommercial 1.0.0](LICENSE) licence. You may use, copy and modify it for studying, for personal projects or in non-profit organisations, keeping the licence and the authorship notice. You may not sell it or put it to commercial use.
