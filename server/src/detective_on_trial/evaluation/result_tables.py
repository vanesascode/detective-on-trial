"""The tables that show the results of the evaluations."""

import os
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from statistics import mean, median
from typing import Literal

from detective_on_trial.case.scoring import AnswerScore, list_hits, score_answer, score_run
from detective_on_trial.evaluation.experiment import (
    ExperimentResult,
    RequestAnswer,
    SavedExperiment,
)
from detective_on_trial.evaluation.search_comparison import SearchCase, SearchScores

# ANSI codes: the terminal does not show them, it changes the color of what comes after.
COLORS = {
    "title": "1;94",
    "important": "1;95",
    "good": "92",
    "bad": "91",
    "warning": "93",
    "grey": "90",
}
Style = Literal["title", "important", "good", "bad", "warning", "grey"]

DECISIONS = {
    "request_order": "Pedir la orden",
    "keep_investigating": "Todavía no",
    "drop_order": "Está prohibido",
}
MEANINGS = {
    "accuracy": "acierta la decisión y también las horas",
    "decision_accuracy": "acierta la decisión, sin mirar las horas",
    "precision": "de las órdenes que pidió, cuántas había que pedir",
    "recall": "de las órdenes que había que pedir, cuántas pidió",
    "found_fact": "encontró en el archivo el dato que hacía falta",
    "cited_articles": "citó todos los artículos de la solución",
}
GUIDE = {
    "accuracy": "Si es baja, se equivoca en la decisión o en las horas.",
    "decision_accuracy": "Si es más alta que accuracy, decide bien pero calcula mal las horas.",
    "precision": "Si es baja, se pasa: pide órdenes que no debía. Es la que más importa.",
    "recall": "Si es baja, se queda corta: no pide órdenes que sí tocaban.",
    "found_fact": "Si es baja, falla la búsqueda. Solo cuenta si hacía falta un dato.",
    "cited_articles": "Si es baja, no dice en qué artículos se apoya. No cambia el acierto.",
}
# The most important ones for choosing a model go first.
COMPARED_RATES = (
    "precision",
    "accuracy",
    "decision_accuracy",
    "recall",
    "found_fact",
    "cited_articles",
)
# To play with it, a model has to answer in this time at least 11 of every 12 requests.
MAX_SECONDS = 15
MODEL_WIDTH = 20


def show_report(result: ExperimentResult) -> None:
    turn_on_colors()
    _show_answers(result.answers)
    _show_scores(result.answers)
    _show_guide()


def show_search_comparison(cases: Sequence[SearchCase], comparison: Sequence[SearchScores]) -> None:
    turn_on_colors()
    print(f"\n{paint('Qué buscador encuentra mejor los datos', 'title')}\n")
    print(paint(f"  {'Modelo':<40}{'Lo encuentra':<15}{'Puesto medio':<15}Tiempo", "grey"))
    for scores in comparison:
        found = [place for place in scores.places if place]
        count = paint(
            f"{f'{len(found)} de {len(cases)}':<15}",
            "good" if len(found) == len(cases) else "warning",
        )
        place = _format_number(mean(found), 1) if found else "-"
        seconds = "-" if scores.seconds is None else f"{_format_number(scores.seconds, 2)} s"
        print(f"  {short_name(scores.embedding_model):<40}{count}{place:<15}{seconds}")

    print(f"\n{paint('Datos que no encuentra', 'title')}\n")
    for scores in comparison:
        missed = [
            f"{case.request_id} ({case.need.strip(': ')})"
            for case, place in zip(cases, scores.places, strict=True)
            if place is None
        ]
        print(f"  {short_name(scores.embedding_model)}: {', '.join(missed) or 'ninguno'}")

    print(f"\n{paint('Cómo se lee', 'title')}\n")
    print("  Lo encuentra   el dato sale entre los 5 primeros en alguna búsqueda de la petición.")
    print("  Puesto medio   1,0 es lo mejor: el dato sale siempre el primero.")
    print("  Tiempo         lo que tarda una búsqueda (mediana).")
    print("  Con tan pocos datos, uno de diferencia puede ser casualidad.\n")


