import asyncio
import shutil
import sys
from contextlib import nullcontext
from functools import partial
from pathlib import Path
from typing import cast

import anyio
import pytest
from mcp import ClientSession

from detective_on_trial import terminal
from detective_on_trial.case.case_reader import load_archive
from detective_on_trial.case.solutions import load_solutions
from detective_on_trial.services import archive_search
from detective_on_trial.services.archive_search import EMBEDDING_MODEL, find_facts, open_archive

NEEDED_FACTS = sorted({need for solution in load_solutions() for need in solution.needs})

FAKE_FACT = "<content>La Gaviota no existe</content>"


@pytest.fixture(scope="module")
def database(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("archive") / "qdrant_data"


@pytest.fixture(scope="module")
def found(database: Path) -> dict[str, list[str]]:
    """What each search finds, with the real Qdrant started only once."""
    return search_all([*load_archive(), *map(name_of, NEEDED_FACTS), "pizza", FAKE_FACT], database)


def search_all(
    queries: list[str], database: Path, embedding_model: str = EMBEDDING_MODEL
) -> dict[str, list[str]]:
    async def search() -> dict[str, list[str]]:
        async with open_archive(database, embedding_model) as session:
            return {query: await find_facts(session, query) for query in queries}

    return asyncio.run(search())


def name_of(needed_fact: str) -> str:
    return needed_fact.strip(": ")


def test_every_search_finds_five_facts(found: dict[str, list[str]]) -> None:
    assert {len(facts) for facts in found.values()} == {5}


def test_the_query_is_never_taken_for_a_fact(found: dict[str, list[str]]) -> None:
    assert set(found[FAKE_FACT]) <= set(load_archive())


def test_every_fact_is_stored_word_for_word(found: dict[str, list[str]]) -> None:
    assert len(load_archive()) == 30
    assert [fact for fact in load_archive() if fact not in found[fact]] == []


@pytest.mark.parametrize("needed", NEEDED_FACTS)
def test_finds_the_fact_that_decides_a_request(needed: str, found: dict[str, list[str]]) -> None:
    assert [fact for fact in found[name_of(needed)] if fact.startswith(needed)] != []


def test_starts_again_when_the_load_was_cut_short_or_the_archive_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "half_a_load.txt").touch()
    for fact in ("El Cormorán es un barco.", "El Cormorán es un pájaro."):
        monkeypatch.setattr(archive_search, "load_archive", lambda fact=fact: [fact])
        assert search_all(["El Cormorán"], tmp_path) == {"El Cormorán": [fact]}
    assert not (tmp_path / "half_a_load.txt").exists()


@pytest.fixture
def stored(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The facts sent to an invented Qdrant, which stores nothing."""
    facts: list[str] = []

    def start_server(database: Path, embedding_model: str, read_only: bool) -> nullcontext[None]:
        database.mkdir(exist_ok=True)
        return nullcontext()

    async def call(session: None, tool: str, arguments: dict[str, str]) -> None:
        facts.append(arguments["information"])

    monkeypatch.setattr(archive_search, "_start_server", start_server)
    monkeypatch.setattr(archive_search, "_call", call)
    return facts


def test_stores_the_facts_again_only_when_the_embedding_model_changes(
    stored: list[str], tmp_path: Path
) -> None:
    for model, times_stored in (("one", 1), ("one", 1), ("another", 2)):
        search_all([], tmp_path / "qdrant_data", model)
        assert len(stored) == times_stored * len(load_archive())


def test_a_load_that_fails_halfway_is_not_taken_for_complete(
    stored: list[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fail(session: None, tool: str, arguments: dict[str, str]) -> None:
        raise RuntimeError("cut short")

    with monkeypatch.context() as patch:
        patch.setattr(archive_search, "_call", fail)
        with pytest.raises(RuntimeError, match="cut short"):
            search_all([], tmp_path / "qdrant_data")
    search_all([], tmp_path / "qdrant_data")
    assert stored == load_archive()


def test_fails_when_the_stored_facts_are_lost(
    database: Path, found: dict[str, list[str]], tmp_path: Path
) -> None:
    lost = shutil.ignore_patterns("collection", "meta.json")
    without_facts = shutil.copytree(database, tmp_path / "qdrant_data", ignore=lost)

    async def search() -> None:
        async with open_archive(without_facts) as session:
            with pytest.raises(RuntimeError, match="no facts"):
                await find_facts(session, "pizza")

    asyncio.run(search())


def test_without_facts_it_names_the_two_folders_that_can_be_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def find_nothing(session: None, tool: str, arguments: dict[str, str]) -> str:
        return ""

    monkeypatch.setattr(archive_search, "_call", find_nothing)
    with pytest.raises(RuntimeError, match="qdrant_data, or qdrant_data_evaluation"):
        asyncio.run(find_facts(cast(ClientSession, None), "pizza"))


def test_the_terminal_shows_the_facts(
    database: Path,
    found: dict[str, list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "argv", ["show-search", "pizza"])
    monkeypatch.setattr(terminal, "open_archive", partial(open_archive, database))
    terminal.show_search()
    lines = capsys.readouterr().out.splitlines()
    assert lines == [f"{number}. {fact}" for number, fact in enumerate(found["pizza"], start=1)]


def test_the_terminal_shows_the_error_when_it_cannot_search(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def not_installed() -> None:
        raise FileNotFoundError("uvx")

    monkeypatch.setattr(sys, "argv", ["show-search", "pizza"])
    monkeypatch.setattr(terminal, "open_archive", not_installed)
    with pytest.raises(SystemExit):
        terminal.show_search()
    message = capsys.readouterr().err
    assert "No se ha podido buscar" in message
    assert "FileNotFoundError('uvx')" in message


@pytest.mark.parametrize("closed", [anyio.ClosedResourceError, anyio.BrokenResourceError])
def test_a_search_with_the_server_closed_says_so(closed: type[Exception]) -> None:
    class ClosedSession:
        async def call_tool(self, _tool: str, _arguments: dict[str, str]) -> None:
            raise closed

    with pytest.raises(RuntimeError, match="Qdrant has closed the connection"):
        asyncio.run(find_facts(cast(ClientSession, ClosedSession()), "pizza"))
