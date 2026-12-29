from collections.abc import Generator
from datetime import timedelta
from decimal import Decimal

import psycopg
import pytest
from conftest import TEST_SCHEMA
from psycopg.rows import DictRow

from detective_on_trial.services.database import open_database
from detective_on_trial.services.spending_tracker import SpendingLimitError, SpendingTracker

MODEL = "openai/gpt-6-luna"


@pytest.fixture
def connection(database_url: str) -> Generator[psycopg.Connection[DictRow]]:
    with open_database(database_url, TEST_SCHEMA) as connection:
        connection.execute("DROP TABLE IF EXISTS model_calls")
        yield connection


def test_it_can_start_with_nothing_spent(connection: psycopg.Connection[DictRow]) -> None:
    SpendingTracker(connection, "terminal").check_limit()


def test_just_under_the_limit_it_can_start(connection: psycopg.Connection[DictRow]) -> None:
    spending_tracker = SpendingTracker(connection, "terminal")
    spending_tracker.record_call("agent", MODEL, Decimal("9.99"), 1.5)
    spending_tracker.check_limit()


def test_at_the_limit_it_cannot_start(connection: psycopg.Connection[DictRow]) -> None:
    spending_tracker = SpendingTracker(connection, "terminal")
    spending_tracker.record_call("agent", MODEL, Decimal("9.99"), 1.5)
    spending_tracker.record_call("agent", MODEL, Decimal("0.01"), 1.5)
    with pytest.raises(SpendingLimitError, match=r"límite de este mes: 10 \$"):
        spending_tracker.check_limit()


def test_the_game_and_the_evaluations_share_the_limit(
    connection: psycopg.Connection[DictRow],
) -> None:
    SpendingTracker(connection, "evaluation").record_call("agent", MODEL, Decimal(6), 1.5)
    SpendingTracker(connection, "game").record_call("agent", MODEL, Decimal(4), 1.5)
    with pytest.raises(SpendingLimitError):
        SpendingTracker(connection, "terminal").check_limit()


@pytest.mark.parametrize(
    ("before", "counts"),
    [(timedelta(seconds=1), False), (timedelta(0), True)],
    ids=["last month", "this month"],
)
def test_the_month_starts_at_midnight_in_spain(
    connection: psycopg.Connection[DictRow], before: timedelta, counts: bool
) -> None:
    spending_tracker = SpendingTracker(connection, "terminal")
    spending_tracker.record_call("agent", MODEL, Decimal(10), 1.5)
    connection.execute(
        """
        UPDATE model_calls SET created_at = date_trunc('month', now() AT TIME ZONE 'Europe/Madrid')
            AT TIME ZONE 'Europe/Madrid' - %s
        """,
        (before,),
    )
    if counts:
        with pytest.raises(SpendingLimitError):
            spending_tracker.check_limit()
    else:
        spending_tracker.check_limit()
