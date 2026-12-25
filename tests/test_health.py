def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_returns_json(client):
    assert client.get("/api/health").headers["content-type"] == "application/json"


def test_status_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Under construction" in response.text
    assert 'href="/docs"' in response.text
