from conftest import TEST_SCHEMA

from detective_on_trial.services.database import open_database


def test_what_is_written_is_still_there_in_another_connection(database_url: str) -> None:
    with open_database(database_url, TEST_SCHEMA) as connection:
        connection.execute("CREATE TABLE notes (content TEXT NOT NULL)")
        connection.execute("INSERT INTO notes (content) VALUES (%s)", ("El Cormorán",))

    with open_database(database_url, TEST_SCHEMA) as connection:
        notes = connection.execute("SELECT content FROM notes").fetchall()
        place = connection.execute(
            "SELECT table_schema FROM information_schema.tables WHERE table_name = 'notes'"
        ).fetchall()

    assert notes == [{"content": "El Cormorán"}]
    assert {"table_schema": TEST_SCHEMA} in place
