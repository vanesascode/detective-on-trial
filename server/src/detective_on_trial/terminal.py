import asyncio
import sys
import time
from argparse import ArgumentParser, BooleanOptionalAction
from decimal import Decimal
from functools import partial
from io import TextIOWrapper
from typing import Any, cast, get_args

import psycopg
from langchain_core.messages import ToolMessage
from mcp import McpError

from detective_on_trial.agent.context import build_context
from detective_on_trial.agent.graph import TURN_SECONDS, Decision, draw_graph, work_on
from detective_on_trial.case.case_reader import OrderType, Situation, load_requests, load_situation
from detective_on_trial.case.hours_calculator import OrderHours, calculate_hours
from detective_on_trial.services.archive_search import find_facts, open_archive
from detective_on_trial.services.database import open_database
from detective_on_trial.services.model_client import (
    MODELS,
    ModelClient,
    ModelError,
    UnusableAnswerError,
)
from detective_on_trial.services.spending_tracker import SpendingLimitError, SpendingTracker
from detective_on_trial.settings import SettingsError, load_settings

MODEL_ERRORS = (ModelError, UnusableAnswerError)
# OSError includes TimeoutError: the 60 seconds of the turn.
SEARCH_ERRORS = (OSError, RuntimeError, McpError)


def show_request() -> None:
    requests = load_requests()
    parser = ArgumentParser(description="Enseña lo que recibe la detective en una petición.")
    parser.add_argument(
        "number", type=int, choices=range(1, len(requests) + 1), help="número de la petición"
    )
    number: int = parser.parse_args().number
    print(build_context(load_situation(requests[number - 1])))


def show_hours() -> None:
    parser = ArgumentParser(description="Calcula cuántas horas vale una orden.")
    parser.add_argument("order_type", choices=get_args(OrderType), help="tipo de orden")
    parser.add_argument("--vehicle", action="store_true", help="si es un coche, moto o furgoneta")
    parser.add_argument(
        "--someone-lives-there", action=BooleanOptionalAction, help="si vive alguien en el sitio"
    )
    parser.add_argument("--minor", action="store_true", help="si es menor de edad")
    parser.add_argument(
        "--banned-poison", action="store_true", help="si se usó un veneno prohibido"
    )
    parser.add_argument(
        "--hours-in-station", type=int, default=0, help="horas completas que ya lleva en comisaría"
    )
    options = parser.parse_args()
    try:
        result = calculate_hours(
            options.order_type,
            vehicle=options.vehicle,
            someone_lives_there=options.someone_lives_there,
            minor=options.minor,
            banned_poison=options.banned_poison,
            full_hours_in_station=options.hours_in_station,
        )
    except ValueError as error:
        parser.error(str(error))
    _show_calculation(result)


def show_search() -> None:
    parser = ArgumentParser(description="Busca en el archivo municipal.")
    parser.add_argument("query", help="lo que se quiere buscar, entre comillas")
    query: str = parser.parse_args().query
    try:
        facts = asyncio.run(_search(query))
    except (OSError, RuntimeError, ExceptionGroup) as error:
        parser.exit(
            1,
            "No se ha podido buscar. Puede que el buscador esté abierto en otro programa, "
            "o que falte internet la primera vez, cuando se descarga.\n"
            f"Error recibido: {error!r}\n"
            "Si dice «Connection closed», la causa está más arriba, en lo que escribió el buscador.\n",
        )
    for number, fact in enumerate(facts, start=1):
        print(f"{number}. {fact}")


async def _search(query: str) -> list[str]:
    async with open_archive() as session:
        return await find_facts(session, query)


