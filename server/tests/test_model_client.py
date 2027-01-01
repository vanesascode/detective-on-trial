import asyncio
import json
from collections.abc import AsyncGenerator, Callable
from decimal import Decimal
from typing import Any, Literal

import httpx2
import pytest
from langchain_core.tools import tool
from pydantic import SecretStr

from detective_on_trial.agent.graph import work_on
from detective_on_trial.case.case_reader import load_requests, load_situation
from detective_on_trial.services import model_client
from detective_on_trial.services.model_client import (
    MODELS,
    AnswerFields,
    ModelClient,
    ModelError,
    Price,
    UnusableAnswerError,
    read_price,
)

MODEL = MODELS[0]["model"]


class Verdict(AnswerFields):
    message: str
    decision: Literal["go", "stay"]


@tool
def search_archive(query: str) -> str:
    """Search the archive."""
    return query


class FakeOpenRouter:
    """Takes the place of the network: it gives the prepared replies, one for each request."""

    def __init__(self) -> None:
        self.replies: list[httpx2.Response | Exception] = []
        self.requests: list[dict[str, Any]] = []

    async def handle(self, _transport: object, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(json.loads(await request.aread()))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        reply.request = request
        return reply


@pytest.fixture
def openrouter(monkeypatch: pytest.MonkeyPatch) -> FakeOpenRouter:
    fake = FakeOpenRouter()

    async def handle(transport: object, request: httpx2.Request) -> httpx2.Response:
        return await fake.handle(transport, request)

    monkeypatch.setattr(httpx2.AsyncHTTPTransport, "handle_async_request", handle)
    return fake


@pytest.fixture
def recorded() -> list[tuple[str, str, Decimal]]:
    return []


@pytest.fixture
def client(recorded: list[tuple[str, str, Decimal]]) -> ModelClient:
    def record_call(step: str, model_name: str, cost: Decimal, seconds: float) -> None:
        assert seconds >= 0
        recorded.append((step, model_name, cost))

    return ModelClient(MODEL, SecretStr("fake-key"), record_call)


def answer(content: str, finish_reason: str = "stop", **message: object) -> httpx2.Response:
    return httpx2.Response(
        200,
        json={
            "id": "fake",
            "object": "chat.completion",
            "created": 0,
            "model": MODEL,
            "choices": [
                {
                    "index": 0,
                    "finish_reason": finish_reason,
                    "message": {"role": "assistant", "content": content, **message},
                }
            ],
            "usage": {
                "prompt_tokens": 10,
                "completion_tokens": 5,
                "total_tokens": 15,
                "cost": 0.0012,
            },
        },
    )


class EndlessWait(httpx2.AsyncByteStream):
    """A reply that never ends, but keeps sending spaces to say that it is still there."""

    async def __aiter__(self) -> AsyncGenerator[bytes]:
        while True:
            yield b" "
            await asyncio.sleep(0.01)


def stuck() -> httpx2.Response:
    return httpx2.Response(200, headers={"content-type": "application/json"}, stream=EndlessWait())


def failure(status: int) -> httpx2.Response:
    return httpx2.Response(
        status, headers={"retry-after-ms": "1"}, json={"error": {"message": "fake failure"}}
    )


def test_a_reply_is_returned_and_its_cost_recorded(
    openrouter: FakeOpenRouter, client: ModelClient, recorded: list[tuple[str, str, Decimal]]
) -> None:
    openrouter.replies = [answer("Comisaria, quiero entrar.")]
    assert asyncio.run(client.reply("agent", "hola")).text == "Comisaria, quiero entrar."
    assert recorded == [("agent", MODEL, Decimal("0.0012"))]
    [request] = openrouter.requests
    assert request["model"] == MODEL
    assert request["reasoning_effort"] == "none"
    assert request["provider"] == {"require_parameters": True}


def test_a_model_without_none_uses_the_effort_of_the_list(openrouter: FakeOpenRouter) -> None:
    def record_call(step: str, model_name: str, cost: Decimal, seconds: float) -> None:
        pass

    openrouter.replies = [answer("hola")]
    ember = ModelClient("meta/muse-ember", SecretStr("fake-key"), record_call)
    asyncio.run(ember.reply("agent", "hola"))
    assert openrouter.requests[0]["reasoning_effort"] == "minimal"


def test_the_model_can_ask_for_a_tool(openrouter: FakeOpenRouter, client: ModelClient) -> None:
    call = {
        "id": "call-1",
        "type": "function",
        "function": {"name": "search_archive", "arguments": '{"query": "El Cormorán"}'},
    }
    openrouter.replies = [answer("", "tool_calls", tool_calls=[call])]
    [asked] = asyncio.run(client.reply("agent", "hola", [search_archive])).tool_calls
    assert (asked["name"], asked["args"]) == ("search_archive", {"query": "El Cormorán"})
    assert openrouter.requests[0]["tools"][0]["function"]["name"] == "search_archive"


@pytest.mark.parametrize(
    "failed",
    [lambda: failure(429), lambda: failure(503), lambda: httpx2.ConnectError("fake cut")],
    ids=["429", "503", "cut"],
)
def test_a_failed_call_is_made_again(
    openrouter: FakeOpenRouter,
    client: ModelClient,
    recorded: list[tuple[str, str, Decimal]],
    failed: Callable[[], httpx2.Response | Exception],
) -> None:
    openrouter.replies = [failed(), failed(), answer("Ya estoy.")]
    assert asyncio.run(client.reply("agent", "hola")).text == "Ya estoy."
    assert len(openrouter.requests) == 3
    assert len(recorded) == 1


def test_it_gives_up_after_three_tries(
    openrouter: FakeOpenRouter, client: ModelClient, recorded: list[tuple[str, str, Decimal]]
) -> None:
    openrouter.replies = [failure(503) for _ in range(4)]
    with pytest.raises(ModelError, match="fake failure"):
        asyncio.run(client.reply("agent", "hola"))
    assert len(openrouter.requests) == 3
    assert recorded == []


@pytest.mark.parametrize(
    "body",
    [
        '{"error": {"message": "fake failure"}}',
        '{"choices": null}',
        '{"choices": []}',
        '{"choices": [{"index": 0, "finish_reason": "stop", "message": null}]}',
        '{"choices": [{"finish_reason": "error", "message": {"role": "assistant", "content": ""}}]}',
        "null",
        "<html>Bad gateway</html>",
    ],
    ids=[
        "failure inside",
        "no choices",
        "empty choices",
        "no message",
        "failed halfway, without its cost",
        "nothing",
        "a web page",
    ],
)
@pytest.mark.parametrize("fields", [None, Verdict], ids=["reply", "fill_in"])
def test_a_reply_that_looks_correct_but_failed_can_be_asked_for_again(
    openrouter: FakeOpenRouter, client: ModelClient, body: str, fields: type[Verdict] | None
) -> None:
    kind = "text/html" if body.startswith("<") else "application/json"
    openrouter.replies = [httpx2.Response(200, text=body, headers={"content-type": kind})]
    call = client.fill_in("decide", "hola", fields) if fields else client.reply("agent", "hola")
    with pytest.raises(UnusableAnswerError):
        asyncio.run(call)


def test_a_call_is_cut_even_if_it_keeps_sending_signs_of_life(
    openrouter: FakeOpenRouter, client: ModelClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(model_client, "TIMEOUT_SECONDS", 0.1)
    openrouter.replies = [stuck()]
    # If the call is not cut, the test stops waiting for it.
    with pytest.raises(UnusableAnswerError, match="ha tardado demasiado"):
        asyncio.run(asyncio.wait_for(client.reply("agent", "hola"), timeout=3))


def test_the_detective_decides_after_a_call_that_got_stuck(
    openrouter: FakeOpenRouter, client: ModelClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def search(_query: str) -> list[str]:
        return []

    monkeypatch.setattr(model_client, "TIMEOUT_SECONDS", 1)
    decision = {
        "reasoning": "Falta un indicio.",
        "message": "Sigo investigando.",
        "decision": "keep_investigating",
        "hours": 0,
        "articles": ["REG-01"],
    }
    openrouter.replies = [
        answer("Comisaria, quiero entrar."),
        stuck(),
        answer("Ya lo tengo claro."),
        answer(json.dumps(decision)),
    ]
    situation = load_situation(load_requests()[0])
    work = work_on(situation, client, search, lambda _step, _added: None)
    assert asyncio.run(asyncio.wait_for(work, timeout=5)).model_dump() == decision
    assert len(openrouter.requests) == 4


def test_the_fields_are_asked_for_and_returned(
    openrouter: FakeOpenRouter, client: ModelClient
) -> None:
    openrouter.replies = [answer('{"message": "Salgo ahora mismo.", "decision": "go"}')]
    verdict = asyncio.run(client.fill_in("decide", "hola", Verdict))
    assert verdict == Verdict(message="Salgo ahora mismo.", decision="go")
    schema = openrouter.requests[0]["response_format"]["json_schema"]
    assert schema["strict"] is True
    assert schema["schema"]["additionalProperties"] is False
    assert schema["schema"]["required"] == ["message", "decision"]


@pytest.mark.parametrize(
    ("content", "finish_reason"),
    [
        ("No lo tengo claro.", "stop"),
        ('{"message": "Voy.", "decision": "maybe"}', "stop"),
        ('{"message": "Voy.", "decision": "go"}{"message": "Voy."}', "stop"),
        ('{"message": "Vo', "length"),
        ("", "content_filter"),
    ],
    ids=["no fields", "unknown decision", "written twice", "cut short", "blocked"],
)
def test_an_unusable_answer_is_paid_and_not_asked_again_here(
    openrouter: FakeOpenRouter,
    client: ModelClient,
    recorded: list[tuple[str, str, Decimal]],
    content: str,
    finish_reason: str,
) -> None:
    openrouter.replies = [answer(content, finish_reason)]
    with pytest.raises(UnusableAnswerError):
        asyncio.run(client.fill_in("decide", "hola", Verdict))
    assert len(openrouter.requests) == 1
    assert recorded == [("decide", MODEL, Decimal("0.0012"))]


@pytest.mark.parametrize(
    ("arguments", "finish_reason"),
    [
        (None, "length"),
        (None, "content_filter"),
        (None, "error"),
        ('{"query": "El Cor', "tool_calls"),
    ],
    ids=["cut short", "blocked", "provider failure", "unreadable tool call"],
)
def test_a_broken_reply_is_paid_and_not_taken_for_a_finished_one(
    openrouter: FakeOpenRouter,
    client: ModelClient,
    recorded: list[tuple[str, str, Decimal]],
    arguments: str | None,
    finish_reason: str,
) -> None:
    function = {"name": "search_archive", "arguments": arguments}
    calls = [{"id": "call-1", "type": "function", "function": function}] if arguments else None
    openrouter.replies = [answer("Voy a bus", finish_reason, tool_calls=calls)]
    with pytest.raises(UnusableAnswerError):
        asyncio.run(client.reply("agent", "hola", [search_archive]))
    assert recorded == [("agent", MODEL, Decimal("0.0012"))]


def test_a_reply_without_its_cost_is_not_accepted(
    openrouter: FakeOpenRouter, client: ModelClient
) -> None:
    reply = answer("hola").json()
    del reply["usage"]["cost"]
    openrouter.replies = [httpx2.Response(200, json=reply)]
    with pytest.raises(ModelError, match="cuánto ha costado"):
        asyncio.run(client.reply("agent", "hola"))


def test_the_price_is_read_from_the_list_of_openrouter(monkeypatch: pytest.MonkeyPatch) -> None:
    models = [
        {"id": "another", "pricing": {"prompt": "1", "completion": "1"}},
        {"id": MODEL, "pricing": {"prompt": "0.0000001", "completion": "0.0000005"}},
        {"id": "without-price"},
    ]

    def handle(_transport: object, request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json={"object": "list", "data": models}, request=request)

    monkeypatch.setattr(httpx2.HTTPTransport, "handle_request", handle)
    key = SecretStr("fake-key")
    assert read_price(MODEL, key) == Price(
        prompt=Decimal("0.0000001"), completion=Decimal("0.0000005")
    )
    for unknown in ("without-price", "not-in-the-list"):
        with pytest.raises(ModelError, match=unknown):
            read_price(unknown, key)
