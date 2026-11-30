from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_all_stores():
    response = client.get("/stores")
    assert response.status_code == 200
    assert response.json()["count"] == 16


def test_existing_stores():
    response = client.get("/stores?store_type=existing")
    assert response.status_code == 200
    assert response.json()["count"] == 12


def test_candidate_stores():
    response = client.get("/stores?store_type=candidate")
    assert response.status_code == 200
    assert response.json()["count"] == 4


def test_zones():
    response = client.get("/zones")
    assert response.status_code == 200
    assert response.json()["count"] == 25


def test_footfall():
    response = client.get("/footfall")
    assert response.status_code == 200
    assert response.json()["records"] == 336000
    assert response.json()["unique_devices"] == 1000


def test_zone_filter():
    response = client.get("/footfall?zone_id=BENG-Z01")
    assert response.status_code == 200
    assert response.json()["filters"]["zone_id"] == "BENG-Z01"


def test_activity_filter():
    response = client.get("/footfall?activity=lunch_visit")
    assert response.status_code == 200
    assert response.json()["activity_counts"]["lunch_visit"] == 20000


def test_invalid_footfall_filter():
    response = client.get("/footfall?zone_id=INVALID-ZONE")
    assert response.status_code == 404


def test_invalid_store_type():
    response = client.get("/stores?store_type=unknown")
    assert response.status_code == 422


def test_invalid_activity():
    response = client.get("/footfall?activity=unknown")
    assert response.status_code == 422


def test_store_analytics():
    response = client.get("/store-analytics")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 16
    assert data["analytics_level"] == "store_assigned_zone"
    assert len(data["stores"]) == 16
    assert "zone_records" in data["stores"][0]
    assert "activity_counts" in data["stores"][0]


def test_store_analytics_existing():
    response = client.get("/store-analytics?store_type=existing")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 12
    assert all(
        store["store_type"] == "existing"
        for store in data["stores"]
    )


def test_store_analytics_candidates():
    response = client.get("/store-analytics?store_type=candidate")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 4
    assert all(
        store["store_type"] == "candidate"
        for store in data["stores"]
    )


def test_store_analytics_invalid_type():
    response = client.get("/store-analytics?store_type=unknown")
    assert response.status_code == 422
