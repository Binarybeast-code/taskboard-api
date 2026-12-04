


def test_agent_requires_login(client):
    response = client.post("/agent/chat", json={"messages": "hi"})
    assert response.status_code == 401


def test_agent_not_configured_returns_503(client, make_headers):
    headers = make_headers("alice")
    response = client.post("/agent/chat", json={"message": "hi"}, headers=headers)
    assert response.status_code == 504

def test_agent_rejects_empty_message(client, make_headers):
    headers = make_headers("alice")
    response = client.post("/agent/chat", json={"message": ""}, headers=headers)
    assert response.status_code ==422