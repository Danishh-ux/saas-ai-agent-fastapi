from fastapi.testclient import TestClient

import app.main as main


class FakeAgent:
    def __init__(self, session_id: str):
        self.session_id = session_id

    async def chat(self, user_message: str) -> str:
        return f"echo: {user_message}"

    async def get_history(self):
        return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]


def make_client(monkeypatch) -> TestClient:
    monkeypatch.setattr(main, "AdvancedAgent", FakeAgent)
    return TestClient(main.app)


def test_status(monkeypatch):
    response = make_client(monkeypatch).get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_chat_returns_agent_reply(monkeypatch):
    response = make_client(monkeypatch).post("/chat", json={"session_id": "s1", "message": "  hi  "})
    assert response.status_code == 200
    assert response.json() == {"session_id": "s1", "response": "echo: hi"}


def test_chat_rejects_blank_message(monkeypatch):
    response = make_client(monkeypatch).post("/chat", json={"session_id": "s1", "message": "   "})
    assert response.status_code == 400


def test_history(monkeypatch):
    response = make_client(monkeypatch).get("/history/s1")
    assert response.status_code == 200
    assert [m["role"] for m in response.json()] == ["user", "assistant"]
