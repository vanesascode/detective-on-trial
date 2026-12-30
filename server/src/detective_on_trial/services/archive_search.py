import asyncio
import hashlib
import json
import shutil
from collections.abc import AsyncGenerator
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import timedelta
from pathlib import Path

from anyio import BrokenResourceError, ClosedResourceError
from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp import ClientSession
from mcp.types import TextContent

from detective_on_trial.case.case_reader import load_archive

DATABASE = Path(__file__).parents[3] / "qdrant_data"
# Only one program can open a folder, and an evaluation can run while someone plays.
EVALUATION_DATABASE = DATABASE.with_name("qdrant_data_evaluation")
RESULTS = 5
EMBEDDING_MODEL = "jinaai/jina-embeddings-v2-base-es"
# Long enough for the first time, when the server and the embedding model are downloaded.
TIMEOUT = timedelta(minutes=5)
# A search takes about 0.02 seconds once the server is running.
SEARCH_SECONDS = 5


@asynccontextmanager
async def open_archive(
    database: Path = DATABASE, embedding_model: str = EMBEDDING_MODEL
) -> AsyncGenerator[ClientSession]:
    await _store_facts(database, embedding_model)
    async with _start_server(database, embedding_model, read_only=True) as session:
        yield session


async def find_facts(session: ClientSession, query: str) -> list[str]:
    try:
        async with asyncio.timeout(SEARCH_SECONDS):
            answer = await _call(session, "qdrant-find", {"query": query})
    except TimeoutError as error:
        raise RuntimeError(f"Qdrant has not answered in {SEARCH_SECONDS} seconds") from error
    except (ClosedResourceError, BrokenResourceError) as error:
        raise RuntimeError("Qdrant has closed the connection") from error
    if not answer:
        raise RuntimeError(
            f"Qdrant has no facts. Delete {DATABASE.name}, or {EVALUATION_DATABASE.name} "
            "if you are evaluating, to store them again"
        )
    # The first entry repeats the query, which could be taken for a fact.
    _, *entries = json.loads(answer)
    return [entry.removeprefix("<entry><content>").rpartition("</content>")[0] for entry in entries]


async def _store_facts(database: Path, embedding_model: str) -> None:
    facts = load_archive()
    version = hashlib.sha256("\n".join([embedding_model, *facts]).encode()).hexdigest()
    # Written last, so an interrupted load is never taken for a complete one.
    stored_version = database / "stored_version.txt"
    if stored_version.exists() and stored_version.read_text() == version:
        return
    if database.exists():
        shutil.rmtree(database)
    async with _start_server(database, embedding_model, read_only=False) as session:
        for fact in facts:
            await _call(session, "qdrant-store", {"information": fact})
    stored_version.write_text(version)


def _start_server(
    database: Path, embedding_model: str, read_only: bool
) -> AbstractAsyncContextManager[ClientSession]:
    client = MultiServerMCPClient(
        {
            "archive": {
                "transport": "stdio",
                "command": "uvx",
                # The versions tested in agent-eval-playbook.
                "args": ["--python", "3.12.12", "mcp-server-qdrant@0.8.1"],
                "env": {
                    "QDRANT_LOCAL_PATH": str(database),
                    "COLLECTION_NAME": "archive",
                    "QDRANT_READ_ONLY": str(read_only).lower(),
                    "QDRANT_SEARCH_LIMIT": str(RESULTS),
                    "EMBEDDING_MODEL": embedding_model,
                    "FASTMCP_LOG_LEVEL": "WARNING",
                    "PYTHONWARNINGS": "ignore",
                },
                "session_kwargs": {"read_timeout_seconds": TIMEOUT},
            }
        }
    )
    return client.session("archive")


async def _call(session: ClientSession, tool: str, arguments: dict[str, str]) -> str:
    result = await session.call_tool(tool, arguments)
    answer = "\n".join(item.text for item in result.content if isinstance(item, TextContent))
    if result.isError:
        raise RuntimeError(f"Qdrant could not run {tool}: {answer}")
    return answer
