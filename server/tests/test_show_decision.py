import asyncio
import io
import sys
from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager
from decimal import Decimal
from functools import partial

import psycopg
import pytest
from conftest import TEST_SCHEMA
from fake_model import DECISION, FakeModel, asks_for
from langchain_core.messages import AIMessage
from psycopg.rows import DictRow
from pydantic import SecretStr

from detective_on_trial import terminal
from detective_on_trial.services.database import open_database
from detective_on_trial.services.model_client import MODELS, ModelError, RecordCall
from detective_on_trial.services.spending_tracker import SpendingTracker


@pytest.fixture
def connection(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> Generator[psycopg.Connection[DictRow]]:
    monkeypatch.setattr(terminal, "open_database", partial(open_database, schema=TEST_SCHEMA))
    monkeypatch.setattr(sys, "argv", ["show-decision", "12"])
    with open_database(database_url, TEST_SCHEMA) as connection:
        connection.execute("DROP TABLE IF EXISTS model_calls")
        yield connection


@pytest.fixture
def archive(monkeypatch: pytest.MonkeyPatch) -> None:
    @asynccontextmanager
    async def open_archive() -> AsyncGenerator[None]:
        # Like the real one, it hides in a group whatever fails inside.
        async with asyncio.TaskGroup():
            yield

    async def find_facts(_session: None, query: str) -> list[str]:
        return [f"Un dato sobre {query}."]

    monkeypatch.setattr(terminal, "open_archive", open_archive)
    monkeypatch.setattr(terminal, "find_facts", find_facts)


def use_model(monkeypatch: pytest.MonkeyPatch, model: FakeModel) -> None:
    def connect(name: str, _api_key: SecretStr, record_call: RecordCall) -> FakeModel:
        record_call("announce", name, Decimal("0.0012"), 1.5)
        record_call("decide", name, Decimal("0.0030"), 1.5)
        return model

    monkeypatch.setattr(terminal, "ModelClient", connect)


@pytest.mark.usefixtures("archive")
def test_shows_every_step_the_decision_and_the_cost(
    connection: psycopg.Connection[DictRow],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    detention = {"order_type": "detention", "banned_poison": True, "full_hours_in_station": 5}
    calls = asks_for(("search_archive", {"query": "la velarina"}), ("calculate_hours", detention))
    use_model(monkeypatch, FakeModel([calls, AIMessage("Ya está.")]))
    terminal.show_decision()
    output = capsys.readouterr().out
    shown = [
        "| announce |",
        "Detective: Comisaria, quiero entrar",
        "Busco «la velarina» en el archivo",
        "1. Un dato sobre la velarina.",
        "Total: 67 horas",
        "Razonamiento: Bruno vive en ese barco",
        "Detective: Al final no voy.",
        "Decisión: keep_investigating · Horas: 0 · Artículos: REG-01, REG-05",
        f"{MODELS[0]['model']} · 0 segundos · 0,0042 $",
    ]
    places = [output.find(text) for text in shown]
    assert -1 not in places
    assert places == sorted(places)
    saved = connection.execute("SELECT source, step, cost FROM model_calls ORDER BY id").fetchall()
    assert saved == [
        {"source": "terminal", "step": "announce", "cost": Decimal("0.0012")},
        {"source": "terminal", "step": "decide", "cost": Decimal("0.0030")},
    ]


def test_at_the_limit_no_model_is_called_and_it_says_why(
    connection: psycopg.Connection[DictRow],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def connect(*_arguments: object) -> None:
        pytest.fail("a model has been called")

    monkeypatch.setattr(terminal, "ModelClient", connect)
    SpendingTracker(connection, "game").record_call("agent", MODELS[0]["model"], Decimal(10), 1.5)
    with pytest.raises(SystemExit) as stopped:
        terminal.show_decision()
    assert stopped.value.code == 1
    assert "límite de este mes: 10 $" in capsys.readouterr().err


@pytest.mark.usefixtures("archive", "connection")
def test_a_failure_says_why_and_what_was_spent(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_model(monkeypatch, FakeModel([AIMessage("Ya está.")], [ModelError("no ha contestado")]))
    with pytest.raises(SystemExit):
        terminal.show_decision()
    assert "no ha contestado\nGastado: 0,0042 $" in capsys.readouterr().err


@pytest.mark.usefixtures("archive", "connection")
def test_a_database_failure_halfway_is_not_blamed_on_the_search(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    failure = psycopg.errors.UndefinedColumn("no such column")
    use_model(monkeypatch, FakeModel([AIMessage("Ya está.")], [failure]))
    with pytest.raises(SystemExit):
        terminal.show_decision()
    error = capsys.readouterr().err
    assert "Falla la base de datos" in error
    assert "UndefinedColumn" in error
    assert "Gastado: 0,0042 $" in error


@pytest.mark.usefixtures("archive", "connection")
@pytest.mark.parametrize(
    ("failure", "message"),
    [
        (AssertionError("wrong order"), "Ha fallado algo que no esperábamos"),
        (RuntimeError("the search is down"), "No se ha podido buscar en el archivo"),
    ],
    ids=["unexpected", "search"],
)
def test_only_a_search_failure_is_blamed_on_the_search(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    failure: Exception,
    message: str,
) -> None:
    use_model(monkeypatch, FakeModel([AIMessage("Ya está.")], [failure]))
    with pytest.raises(SystemExit):
        terminal.show_decision()
    error = capsys.readouterr().err
    assert message in error
    assert str(failure) in error
    assert "Gastado: 0,0042 $" in error


@pytest.mark.usefixtures("connection")
def test_an_archive_that_does_not_open_is_a_search_failure(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    @asynccontextmanager
    async def open_archive() -> AsyncGenerator[None]:
        async with asyncio.TaskGroup():
            raise ConnectionError("the server does not start")
        yield

    monkeypatch.setattr(terminal, "open_archive", open_archive)
    use_model(monkeypatch, FakeModel([]))
    with pytest.raises(SystemExit):
        terminal.show_decision()
    assert "No se ha podido buscar en el archivo" in capsys.readouterr().err


@pytest.mark.usefixtures("archive", "connection")
def test_searches_asked_for_at_once_are_shown_together_and_each_list_under_its_query(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    at_once = asks_for(
        ("search_archive", {"query": "Tarsis"}), ("search_archive", {"query": "la velarina"})
    )
    later = asks_for(("search_archive", {"query": "El Alcotán"}), turn=1)
    use_model(monkeypatch, FakeModel([at_once, later, AIMessage("Ya está.")]))
    terminal.show_decision()
    lines = [line.strip() for line in capsys.readouterr().out.splitlines()]
    first = lines.index("Busco «Tarsis» en el archivo")
    assert lines[first : first + 9] == [
        "Busco «Tarsis» en el archivo",
        "Busco «la velarina» en el archivo",
        "«Tarsis»",
        "1. Un dato sobre Tarsis.",
        "«la velarina»",
        "1. Un dato sobre la velarina.",
        "Busco «El Alcotán» en el archivo",
        "«El Alcotán»",
        "1. Un dato sobre El Alcotán.",
    ]


@pytest.mark.usefixtures("archive", "connection")
def test_a_character_that_the_output_cannot_write_does_not_lose_the_decision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # What Windows uses when the output goes to a file.
    file = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(file, encoding="cp1252"))
    decision = DECISION.model_copy(update={"message": "Barco → muelle."})
    use_model(monkeypatch, FakeModel([AIMessage("Ya está.")], [decision]))
    terminal.show_decision()
    sys.stdout.flush()
    assert "Barco ? muelle." in file.getvalue().decode("cp1252")
