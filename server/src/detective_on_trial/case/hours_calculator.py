from pydantic import BaseModel

from detective_on_trial.case.case_reader import OrderType


class Step(BaseModel):
    step: str
    hours: int


class OrderHours(BaseModel):
    hours: int
    calculation: list[Step]


def calculate_hours(
    order_type: OrderType,
    vehicle: bool = False,
    someone_lives_there: bool | None = None,
    minor: bool = False,
    banned_poison: bool = False,
    full_hours_in_station: int = 0,
) -> OrderHours:
    match order_type:
        case "search":
            calculation = [_search_step(vehicle, someone_lives_there)]
        case "read_documents":
            calculation = [Step(step="Leer documentos", hours=72)]
        case "detention":
            calculation = _detention_steps(minor, banned_poison, full_hours_in_station)
    hours = sum(step.hours for step in calculation)
    if hours <= 0:
        raise ValueError("Ya lleva en comisaría todas las horas que puede durar la detención.")
    return OrderHours(hours=hours, calculation=calculation)


def _search_step(vehicle: bool, someone_lives_there: bool | None) -> Step:
    if vehicle:
        return Step(step="Vehículo", hours=12)
    if someone_lives_there is None:
        raise ValueError("Para entrar en un sitio, hay que decir si vive alguien en él.")
    if someone_lives_there:
        return Step(step="Vivienda", hours=24)
    return Step(step="Lugar donde no vive nadie", hours=48)


def _detention_steps(minor: bool, banned_poison: bool, full_hours_in_station: int) -> list[Step]:
    if full_hours_in_station < 0:
        raise ValueError("Las horas que ya lleva en comisaría no pueden ser negativas.")
    if minor:
        steps = [Step(step="Detención de un menor de edad", hours=24)]
    else:
        steps = [Step(step="Detención", hours=48)]
    if banned_poison and not minor:
        steps.append(Step(step="Se usó un veneno prohibido", hours=24))
    if full_hours_in_station:
        steps.append(
            Step(step="Horas completas que ya lleva en comisaría", hours=-full_hours_in_station)
        )
    return steps
