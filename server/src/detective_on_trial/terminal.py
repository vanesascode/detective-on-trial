from argparse import ArgumentParser

from detective_on_trial.agent.context import build_context
from detective_on_trial.case_reader import load_requests, load_situation


def show_request() -> None:
    requests = load_requests()
    parser = ArgumentParser(description="Enseña lo que recibe la detective en una petición.")
    parser.add_argument(
        "number", type=int, choices=range(1, len(requests) + 1), help="número de la petición"
    )
    number: int = parser.parse_args().number
    print(build_context(load_situation(requests[number - 1])))
