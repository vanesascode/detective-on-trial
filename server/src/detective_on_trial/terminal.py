import asyncio
import sys
import time
from argparse import ArgumentParser, BooleanOptionalAction, Namespace
from collections.abc import Callable
from decimal import Decimal
from functools import partial
from io import TextIOWrapper
from typing import Any, cast, get_args

import psycopg
from langchain_core.messages import ToolMessage
from langsmith import APIError, Client
from langsmith.utils import LangSmithError
from mcp import McpError

from detective_on_trial.agent.context import build_context
from detective_on_trial.agent.graph import TURN_SECONDS, Decision, draw_graph, work_on
from detective_on_trial.case.case_reader import OrderType, Situation, load_requests, load_situation
from detective_on_trial.case.hours_calculator import OrderHours, calculate_hours
from detective_on_trial.evaluation.experiment import (
    REFERENCE_COST_PER_REQUEST,
    REFERENCE_MODEL,
    REFERENCE_TOKENS,
    ExperimentResult,
    count_tokens,
    create_target,
    estimate_cost,
    load_answers,
    load_experiments,
    pick_latest,
    run_experiment,
    upload_dataset,
)
from detective_on_trial.evaluation.result_tables import (
    paint,
    short_name,
    show_model_comparison,
    show_report,
    show_search_comparison,
    turn_on_colors,
)
from detective_on_trial.evaluation.search_comparison import (
    EMBEDDING_MODELS,
    SearchCase,
    SearchScores,
    list_cases,
    try_model,
)
from detective_on_trial.services.archive_search import (
    EVALUATION_DATABASE,
    find_facts,
    open_archive,
)
from detective_on_trial.services.database import open_database
from detective_on_trial.services.model_client import (
    MODELS,
    ModelClient,
    ModelError,
    Price,
    RecordCall,
    UnusableAnswerError,
    read_price,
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
    names = list(dict.fromkeys(entry["model"] for entry in MODELS))
    parser.add_argument("--model", choices=names, default=names[0], help="modelo que decide")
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
        spent = f"Gastado: {_format_cost(costs)}\n"
        parser.exit(1, _explain_database_failure(error) + spent)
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


def evaluate_model() -> None:
    parser = ArgumentParser(description="Evalúa un modelo con las 12 peticiones. Gasta dinero.")
    parser.add_argument("model", help="modelo que decide")
    parser.add_argument("effort", help="cuánto razona antes de contestar (reasoning effort)")
    parser.add_argument(
        "--times", type=int, choices=range(1, 6), default=1, help="cuántas veces se repiten las 12"
    )
    options = parser.parse_args()
    if {"model": options.model, "effort": options.effort} not in MODELS:
        known = "\n".join(f"  {entry['model']} {entry['effort']}" for entry in MODELS)
        parser.error(f"no está en la lista MODELS de model_client.py. Elige una:\n{known}")
    # On Windows, a file cannot hold the symbols of the report.
    cast(TextIOWrapper, sys.stdout).reconfigure(errors="replace")
    try:
        settings = load_settings()
        with open_database(settings.database_url.get_secret_value()) as connection:
            spending_tracker = SpendingTracker(connection, "evaluation")
            spending_tracker.check_limit()
            remaining = spending_tracker.remaining_this_month()
            price = read_price(options.model, settings.openrouter_api_key)
            create_model = partial(
                ModelClient,
                options.model,
                settings.openrouter_api_key,
                reasoning_effort=options.effort,
            )
            try:
                # The library keeps its connection open, and it only works inside the same loop.
                with asyncio.Runner() as runner:
                    tokens = runner.run(count_tokens(create_model(spending_tracker.record_call)))
                    if not _confirm_evaluation(
                        options, price, tokens, spending_tracker.remaining_this_month()
                    ):
                        print("No se ha lanzado nada.")
                        return
                    client = Client(api_key=settings.langsmith_api_key.get_secret_value())
                    if corrected := upload_dataset(client):
                        print(f"Corregidas en LangSmith: {', '.join(corrected)}.")
                        print("Las evaluaciones de antes se hicieron con la versión vieja.")
                    result = runner.run(_evaluate(client, options, create_model, spending_tracker))
                show_report(result)
                print(f"Notas en LangSmith: {result.address}")
            finally:
                spent = remaining - spending_tracker.remaining_this_month()
                print(f"Gastado: {_format_cost([spent])}")
    except (SettingsError, SpendingLimitError, *MODEL_ERRORS) as error:
        parser.exit(1, f"{error}\n")
    except psycopg.Error as error:
        parser.exit(1, _explain_database_failure(error))
    except KeyboardInterrupt:
        parser.exit(1, "Evaluación cortada. Sus notas no valen: faltan peticiones.\n")
    except LangSmithError as error:
        parser.exit(1, _explain_langsmith_failure(error))
    except (*SEARCH_ERRORS, ExceptionGroup) as error:
        parser.exit(
            1,
            "No se ha podido evaluar. Si falla la búsqueda, prueba antes con show-search.\n"
            f"Error recibido: {error!r}\n",
        )


def compare_searches() -> None:
    parser = ArgumentParser(
        description="Compara modelos de búsqueda con las búsquedas que ya hizo la detective. "
        "Es gratis. La primera vez descarga unos 0,9 GB."
    )
    parser.parse_args()
    # On Windows, a file cannot hold every character of the report.
    cast(TextIOWrapper, sys.stdout).reconfigure(errors="replace")
    try:
        cases = asyncio.run(_load_cases(connect_to_langsmith()))
        if not cases:
            parser.exit(1, "No hay búsquedas en LangSmith. Lanza antes evaluate-model.\n")
        comparison = asyncio.run(_try_models(cases))
        show_search_comparison(cases, comparison)
    except SettingsError as error:
        parser.exit(1, f"{error}\n")
    except (LangSmithError, APIError) as error:
        parser.exit(1, _explain_langsmith_failure(error))
    except (*SEARCH_ERRORS, ExceptionGroup) as error:
        parser.exit(
            1,
            "No se ha podido comparar. Si se ha cortado una descarga, vuelve a lanzarlo.\n"
            f"Error recibido: {error!r}\n",
        )


def compare_models() -> None:
    parser = ArgumentParser(
        description="Compara los modelos con su última evaluación, leída de LangSmith. Es gratis."
    )
    parser.parse_args()
    # On Windows, a file cannot hold the symbols of the report.
    cast(TextIOWrapper, sys.stdout).reconfigure(errors="replace")
    try:
        experiments = pick_latest(asyncio.run(load_experiments(connect_to_langsmith())))
    except SettingsError as error:
        parser.exit(1, f"{error}\n")
    except (LangSmithError, APIError) as error:
        parser.exit(1, _explain_langsmith_failure(error))
    if not experiments:
        parser.exit(1, "No hay evaluaciones completas. Lanza antes evaluate-model.\n")
    show_model_comparison(experiments)


def _explain_database_failure(error: psycopg.Error) -> str:
    # Only the reason: the whole message can carry connection details.
    reason = error.diag.message_primary or type(error).__name__
    return f"Falla la base de datos. Mira «Si algo falla» en README.md.\nError recibido: {reason}\n"


def _explain_langsmith_failure(error: Exception) -> str:
    return (
        "No se puede usar LangSmith. Comprueba LANGSMITH_API_KEY en .env.\n"
        f"Error recibido: {type(error).__name__}\n"
    )


def connect_to_langsmith() -> Client:
    return Client(api_key=load_settings().langsmith_api_key.get_secret_value())


async def _load_cases(client: Client) -> list[SearchCase]:
    return list_cases(await load_answers(client))


async def _try_models(cases: list[SearchCase]) -> list[SearchScores]:
    comparison: list[SearchScores] = []
    for model in EMBEDDING_MODELS:
        print(f"Probando {model}...", flush=True)
        comparison.append(await try_model(model, cases))
    return comparison


def _confirm_evaluation(options: Namespace, price: Price, tokens: int, remaining: Decimal) -> bool:
    requests = len(load_requests())
    answers = requests * options.times
    usual_cost, max_cost = (answers * cost for cost in estimate_cost(price, tokens))
    rounds = "1 vez" if options.times == 1 else f"{options.times} veces"
    model = short_name(options.model)
    turn_on_colors()
    print(f"\n{paint('Qué va a pasar', 'title')}")
    print(f"  La detective resolverá las {requests} peticiones del caso, {rounds} cada una.")
    print(f"  Modelo: {options.model}. Cuánto razona antes de contestar: {options.effort}.")
    print("  Después verás sus notas, comparadas con las soluciones.")
    print(f"\n{paint('Cuánto puede costar', 'title')}")
    print(f"  Lo normal:  {paint(f'unos {_round_cost(usual_cost)}', 'important')}")
    print(
        f"  Como mucho: {paint(f'unos {_round_cost(max_cost)}', 'important')}, "
        "si da todas las vueltas posibles"
    )
    print("    No cuenta las llamadas que se repitan por un fallo. De las que se cortan")
    print("    por tardar demasiado, OpenRouter no nos dice el precio.")
    print(f"  Este mes te quedan {paint(_round_cost(remaining), 'important')}.")
    print(f"  {_compare_cost(usual_cost, answers * REFERENCE_COST_PER_REQUEST)}")
    print(f"\n{paint('De dónde sale', 'title')}")
    print("  Los modelos cobran por ficha (token), que es un trozo de texto.")
    read, written = (_round_cost(it * 1_000_000) for it in (price.prompt, price.completion))
    print(f"  Este cobra {read} por cada millón que lee y {written} por cada millón que escribe.")
    print("  Cada modelo corta el mismo texto en más o menos fichas.")
    count = paint(f"{tokens} fichas", "important")
    print(f"  Le hemos mandado un texto de prueba, y {model} lo corta en {count}.")
    print(paint(f"  (Referencia: {REFERENCE_MODEL} lo corta en {REFERENCE_TOKENS}.)", "grey"))
    print("  La cuenta completa está en README.md, en «Cómo funciona evaluate-model».")
    if max_cost > remaining:
        raise SpendingLimitError("No cabe en lo que queda del mes, así que no empieza.")
    return input("\n¿Lo lanzo? (s/n) ").strip().lower() == "s"


def _compare_cost(usual_cost: Decimal, reference: Decimal) -> str:
    """Says if it is expensive: a cost alone means nothing to who has never launched one."""
    times = usual_cost / reference
    usual = f"Lo normal con {REFERENCE_MODEL} son unos {_round_cost(reference)}"
    if times > Decimal("1.25"):
        less = f"{times:.1f}".replace(".", ",")
        return paint(f"(Es caro. {usual}, {less} veces menos.)", "bad")
    verdict = "Es barato" if times < Decimal("0.8") else "No es barato"
    return paint(f"({verdict}. {usual}.)", "grey")


def _round_cost(cost: Decimal) -> str:
    return f"{cost:.2f} $".replace(".", ",")


async def _evaluate(
    client: Client,
    options: Namespace,
    create_model: Callable[[RecordCall], ModelClient],
    spending_tracker: SpendingTracker,
) -> ExperimentResult:
    async with open_archive(EVALUATION_DATABASE) as session:
        target = create_target(create_model, partial(find_facts, session), spending_tracker)
        try:
            return await run_experiment(
                client, options.model, options.effort, target, options.times
            )
        except LangSmithError as error:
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
