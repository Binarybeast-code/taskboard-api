import pytest

from app.config import settings


def test_agent_requires_login(client):
    response = client.post("/agent/chat", json={"messages": "hi"})
    assert response.status_code == 401


def test_agent_not_configured_returns_503(client, make_headers):
    headers = make_headers("alice")
    response = client.post("/agent/chat", json={"message": "hi"}, headers=headers)
    assert response.status_code == 503


def test_agent_rejects_empty_message(client, make_headers):
    headers = make_headers("alice")
    response = client.post("/agent/chat", json={"message": ""}, headers=headers)
    assert response.status_code == 422


@pytest.fixture
def fake_agent(monkeypatch):
    calls = []

    def fake_run_agent(message, db, user, history=None):

        calls.append({"message": message, "history": history})
        return f"echo: {message}"


    monkeypatch.setattr("app.routers.agent.run_agent", fake_run_agent)
    monkeypatch.setattr(settings, "anthropic_api_key", "test-key")

    return calls


def test_chat_starts_new_conversation(client, make_headers, fake_agent):
    headers = make_headers("alice")
    response = client.post("/agent/chat", json={"message": "first"}, headers=headers)
    assert response.status_code == 200
    assert response.json()["reply"] == "echo: first"
    assert "conversation_id" in response.json()
    assert fake_agent[0]["history"] == []


def test_chat_continues_with_history(client, make_headers, fake_agent):
    headers = make_headers("alice")
    first = client.post("/agent/chat", json={"message": "first"}, headers=headers)
    conversation_id = first.json()["conversation_id"]

    client.post(
        "/agent/chat",
        json={"message": "second", "conversation_id": conversation_id},
        headers=headers,
    )

    assert fake_agent[1]["history"] == [
        {"role": "user", "content": "first"},
        {"role": "assistant", "content": "echo: first"},
    ]


def test_chat_unknown_conversation_returns_404(client, make_headers, fake_agent):
    headers = make_headers("alice")
    response = client.post(
        "/agent/chat",
        json={"message": "hi", "conversation_id": 9999},
        headers=headers,
    )
    assert response.status_code == 404


def test_other_user_cannot_use_my_conversation(client, make_headers, fake_agent):
    alice = make_headers("alice")
    bob = make_headers("bob")
    first = client.post("/agent/chat", json={"message": "secret"}, headers=alice)
    conversation_id = first.json()["conversation_id"]

    response = client.post(
        "/agent/chat",
        json={"message": "hello", "conversation_id": conversation_id},
        headers=bob,
    )
    assert response.status_code == 404