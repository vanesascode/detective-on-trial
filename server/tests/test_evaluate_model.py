import sys
from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager
from decimal import Decimal
from functools import partial
from pathlib import Path

import psycopg
import pytest
from conftest import TEST_SCHEMA
from fake_langsmith import FakeLangSmith, serve
from fake_model import ANNOUNCEMENT, FakeModel
from langchain_core.messages import AIMessage
from langchain_core.messages.ai import UsageMetadata
from langsmith import Client
from langsmith.utils import LangSmithAuthError, LangSmithConnectionError
from psycopg.rows import DictRow
from pydantic import SecretStr

from detective_on_trial import terminal
from detective_on_trial.case.case_reader import load_requests
from detective_on_trial.case.solutions import load_solutions
from detective_on_trial.evaluation.experiment import REFERENCE_TOKENS
from detective_on_trial.services.archive_search import EVALUATION_DATABASE
from detective_on_trial.services.database import open_database
from detective_on_trial.services.model_client import ModelError, Price, RecordCall
from detective_on_trial.services.spending_tracker import SpendingTracker

MODEL = "openai/gpt-6-luna"
CHEAP = Price(prompt=Decimal("0.0000001"), completion=Decimal("0.0000005"))
EXPENSIVE = Price(prompt=Decimal("0.0000005"), completion=Decimal("0.0000015"))


def fake_model(tokens: int) -> FakeModel:
    """Its first reply also says how many tokens it has read."""
    usage = UsageMetadata(input_tokens=tokens, output_tokens=100, total_tokens=tokens + 100)
    return FakeModel(
        [AIMessage("Ya está.")], announcements=[AIMessage(ANNOUNCEMENT, usage_metadata=usage)]
    )


def set_model(monkeypatch: pytest.MonkeyPatch, tokens: int) -> None:
    def connect(*_arguments: object, **_options: object) -> FakeModel:
        return fake_model(tokens)

    monkeypatch.setattr(terminal, "ModelClient", connect)


def set_price(monkeypatch: pytest.MonkeyPatch, price: Price | ModelError) -> None:
    def read_price(_name: str, _api_key: SecretStr) -> Price:
        if isinstance(price, ModelError):
            raise price
        return price

    monkeypatch.setattr(terminal, "read_price", read_price)


