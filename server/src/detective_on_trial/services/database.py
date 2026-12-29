from collections.abc import Generator
from contextlib import contextmanager

import psycopg
from psycopg import sql
from psycopg.rows import DictRow, dict_row

SCHEMA = "detective_on_trial"


@contextmanager
def open_database(url: str, schema: str = SCHEMA) -> Generator[psycopg.Connection[DictRow]]:
    with psycopg.Connection[DictRow].connect(
        url,
        autocommit=True,
        connect_timeout=5,
        options=f"-c search_path={schema}",
        row_factory=dict_row,
    ) as connection:
        connection.execute(sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(schema)))
        yield connection