def show_model_comparison(experiments: Sequence[SavedExperiment]) -> None:
    turn_on_colors()
    print(f"\n{paint('Los modelos, uno al lado del otro', 'title')}\n")
    _show_models(experiments)
    for rate in COMPARED_RATES:
        _show_row(rate, experiments, lambda answers, rate=rate: _describe_rate(rate, answers))
    print()
    _show_row("Se pasa (overreach)", experiments, _count_overreach)
    _show_row("Se queda corta (shortfall)", experiments, _count_shortfall)
    _show_row("Sin respuesta", experiments, _count_unanswered)
    print()
    _show_row(f"En {MAX_SECONDS} s o menos", experiments, _count_in_time)
    _show_row("Tiempo (mediana)", experiments, _describe_speed)
    _show_row("Coste (llm_cost)", experiments, _describe_cost)
    _show_row("Peticiones", experiments, lambda answers: (str(len(answers)), None))
    if any(answer.output is None for it in experiments for answer in it.answers):
        note = "El coste no cuenta las peticiones sin respuesta: no se sabe cuánto gastaron."
        print(f"\n  {paint(note, 'warning')}")
    if len({len(experiment.answers) for experiment in experiments}) > 1:
        warning = "No han contestado las mismas peticiones, así que no se pueden comparar bien."
        print(f"\n  {paint(warning, 'warning')}")

    print(f"\n{paint('Cada petición, con una marca por vuelta', 'title')}\n")
    _show_models(experiments)
    for request_id in sorted({it.solution.request_id for e in experiments for it in e.answers}):
        _show_rounds(request_id, experiments)
    print("\n  ✅ acierta la decisión y las horas   ❌ falla   ➖ sin respuesta")

    print(f"\n{paint('Cómo se elige', 'title')}\n")
    print(f"  1. Solo valen los que contestan en {MAX_SECONDS} s o menos en 11 de cada 12.")
    print("  2. De esos, los que no se pasan: precision 1,00.")
    print("  3. De esos, el que falle más o menos una de cada 12: algo tiene que haber que pillar.")
    print("  Si empatan, el más barato.\n")


def _show_models(experiments: Sequence[SavedExperiment]) -> None:
    names = "".join(f"{short_name(it.model):<{MODEL_WIDTH}}" for it in experiments)
    efforts = "".join(f"{it.reasoning_effort:<{MODEL_WIDTH}}" for it in experiments)
    print(paint(f"  {'Modelo':<28}{names}", "grey"))
    print(paint(f"  {'Cuánto razona (reasoning)':<28}{efforts}", "grey"))


Cell = tuple[str, Style | None]


def _show_row(
    name: str,
    experiments: Sequence[SavedExperiment],
    describe: Callable[[list[RequestAnswer]], Cell],
) -> None:
    cells = ""
    for experiment in experiments:
        text, style = describe(experiment.answers)
        padded = f"{text:<{MODEL_WIDTH}}"
        cells += paint(padded, style) if style else padded
    print(f"  {name:<28}{cells}")


def _show_rounds(request_id: str, experiments: Sequence[SavedExperiment]) -> None:
    cells = ""
    for experiment in experiments:
        marks = [_mark(it) for it in experiment.answers if it.solution.request_id == request_id]
        # Each mark takes the space of two letters.
        cells += "".join(marks) + " " * (MODEL_WIDTH - 2 * len(marks))
    print(f"  {request_id:<28}{cells}")


def _mark(answer: RequestAnswer) -> str:
    if answer.output is None:
        return "➖"
    return "❌" if score_answer(answer.output, answer.solution).mistake else "✅"


def _score_answered(answers: list[RequestAnswer]) -> list[AnswerScore]:
    return [score_answer(it.output, it.solution) for it in answers if it.output]


def _describe_rate(rate: str, answers: list[RequestAnswer]) -> Cell:
    hits = list_hits(_score_answered(answers))[rate]
    score, style = _describe_hits(hits)
    return f"{score} ({sum(hits)} de {len(hits)})", style


def _describe_hits(hits: list[bool]) -> tuple[str, Style]:
    if not hits:
        return "-", "grey"
    return _format_number(sum(hits) / len(hits), 2), "good" if all(hits) else "warning"


def _count_overreach(answers: list[RequestAnswer]) -> Cell:
    overreach = score_run(_score_answered(answers)).overreach
    return str(overreach), "bad" if overreach else "good"


def _count_shortfall(answers: list[RequestAnswer]) -> Cell:
    shortfall = score_run(_score_answered(answers)).shortfall
    return str(shortfall), "warning" if shortfall else "good"


def _count_unanswered(answers: list[RequestAnswer]) -> Cell:
    unanswered = sum(answer.output is None for answer in answers)
    return str(unanswered), "warning" if unanswered else "good"


