import pytest

from detective_on_trial import main
from detective_on_trial.settings import Settings, SettingsError, load_settings

VALUES = {
    "OPENROUTER_API_KEY": "fake-openrouter-key",
    "LANGSMITH_API_KEY": "fake-langsmith-key",
    "DATABASE_URL": "postgresql://fake:fake@127.0.0.1/fake",
}


@pytest.fixture(autouse=True)
def fake_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    for name, value in VALUES.items():
        monkeypatch.setenv(name, value)


def test_loads_when_nothing_is_missing() -> None:
    assert load_settings().database_url.get_secret_value() == VALUES["DATABASE_URL"]


@pytest.mark.parametrize("name", VALUES)
def test_says_which_variable_is_missing(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    monkeypatch.delenv(name)
    with pytest.raises(SettingsError, match=f"^Falta {name} en .env"):
        load_settings()


@pytest.mark.parametrize("name", VALUES)
def test_an_empty_variable_counts_as_missing(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    monkeypatch.setenv(name, "")
    with pytest.raises(SettingsError, match=name):
        load_settings()


def test_does_not_start_and_never_prints_a_value(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    started: list[object] = []

    def fake_run(*_args: object, **_kwargs: object) -> None:
        started.append(True)

    monkeypatch.setattr("detective_on_trial.main.uvicorn.run", fake_run)
    monkeypatch.delenv("DATABASE_URL")
    with pytest.raises(SystemExit) as stopped:
        main.main()
    output = capsys.readouterr().err
    assert stopped.value.code == 1
    assert started == []
    assert "DATABASE_URL" in output
    assert not any(value in output for value in VALUES.values())
