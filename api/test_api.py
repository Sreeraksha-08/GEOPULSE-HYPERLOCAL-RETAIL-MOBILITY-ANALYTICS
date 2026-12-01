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


def test_analytics_summary():
    response = client.get("/analytics-summary")
    assert response.status_code == 200

    data = response.json()

    assert data["analytics_level"] == "simulated_movement_dataset"
    assert data["total_records"] == 336000
    assert data["unique_devices"] == 1000
    assert data["unique_zones"] == 25
    assert data["total_stores"] == 16


def test_analytics_summary_store_counts():
    response = client.get("/analytics-summary")
    data = response.json()

    assert data["store_type_counts"]["existing"] == 12
    assert data["store_type_counts"]["candidate"] == 4


def test_analytics_summary_zone_types():
    response = client.get("/analytics-summary")
    data = response.json()

    assert data["zone_type_summary"]["residential"]["records"] == 168000
    assert data["zone_type_summary"]["office"]["records"] == 92000
    assert data["zone_type_summary"]["retail"]["records"] == 76000

    assert data["zone_type_summary"]["residential"]["zones"] == 9
    assert data["zone_type_summary"]["office"]["zones"] == 9
    assert data["zone_type_summary"]["retail"]["zones"] == 7


def test_analytics_summary_activity_counts():
    response = client.get("/analytics-summary")
    data = response.json()

    assert data["activity_counts"]["at_home"] == 140000
    assert data["activity_counts"]["working"] == 64000
    assert data["activity_counts"]["lunch_visit"] == 20000
    assert data["activity_counts"]["evening_visit"] == 28000
    assert sum(data["activity_counts"].values()) == 336000
