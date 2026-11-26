"""Tests the agent loop with a fake Gemini client and an in-memory chat history."""
import asyncio
from types import SimpleNamespace

import app.agents.core_agent as core_agent


class FakeCursor:
    def __init__(self, docs):
        self._docs = docs

    def sort(self, *_args):
        return self

    def __aiter__(self):
        self._iter = iter(sorted(self._docs, key=lambda d: d["timestamp"]))
        return self

    async def __anext__(self):
        try:
            return next(self._iter)
        except StopIteration:
            raise StopAsyncIteration


class FakeCollection:
    def __init__(self):
        self.docs = []

    async def insert_one(self, doc):
        self.docs.append(doc)

    def find(self, query):
        def matches(doc):
            if doc["session_id"] != query["session_id"]:
                return False
            roles = query.get("role", {}).get("$in")
            return roles is None or doc["role"] in roles

        return FakeCursor([d for d in self.docs if matches(d)])


class FakeModels:
    """First call asks for the search tool, second call answers."""

    def __init__(self):
        self.calls = 0

    async def generate_content(self, model, contents, config):
        self.calls += 1
        if self.calls == 1:
            call = SimpleNamespace(name="search_knowledge_base", args={"query": "apple pay"})
            return SimpleNamespace(function_calls=[call], text=None)
        return SimpleNamespace(function_calls=None, text="Yes, Apple Pay is accepted.")


def make_agent(monkeypatch):
    collection = FakeCollection()
    fake_models = FakeModels()
    monkeypatch.setattr(core_agent, "client", SimpleNamespace(aio=SimpleNamespace(models=fake_models)))
    monkeypatch.setitem(core_agent.TOOLS, "search_knowledge_base", lambda query: f"KB result for {query}")
    agent = core_agent.AdvancedAgent("session-1")
    agent.collection = collection
    return agent, collection, fake_models


def test_agent_runs_tool_and_saves_full_turn(monkeypatch):
    agent, collection, fake_models = make_agent(monkeypatch)

    reply = asyncio.run(agent.chat("Can I pay with Apple Pay?"))

    assert reply == "Yes, Apple Pay is accepted."
    assert fake_models.calls == 2
    assert [d["role"] for d in collection.docs] == ["user", "assistant_tool_call", "tool", "assistant"]
    assert collection.docs[2]["content"] == "KB result for apple pay"


def test_history_hides_tool_messages(monkeypatch):
    agent, _, _ = make_agent(monkeypatch)
    asyncio.run(agent.chat("Can I pay with Apple Pay?"))

    history = asyncio.run(agent.get_history())

    assert [m["role"] for m in history] == ["user", "assistant"]


def test_agent_returns_friendly_error_on_api_failure(monkeypatch):
    agent, collection, _ = make_agent(monkeypatch)

    async def boom(**_kwargs):
        raise RuntimeError("429 RESOURCE_EXHAUSTED")

    monkeypatch.setattr(core_agent.client.aio.models, "generate_content", boom)
    reply = asyncio.run(agent.chat("hello"))

    assert "rate limit" in reply
    assert collection.docs[-1]["role"] == "assistant"
