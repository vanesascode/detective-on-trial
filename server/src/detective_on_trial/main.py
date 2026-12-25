import sys

import uvicorn

from detective_on_trial.api import create_app
from detective_on_trial.settings import SettingsError, load_settings

HOST = "127.0.0.1"
PORT = 8010


def main() -> None:
    try:
        settings = load_settings()
    except SettingsError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from None
    uvicorn.run(create_app(settings.database_url.get_secret_value()), host=HOST, port=PORT)
