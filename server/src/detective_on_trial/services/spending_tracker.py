from decimal import Decimal
from typing import Literal

from psycopg import Connection
from psycopg.rows import DictRow

MONTHLY_LIMIT = Decimal(10)

Source = Literal["game", "evaluation", "terminal"]


class SpendingLimitError(Exception):
    pass


class SpendingTracker:
    """What the models have cost. Calls are only added, never changed."""

    def __init__(self, connection: Connection[DictRow], source: Source) -> None:
        self._connection = connection
        self._source = source
        # Only with this tracker: the table also has what others spend at the same time.
        self.spent = Decimal(0)
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS model_calls (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                source TEXT NOT NULL CHECK (source IN ('game', 'evaluation', 'terminal')),
                step TEXT NOT NULL,
                model TEXT NOT NULL,
                cost NUMERIC NOT NULL CHECK (cost >= 0),
                seconds DOUBLE PRECISION NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )

    def record_call(self, step: str, model_name: str, cost: Decimal, seconds: float) -> None:
        # First, so that a call that cannot be saved still counts as spent.
        self.spent += cost
        self._connection.execute(
            "INSERT INTO model_calls (source, step, model, cost, seconds) VALUES (%s, %s, %s, %s, %s)",
            (self._source, step, model_name, cost, seconds),
        )

    def check_limit(self) -> None:
        if self.remaining_this_month() <= 0:
            raise SpendingLimitError(
                f"Se ha llegado al límite de este mes: {MONTHLY_LIMIT} $. "
                "No se llama a ningún modelo hasta el mes que viene."
            )

    def remaining_this_month(self) -> Decimal:
        return MONTHLY_LIMIT - self._spent_this_month()

    def _spent_this_month(self) -> Decimal:
        [row] = self._connection.execute(
            """
            SELECT COALESCE(SUM(cost), 0) AS spent FROM model_calls
            WHERE created_at >= date_trunc('month', now(), 'Europe/Madrid')
            """
        ).fetchall()
        return row["spent"]
