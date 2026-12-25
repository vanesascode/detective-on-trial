import pytest
from conftest import TEST_SCHEMA
from fastapi.testclient import TestClient

from detective_on_trial.api import create_app


def test_says_that_the_database_is_connected(database_url: str) -> None:
    response = TestClient(create_app(database_url, TEST_SCHEMA)).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"database": "connected"}


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://someone:secret-word@127.0.0.1:1/nothing",
        "postgresql://someone:secret-word@127.0.0.1:secret-word/nothing",
        "postgresql://someone:secret-word@a..b/nothing",
        "secret-word",
    ],
    ids=["nobody answers", "wrong port", "misspelled host", "not an address"],
)
def test_says_what_to_check_without_showing_the_password(
    url: str, caplog: pytest.LogCaptureFixture
) -> None:
    response = TestClient(create_app(url, TEST_SCHEMA)).get("/api/health")
    assert response.status_code == 503
    assert "Supabase" in response.json()["detail"]
    assert "secret-word" not in response.text + caplog.text