def show_decision() -> None:
    requests = load_requests()
    parser = ArgumentParser(description="La detective decide una petición. Gasta dinero.")
    parser.add_argument(
        "number", type=int, choices=range(1, len(requests) + 1), help="número de la petición"
    )
    parser.add_argument("--model", choices=MODELS, default=MODELS[0], help="modelo que decide")
    options = parser.parse_args()
    number: int = options.number
    situation = load_situation(requests[number - 1])
    # On Windows, a file cannot hold every character that a model may write.
    cast(TextIOWrapper, sys.stdout).reconfigure(errors="replace")
    costs: list[Decimal] = []
    try:
        settings = load_settings()
        with open_database(settings.database_url.get_secret_value()) as connection:
            spending_tracker = SpendingTracker(connection, "terminal")
            spending_tracker.check_limit()

            def record_call(step: str, model_name: str, cost: Decimal, seconds: float) -> None:
                # First, so that a call that cannot be saved still counts as spent.
                costs.append(cost)
                spending_tracker.record_call(step, model_name, cost, seconds)

            client = ModelClient(options.model, settings.openrouter_api_key, record_call)
            print(draw_graph(client))
            decision, seconds = asyncio.run(_decide(situation, client))
    except (SettingsError, SpendingLimitError) as error:
        parser.exit(1, f"{error}\n")
    except psycopg.Error as error:
        # Only the reason: the whole message can carry connection details.
        reason = error.diag.message_primary or type(error).__name__
        parser.exit(
            1,
            "Falla la base de datos. Mira «Si algo falla» en README.md.\n"
            f"Error recibido: {reason}\nGastado: {_format_cost(costs)}\n",
        )
    except MODEL_ERRORS as error:
        parser.exit(1, f"{error}\nGastado: {_format_cost(costs)}\n")
    except TimeoutError:
        parser.exit(
            1,
            f"La detective no ha terminado en {TURN_SECONDS} segundos.\n"
            f"Gastado: {_format_cost(costs)}\n",
        )
    except (*SEARCH_ERRORS, ExceptionGroup) as error:
        # While the archive is open, its connection puts any failure in a group, not only its own.
        if isinstance(error, ExceptionGroup) and error.split(SEARCH_ERRORS)[1]:
            message = "Ha fallado algo que no esperábamos."
        else:
            message = "No se ha podido buscar en el archivo. Prueba antes con show-search."
        parser.exit(1, f"{message}\nError recibido: {error!r}\nGastado: {_format_cost(costs)}\n")
    print(f"  Razonamiento: {decision.reasoning}")
    print(f"Detective: {decision.message}\n")
    articles = ", ".join(decision.articles)
    print(f"Decisión: {decision.decision} · Horas: {decision.hours} · Artículos: {articles}")
    print(f"{options.model} · {seconds:.0f} segundos · {_format_cost(costs)}")


async def _decide(situation: Situation, client: ModelClient) -> tuple[Decision, float]:
    async with open_archive() as session:
        search = partial(find_facts, session)
        show_step = partial(_show_step, {})
        start = time.monotonic()
        try:
            decision = await work_on(situation, client, search, show_step)
            return decision, time.monotonic() - start
        except (*MODEL_ERRORS, *SEARCH_ERRORS, psycopg.Error) as error:
            failure = error
    # Raised out here because, inside, the connection with the archive hides it in a group.
    raise failure


def _show_step(queries_by_call: dict[str, str], step: str, added: dict[str, Any]) -> None:
    """`queries_by_call` is filled in here, to put each query above its results."""
    if step == "announce":
        print(f"\nDetective: {added['announcement']}")
    elif step == "agent":
        for call in added["messages"][-1].tool_calls:
            if call["name"] == "search_archive":
                query = queries_by_call[call["id"]] = call["args"].get("query")
                print(f"  Busco «{query}» en el archivo")
            else:
                print(f"  Uso {call['name']} con {call['args']}")
    elif step == "tools":
        for message in added["messages"]:
            if message.tool_call_id in queries_by_call:
                print(f"    «{queries_by_call[message.tool_call_id]}»")
            _show_result(message)


def _show_result(message: ToolMessage) -> None:
    if message.status == "error" or message.name is None:
        print(f"    Aviso: {message.text}")
    elif message.name == "search_archive":
        for number, fact in enumerate(message.text.splitlines(), start=1):
            print(f"    {number}. {fact}")
    else:
        _show_calculation(OrderHours.model_validate_json(message.text))


def _show_calculation(result: OrderHours) -> None:
    for step in result.calculation:
        print(f"{step.step:<42}{step.hours:>3}")
    print(f"Total: {result.hours} horas")


def _format_cost(costs: list[Decimal]) -> str:
    return f"{sum(costs, Decimal(0)):.4f} $".replace(".", ",")
