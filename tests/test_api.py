import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Test database setup (in-memory SQLite)
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_vehicle():
    return {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "A reliable sedan",
        "horse_power": 200,
        "model_name": "Accord",
        "model_year": 2023,
        "purchase_price": "28999.99",
        "fuel_type": "Gasoline"
    }

# Error handling

def test_invalid_json_returns_400(client):
    response = client.post(
        "/vehicle",
        content="not valid json",
        headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400


def test_valid_json_invalid_data_returns_422(client, sample_vehicle):
    sample_vehicle["horse_power"] = "not a number"
    response = client.post("/vehicle", json=sample_vehicle)
    assert response.status_code == 422

# GET /vehicle

def test_get_empty_list(client):
    response = client.get("/vehicle")
    assert response.status_code == 200
    assert response.json() == []


def test_get_all_vehicles(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)
    response = client.get("/vehicle")
    assert response.status_code == 200
    assert len(response.json()) == 1


# POST /vehicle

def test_create_vehicle(client, sample_vehicle):
    response = client.post("/vehicle", json=sample_vehicle)
    assert response.status_code == 201
    assert response.json()["vin"] == sample_vehicle["vin"]


def test_create_vehicle_vin_uppercase(client, sample_vehicle):
    sample_vehicle["vin"] = "1hgcm82633a004352"
    response = client.post("/vehicle", json=sample_vehicle)
    assert response.status_code == 201
    assert response.json()["vin"] == "1HGCM82633A004352"


def test_create_duplicate_vin(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)
    response = client.post("/vehicle", json=sample_vehicle)
    assert response.status_code == 409


def test_create_missing_field(client, sample_vehicle):
    del sample_vehicle["manufacturer_name"]
    response = client.post("/vehicle", json=sample_vehicle)
    assert response.status_code == 422


def test_create_invalid_horse_power(client, sample_vehicle):
    sample_vehicle["horse_power"] = -10
    response = client.post("/vehicle", json=sample_vehicle)
    assert response.status_code == 422


# GET /vehicle/{vin}

def test_get_vehicle(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)
    response = client.get(f"/vehicle/{sample_vehicle['vin']}")
    assert response.status_code == 200
    assert response.json()["vin"] == sample_vehicle["vin"]


def test_get_vehicle_case_insensitive(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)
    response = client.get(f"/vehicle/{sample_vehicle['vin'].lower()}")
    assert response.status_code == 200


def test_get_vehicle_not_found(client):
    response = client.get("/vehicle/DOESNOTEXIST123")
    assert response.status_code == 404


# PUT /vehicle/{vin}

def test_update_vehicle(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)
    update_data = {
        "manufacturer_name": "Honda",
        "description": "Updated description",
        "horse_power": 250,
        "model_name": "Accord Sport",
        "model_year": 2024,
        "purchase_price": "32999.99",
        "fuel_type": "Hybrid"
    }
    response = client.put(f"/vehicle/{sample_vehicle['vin']}", json=update_data)
    assert response.status_code == 200
    assert response.json()["horse_power"] == 250


def test_update_vehicle_not_found(client):
    update_data = {
        "manufacturer_name": "Honda",
        "description": "Test",
        "horse_power": 200,
        "model_name": "Test",
        "model_year": 2023,
        "purchase_price": "25000.00",
        "fuel_type": "Gasoline"
    }
    response = client.put("/vehicle/DOESNOTEXIST123", json=update_data)
    assert response.status_code == 404


# DELETE /vehicle/{vin}

def test_delete_vehicle(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)
    response = client.delete(f"/vehicle/{sample_vehicle['vin']}")
    assert response.status_code == 204
    
    # Verify it's gone
    get_response = client.get(f"/vehicle/{sample_vehicle['vin']}")
    assert get_response.status_code == 404


def test_delete_vehicle_not_found(client):
    response = client.delete("/vehicle/DOESNOTEXIST123")
    assert response.status_code == 404