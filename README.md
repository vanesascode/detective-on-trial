# Detective on Trial

Juego en el que un agente de IA investiga un crimen ficticio y tú, la comisaria, decides si te fías de él.

**En construcción.** De momento solo hay un servidor que comprueba sus claves y la conexión con la base de datos.

## Preparar el proyecto (una sola vez)

1. Instala [`uv`](https://docs.astral.sh/uv/getting-started/installation/). Él descarga Python 3.13 y las librerías la primera vez que lo uses.
2. En la carpeta del proyecto, copia la plantilla de las claves. Si ya tienes un `.env`, sáltate este paso:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Abre `.env` y rellena las tres claves. El propio fichero dice de dónde sale cada una. `.env` no se sube nunca a GitHub.

## Arrancar el servidor

Desde la carpeta del proyecto:

```powershell
cd server
uv run server
```

Abre <http://127.0.0.1:8010/api/health>. Si todo va bien, sale:

```json
{"database":"connected"}
```

Para cerrarlo, pulsa `Ctrl+C` en la terminal.

## Pasar las pruebas

Desde la carpeta `server`:

```powershell
uv run pytest -v --tb=short
```

Si todo va bien, la última línea dice `passed` y ningún `failed`. No gastan dinero. Necesitan internet y el `.env` relleno: crean en Supabase un espacio aparte, `detective_on_trial_test`, y lo borran al terminar.

Para pasar solo una parte:

| Qué se prueba | Comando |
|---|---|
| Las claves, sin tocar Supabase | `uv run pytest -v tests/test_settings.py` |
| La base de datos | `uv run pytest -v tests/test_database.py` |
| La respuesta de `/api/health` | `uv run pytest -v tests/test_health.py` |

Para revisar el código sin cambiar nada:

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
| Al arrancar, un error dice que el puerto 8010 ya está en uso | El servidor ya está abierto en otra terminal. Ciérralo allí con `Ctrl+C` y vuelve a arrancar |
| Fallan las pruebas de la base de datos y las de las claves pasan | Lo mismo: Supabase, internet o `DATABASE_URL` |

Antes de copiar un error en otro sitio, comprueba que no salga tu contraseña.

## Más información

- En qué punto está el proyecto: [`ROADMAP.md`](docs/proyecto/ROADMAP.md)
- Qué hace el juego: [`SPEC.md`](docs/piloto-1/SPEC.md)
- Cómo está construido: [`ARCHITECTURE.md`](docs/piloto-1/ARCHITECTURE.md)
