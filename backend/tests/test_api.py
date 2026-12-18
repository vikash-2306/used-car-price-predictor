"""API tests for the Used Car Price Predictor.

Covers:
    - Valid prediction (200)
    - Invalid bounds (422): year < 1990, km_driven < 0, engine_cc <= 0
    - Metadata endpoint (200)
    - Health endpoint (200)
"""



def test_health(client):
    """Health endpoint should return ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"


def test_metadata(client):
    """Metadata should return dropdown options (no hardcoded values)."""
    resp = client.get("/metadata")
    assert resp.status_code == 200
    data = resp.json()
    assert "brands" in data
    assert "fuels" in data
    assert "transmissions" in data
    assert "owners" in data
    assert len(data["brands"]) > 0
    assert len(data["fuels"]) > 0
    assert len(data["transmissions"]) > 0
    assert len(data["owners"]) > 0


def test_predict_valid(client):
    """Valid car features should return a predicted price."""
    resp = client.post(
        "/predict",
        json={
            "brand": "Maruti Suzuki",
            "year": 2020,
            "km_driven": 45000,
            "fuel": "Petrol",
            "transmission": "Manual",
            "owner": "First",
            "engine_cc": 1197,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "predicted_price_inr" in data
    assert data["predicted_price_inr"] >= 0
    assert "model_version" in data


def test_predict_invalid_year(client):
    """Year below 1990 should return 422."""
    resp = client.post(
        "/predict",
        json={
            "brand": "Maruti Suzuki",
            "year": 1989,
            "km_driven": 45000,
            "fuel": "Petrol",
            "transmission": "Manual",
            "owner": "First",
            "engine_cc": 1197,
        },
    )
    assert resp.status_code == 422


def test_predict_invalid_year_max(client):
    """Year above 2025 should return 422."""
    resp = client.post(
        "/predict",
        json={
            "brand": "Maruti Suzuki",
            "year": 2026,
            "km_driven": 45000,
            "fuel": "Petrol",
            "transmission": "Manual",
            "owner": "First",
            "engine_cc": 1197,
        },
    )
    assert resp.status_code == 422


def test_predict_negative_km(client):
    """Negative km_driven should return 422."""
    resp = client.post(
        "/predict",
        json={
            "brand": "Maruti Suzuki",
            "year": 2020,
            "km_driven": -100,
            "fuel": "Petrol",
            "transmission": "Manual",
            "owner": "First",
            "engine_cc": 1197,
        },
    )
    assert resp.status_code == 422


def test_predict_zero_engine(client):
    """engine_cc <= 0 should return 422."""
    resp = client.post(
        "/predict",
        json={
            "brand": "Maruti Suzuki",
            "year": 2020,
            "km_driven": 45000,
            "fuel": "Petrol",
            "transmission": "Manual",
            "owner": "First",
            "engine_cc": 0,
        },
    )
    assert resp.status_code == 422


def test_predict_negative_engine(client):
    """Negative engine_cc should return 422."""
    resp = client.post(
        "/predict",
        json={
            "brand": "Maruti Suzuki",
            "year": 2020,
            "km_driven": 45000,
            "fuel": "Petrol",
            "transmission": "Manual",
            "owner": "First",
            "engine_cc": -500,
        },
    )
    assert resp.status_code == 422
