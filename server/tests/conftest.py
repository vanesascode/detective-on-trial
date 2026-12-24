from collections.abc import Generator

import psycopg
import pytest
from psycopg import sql

from detective_on_trial.settings import load_settings

TEST_SCHEMA = "detective_on_trial_test"


@pytest.fixture(scope="session")
def database_url() -> Generator[str]:
    url = load_settings().database_url.get_secret_value()
    yield url
    with psycopg.connect(url, autocommit=True) as connection:
        connection.execute(
            sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(TEST_SCHEMA))
        )
