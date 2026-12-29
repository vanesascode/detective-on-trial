import logging

import psycopg
from fastapi import FastAPI, HTTPException

from detective_on_trial.services.database import SCHEMA, open_database

DATABASE_UNAVAILABLE = (
    "No se puede conectar con la base de datos. Mire si el proyecto de Supabase está en pausa "
    "y si DATABASE_URL está bien escrita en .env."
)

logger = logging.getLogger("uvicorn.error")


def create_app(database_url: str, schema: str = SCHEMA) -> FastAPI:
    app = FastAPI(title="Detective on Trial")

    def health() -> dict[str, str]:
        try:
            with open_database(database_url, schema):
                return {"database": "connected"}
        except (psycopg.Error, UnicodeError) as error:
            # Only the type: the message can contain part of the address, and with it the password.
            logger.warning("Database unavailable: %s", type(error).__name__)
            raise HTTPException(503, DATABASE_UNAVAILABLE) from None

    app.add_api_route("/api/health", health)
    return app
