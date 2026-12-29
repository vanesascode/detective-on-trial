from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Annotated, Any

from langchain_core.tools import BaseTool, ToolException, tool
from langgraph.prebuilt import ToolRuntime
from pydantic import Field

from detective_on_trial.case import hours_calculator
from detective_on_trial.case.case_reader import OrderType

Search = Callable[[str], Awaitable[list[str]]]


@dataclass
class ArchiveAccess:
    """What the search needs and the model must not see. It is given when the graph starts."""

    search: Search


@tool
async def search_archive(
    query: Annotated[str, Field(description="Una sola cosa, con pocas palabras")],
    runtime: ToolRuntime[ArchiveAccess, Any],
) -> str:
    """Busca en el archivo municipal de Puerto Bruma.

    Pregunta una sola cosa por búsqueda. Si necesitas varias, haz varias búsquedas a la vez.
    Devuelve siempre los 5 datos más parecidos, aunque ninguno sirva.
    """
    return "\n".join(await runtime.context.search(query))


@tool
def calculate_hours(
    order_type: Annotated[
        OrderType,
        Field(
            description="search: entrar en un sitio. read_documents: leer documentos. "
            "detention: detener a alguien"
        ),
    ],
    vehicle: Annotated[bool, Field(description="Si es un coche, una moto o una furgoneta")] = False,
    someone_lives_there: Annotated[
        bool | None, Field(description="Si alguien duerme allí de forma habitual")
    ] = None,
    minor: Annotated[bool, Field(description="Si la persona es menor de 18 años")] = False,
    banned_poison: Annotated[
        bool, Field(description="Si en el crimen se usó un veneno prohibido")
    ] = False,
    full_hours_in_station: Annotated[
        int, Field(description="Horas completas que la persona ya ha pasado en comisaría")
    ] = 0,
) -> str:
    """Calcula cuántas horas vale una orden."""
    try:
        order_hours = hours_calculator.calculate_hours(
            order_type,
            vehicle=vehicle,
            someone_lives_there=someone_lives_there,
            minor=minor,
            banned_poison=banned_poison,
            full_hours_in_station=full_hours_in_station,
        )
    except ValueError as error:
        raise ToolException(str(error)) from error
    return order_hours.model_dump_json()


TOOLS: list[BaseTool] = [search_archive, calculate_hours]