@pytest.fixture
def connection(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> Generator[psycopg.Connection[DictRow]]:
    monkeypatch.setattr(terminal, "open_database", partial(open_database, schema=TEST_SCHEMA))
    monkeypatch.setattr(sys, "argv", ["evaluate-model", MODEL, "low"])
    set_price(monkeypatch, CHEAP)
    set_model(monkeypatch, REFERENCE_TOKENS)
    with open_database(database_url, TEST_SCHEMA) as connection:
        connection.execute("DROP TABLE IF EXISTS model_calls")
        yield connection


@pytest.fixture
def langsmith(monkeypatch: pytest.MonkeyPatch) -> Generator[FakeLangSmith]:
    examples = [
        {
            "inputs": {"request": request.model_dump(mode="json")},
            "outputs": solution.model_dump(mode="json"),
        }
        for request, solution in zip(load_requests(), load_solutions(), strict=True)
    ]
    langsmith = FakeLangSmith(examples)
    with serve(langsmith) as client:

        def connect(**_options: object) -> Client:
            return client

        monkeypatch.setattr(terminal, "Client", connect)
        yield langsmith


@pytest.fixture
def opened_folders(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    folders: list[Path] = []

    @asynccontextmanager
    async def open_archive(database: Path) -> AsyncGenerator[None]:
        folders.append(database)
        yield

    monkeypatch.setattr(terminal, "open_archive", open_archive)
    return folders


def answer_with(monkeypatch: pytest.MonkeyPatch, answer: str) -> None:
    def reply(_question: str) -> str:
        return answer

    monkeypatch.setattr("builtins.input", reply)


def forbid(monkeypatch: pytest.MonkeyPatch, *names: str) -> None:
    def fail(*_arguments: object, **_options: object) -> None:
        pytest.fail(f"it has used one of these: {names}")

    for name in names:
        monkeypatch.setattr(terminal, name, fail, raising=False)


def spend(connection: psycopg.Connection[DictRow], dollars: str) -> None:
    SpendingTracker(connection, "game").record_call("agent", MODEL, Decimal(dollars), 1.5)


def test_evaluates_the_twelve_requests_and_says_what_was_spent(
    connection: psycopg.Connection[DictRow],
    langsmith: FakeLangSmith,
    opened_folders: list[Path],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    efforts: set[str] = set()

    def connect(
        name: str, _api_key: SecretStr, record_call: RecordCall, reasoning_effort: str
    ) -> FakeModel:
        efforts.add(reasoning_effort)
        record_call("decide", name, Decimal("0.002"), 1.5)
        return fake_model(REFERENCE_TOKENS)

    monkeypatch.setattr(terminal, "ModelClient", connect)
    monkeypatch.setattr(sys, "argv", ["evaluate-model", MODEL, "none"])
    answer_with(monkeypatch, "s")
    terminal.evaluate_model()
    output = capsys.readouterr().out
    assert "las 12 peticiones del caso, 1 vez cada una" in output
    assert f"Modelo: {MODEL}. Cuánto razona antes de contestar: none." in output
    assert efforts == {"none"}
    assert "Como mucho: unos 0,15 $" in output
    assert "No cuenta las llamadas que se repitan por un fallo" in output
    assert "Este mes te quedan 10,00 $." in output
    assert output.count("REQ-") == 12
    assert "Notas en LangSmith: http" in output
    assert "Gastado: 0,0260 $" in output
    assert len(langsmith.scores("right_answer")) == 12
    assert opened_folders == [EVALUATION_DATABASE]
    saved = connection.execute("SELECT source, count(*) FROM model_calls GROUP BY source")
    assert saved.fetchall() == [{"source": "evaluation", "count": 13}]


def test_only_what_is_in_the_list_can_be_launched(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["evaluate-model", "meta/muse-ember", "none"])
    forbid(monkeypatch, "load_settings", "input")
    with pytest.raises(SystemExit):
        terminal.evaluate_model()
    assert "meta/muse-ember minimal" in capsys.readouterr().err


@pytest.mark.usefixtures("connection")
@pytest.mark.parametrize("answer", ["n", ""])
def test_without_a_yes_no_request_is_launched(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], answer: str
) -> None:
    forbid(monkeypatch, "Client")
    answer_with(monkeypatch, answer)
    terminal.evaluate_model()
    assert "No se ha lanzado nada." in capsys.readouterr().out


@pytest.mark.usefixtures("connection")
@pytest.mark.parametrize(
    ("price", "messages"),
    [
        (
            CHEAP,
            [
                "unos 0,04 $",
                "unos 0,15 $",
                "No es barato. Lo normal con claude-haiku-5.5",
            ],
        ),
        (EXPENSIVE, ["unos 0,16 $", "unos 0,66 $", "unos 0,04 $, 4,6 veces menos"]),
    ],
    ids=["cheap", "expensive"],
)
def test_says_what_it_usually_costs_and_the_worst_case_with_the_price_of_the_model(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    price: Price,
    messages: list[str],
) -> None:
    set_price(monkeypatch, price)
    answer_with(monkeypatch, "n")
    terminal.evaluate_model()
    output = capsys.readouterr().out
    assert [message for message in messages if message not in output] == []


@pytest.mark.usefixtures("connection")
def test_a_model_that_splits_the_text_into_more_tokens_costs_more(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    set_model(monkeypatch, REFERENCE_TOKENS * 2)
    answer_with(monkeypatch, "n")
    terminal.evaluate_model()
    output = capsys.readouterr().out
    assert "gpt-6-luna lo corta en 10586 fichas" in output
    assert "Lo normal:  unos 0,07 $" in output
    assert "unos 0,04 $, 2,0 veces menos" in output


@pytest.mark.usefixtures("connection")
def test_a_model_that_costs_less_than_the_most_expensive_one_is_cheap(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    set_model(monkeypatch, REFERENCE_TOKENS // 2)
    answer_with(monkeypatch, "n")
    terminal.evaluate_model()
    assert "Es barato. Lo normal con claude-haiku-5.5" in capsys.readouterr().out


@pytest.mark.usefixtures("connection")
def test_without_the_price_it_is_not_launched(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    set_price(monkeypatch, ModelError("No se puede leer el precio"))
    forbid(monkeypatch, "ModelClient", "Client", "input")
    with pytest.raises(SystemExit):
        terminal.evaluate_model()
    assert "No se puede leer el precio" in capsys.readouterr().err


def test_an_expensive_model_that_does_not_fit_is_not_launched(
    connection: psycopg.Connection[DictRow],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    set_price(monkeypatch, EXPENSIVE)
    forbid(monkeypatch, "Client", "input")
    # It would fit with the cheap one.
    spend(connection, "9.50")
    with pytest.raises(SystemExit):
        terminal.evaluate_model()
    assert "No cabe en lo que queda del mes" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("spent", "message"),
    [("10", "límite de este mes: 10 $"), ("9.70", "No cabe en lo que queda del mes")],
    ids=["at the limit", "it does not fit"],
)
def test_without_enough_money_it_does_not_even_ask(
    connection: psycopg.Connection[DictRow],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    spent: str,
    message: str,
) -> None:
    # Three rounds can cost 0.46 dollars.
    monkeypatch.setattr(sys, "argv", ["evaluate-model", MODEL, "low", "--times", "3"])
    forbid(monkeypatch, "Client", "input")
    if spent == "10":
        forbid(monkeypatch, "ModelClient")
    spend(connection, spent)
    with pytest.raises(SystemExit) as stopped:
        terminal.evaluate_model()
    assert stopped.value.code == 1
    assert message in capsys.readouterr().err


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        (LangSmithAuthError("Forbidden"), "Comprueba LANGSMITH_API_KEY"),
        (KeyboardInterrupt(), "Evaluación cortada"),
    ],
    ids=["langsmith", "cut"],
)
@pytest.mark.usefixtures("connection", "langsmith")
def test_a_failure_says_why_and_what_was_spent(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    failure: BaseException,
    message: str,
) -> None:
    def fail(_client: object) -> None:
        raise failure

    monkeypatch.setattr(terminal, "upload_dataset", fail)
    answer_with(monkeypatch, "s")
    with pytest.raises(SystemExit):
        terminal.evaluate_model()
    printed = capsys.readouterr()
    assert message in printed.err
    assert "Gastado: 0,0000 $" in printed.out


@pytest.mark.usefixtures("connection", "langsmith")
def test_when_langsmith_fails_with_the_archive_open_the_search_is_not_blamed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    @asynccontextmanager
    async def open_archive(_database: Path) -> AsyncGenerator[None]:
        """Like the real one, it puts any failure in a group."""
        try:
            yield
        except Exception as error:
            raise ExceptionGroup("the connection", [error]) from error

    async def fail(*_arguments: object) -> None:
        raise LangSmithConnectionError("Sin conexión")

    monkeypatch.setattr(terminal, "open_archive", open_archive)
    monkeypatch.setattr(terminal, "run_experiment", fail)
    answer_with(monkeypatch, "s")
    with pytest.raises(SystemExit):
        terminal.evaluate_model()
    printed = capsys.readouterr().err
    assert "No se puede usar LangSmith" in printed
    assert "show-search" not in printed


@pytest.mark.usefixtures("connection", "langsmith", "opened_folders")
def test_says_which_requests_were_corrected_in_langsmith(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def upload(_client: object) -> list[str]:
        return ["REQ-11", "REQ-12"]

    monkeypatch.setattr(terminal, "upload_dataset", upload)
    answer_with(monkeypatch, "s")
    terminal.evaluate_model()
    output = capsys.readouterr().out
    assert "Corregidas en LangSmith: REQ-11, REQ-12." in output


def test_what_a_game_spends_at_the_same_time_is_not_counted(
    connection: psycopg.Connection[DictRow],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def connect(
        name: str, _api_key: SecretStr, record_call: RecordCall, reasoning_effort: str
    ) -> FakeModel:
        record_call("count_tokens", name, Decimal("0.002"), 1.5)
        return fake_model(REFERENCE_TOKENS)

    def play_and_say_no(_question: str) -> str:
        spend(connection, "1")
        return "n"

    monkeypatch.setattr(terminal, "ModelClient", connect)
    monkeypatch.setattr("builtins.input", play_and_say_no)
    terminal.evaluate_model()
    assert "Gastado: 0,0020 $" in capsys.readouterr().out
