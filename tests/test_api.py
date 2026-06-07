def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_vehicles_empty(client):
    response = client.get("/vehicles")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert data["total"] == 0


def test_stats(client):
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_listings" in data
    assert "total_opportunities" in data


def test_vehicle_not_found(client):
    response = client.get("/vehicles/99999")
    assert response.status_code == 404


def test_opportunities_empty(client):
    response = client.get("/opportunities")
    assert response.status_code == 200
    assert response.json() == []
