import json
import re
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import Any
from uuid import uuid4

from langsmith import Client

API_KEY = "fake-key"


class FakeLangSmith:
    """A LangSmith on this computer. The library talks to it as if it were the real one."""

    def __init__(self, examples: list[dict[str, Any]]) -> None:
        now = datetime.now(UTC).isoformat()
        self._dataset_id = str(uuid4())
        self._stamp = {"created_at": now, "modified_at": now}
        self._examples = [
            {"id": str(uuid4()), "dataset_id": self._dataset_id, **self._stamp, **example}
            for example in examples
        ]
        self.api_keys: set[str | None] = set()
        self.received = ""
        self.experiment: dict[str, Any] = {}

    def answer(self, method: str, path: str, body: str) -> Any:
        self.received += body
        identity = {"id": self._dataset_id, "tenant_id": self._dataset_id, "name": "fake"}
        if path.startswith("/examples"):
            return self._examples
        if path.startswith("/datasets"):
            return [{**identity, **self._stamp}]
        if path.startswith("/sessions"):
            if method == "POST":
                self.experiment = json.loads(body)
            return {
                **identity,
                "start_time": self._stamp["created_at"],
                "reference_dataset_id": self._dataset_id,
            }
        return {}

    def scores(self, key: str) -> list[float]:
        # With its source, because the scores also travel as the outputs of the evaluator.
        score = rf'"key":"{key}","score":([\d.]+|true|false)'
        feedback = rf'{score}(?:,"comment":"[^"]*")?,"feedback_source"'
        found = re.findall(feedback, self.received)
        return [float(json.loads(score)) for score in found]


@contextmanager
def serve(langsmith: FakeLangSmith) -> Generator[Client]:
    class Handler(BaseHTTPRequestHandler):
        def _handle(self) -> None:
            langsmith.api_keys.add(self.headers.get("x-api-key"))
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
            answer = json.dumps(langsmith.answer(self.command, self.path, body)).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(answer)))
            self.end_headers()
            self.wfile.write(answer)

        do_GET = do_POST = do_PATCH = _handle

        def log_message(self, format: str, *args: Any) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    client = Client(api_url=f"http://127.0.0.1:{server.server_port}", api_key=API_KEY)
    try:
        yield client
        client.flush()
    finally:
        server.shutdown()
        server.server_close()
