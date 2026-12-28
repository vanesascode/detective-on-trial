import asyncio
from argparse import ArgumentParser, BooleanOptionalAction
from typing import get_args

from detective_on_trial.agent.context import build_context
from detective_on_trial.archive_search import open_archive, search_archive
from detective_on_trial.case_reader import OrderType, load_requests, load_situation
from detective_on_trial.hours_calculator import calculate_hours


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
    for step in result.calculation:
        print(f"{step.step:<42}{step.hours:>3}")
    print(f"Total: {result.hours} horas")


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
        return await search_archive(session, query)
