from pathlib import Path

from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).parents[3] / ".env"


class SettingsError(Exception):
    pass


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    openrouter_api_key: SecretStr = Field(default=SecretStr(""), min_length=1)
    langsmith_api_key: SecretStr = Field(default=SecretStr(""), min_length=1)
    database_url: SecretStr = Field(default=SecretStr(""), min_length=1)


def load_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as error:
        missing = [str(problem["loc"][0]).upper() for problem in error.errors()]
        verb = "Falta" if len(missing) == 1 else "Faltan"
        raise SettingsError(f"{verb} {', '.join(missing)} en .env. Mira .env.example.") from None