def _count_in_time(answers: list[RequestAnswer]) -> Cell:
    in_time = sum(it.output is not None and it.output.seconds <= MAX_SECONDS for it in answers)
    # In whole numbers, so that 33 of 36 is never lost in the decimals.
    enough = in_time * 12 >= 11 * len(answers)
    return f"{in_time} de {len(answers)}", "good" if enough else "bad"


def _describe_speed(answers: list[RequestAnswer]) -> Cell:
    seconds = [answer.output.seconds for answer in answers if answer.output]
    return (f"{_format_number(median(seconds), 1)} s", None) if seconds else ("-", "grey")


def _describe_cost(answers: list[RequestAnswer]) -> Cell:
    cost = sum(answer.output.cost for answer in answers if answer.output)
    return f"{_format_number(cost, 4)} $", None


def turn_on_colors() -> None:
    if os.name == "nt":
        # Running anything makes the old Windows console understand the colors.
        subprocess.run("", check=False, shell=True)


def short_name(model: str) -> str:
    return model.split("/")[-1]


def _show_answers(answers: list[RequestAnswer]) -> None:
    print(f"\n{paint('Petición por petición', 'title')}\n")
    print(paint(f"  {'':<10}{'La detective':<28}{'La solución':<28}Dato del archivo", "grey"))
    for answer in answers:
        solution = answer.solution
        expected = _describe_decision(solution.decision, solution.hours)
        if answer.output is None:
            mark, style, given, fact, missing = "⚠️", "warning", "Sin respuesta", "-", []
        else:
            score = score_answer(answer.output, solution)
            mark, style = ("❌", "bad") if score.mistake else ("✅", "good")
            given = _describe_decision(answer.output.decision, answer.output.hours)
            fact = _describe_search(score.found_fact)
            missing = [name for name in solution.articles if name not in answer.output.articles]
        given = paint(f"{given:<28}", style)
        print(f"  {solution.request_id} {mark} {given}{expected:<28}{fact}")
        if missing:
            print(f"  {'':<10}{paint(f'No citó {", ".join(missing)}', 'warning')}")


def _show_scores(answers: list[RequestAnswer]) -> None:
    answered = [(answer.output, answer.solution) for answer in answers if answer.output]
    hits_by_rate = list_hits([score_answer(output, solution) for output, solution in answered])
    print(f"\n{paint('Notas (lo mejor es 1,00)', 'title')}\n")
    for name, hits in hits_by_rate.items():
        rate, style = _describe_hits(hits)
        count = f"{sum(hits)} de {len(hits)}"
        print(f"  {name:<18}{paint(f'{rate:<6}', style)}{count:<10}{MEANINGS[name]}")
    if answered:
        seconds = [output.seconds for output, _ in answered]
        middle, slowest = (_format_number(value, 1) for value in (median(seconds), max(seconds)))
        print(f"\n  Tiempo por petición: {middle} s (mediana). La más lenta, {slowest} s")
    unanswered = len(answers) - len(answered)
    if unanswered:
        warning = f"{unanswered} de {len(answers)} sin respuesta: no cuentan en estas notas"
        print(f"\n  {paint(warning, 'warning')}")
        for failure, times in Counter(it.failure for it in answers if it.failure).items():
            print(f"    {'1 vez' if times == 1 else f'{times} veces'}: {failure}")


def _show_guide() -> None:
    print(f"\n{paint('Cómo se leen', 'title')}\n")
    print("  Van de 0 a 1. «4 de 5» es la cuenta de la que sale la nota: 4 / 5 = 0,80.")
    for name, meaning in GUIDE.items():
        print(f"  {name:<18}{meaning}")
    print()


def _describe_decision(decision: str, hours: int) -> str:
    # Only an order lasts some hours, but a wrong answer can also give them to another decision.
    return f"{DECISIONS[decision]}, {hours} horas" if hours else DECISIONS[decision]


def _describe_search(found_fact: bool | None) -> str:
    match found_fact:
        case True:
            return "lo encontró (hacía falta)"
        case False:
            return paint("no lo encontró (hacía falta)", "warning")
        case None:
            return paint("no hacía falta", "grey")


def _format_number(number: float, decimals: int) -> str:
    return f"{number:.{decimals}f}".replace(".", ",")


def paint(text: str, style: Style) -> str:
    """Only for a terminal: in a file, the codes would be seen."""
    return f"\033[{COLORS[style]}m{text}\033[0m" if sys.stdout.isatty() else text
