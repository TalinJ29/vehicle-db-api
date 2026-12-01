# Import relevant packages
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app, get_db
from app.models import Base

@pytest.fixture
def client():
    # Create a new SQLite database in memory for testing purposes
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool) # Use StaticPool to ensure that the same connection is used for all sessions, which is necessary for in-memory SQLite databases

    # Create the tables in the test database based on the models defined in app/models.py
    Base.metadata.create_all(bind=test_engine)

    # Create a new session for the test database
    TestingSessionLocal = sessionmaker(bind=test_engine)

    # Override the get_db dependency to use the test database session instead of the production database session
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    # Override the get_db dependency in the FastAPI app to use the test database session
    app.dependency_overrides[get_db] = override_get_db

    # Use the TestClient to make requests to the FastAPI app in the context of the test database session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()

# Test 1: Test the GET /vehicle endpoint when there are no vehicles in the database
def test_get_vehicles_empty(client):
    response = client.get("/vehicle")
    assert response.status_code == 200
    assert response.json() == []

# Test 2: Test the POST /vehicle endpoint to create a new vehicle
def test_create_vehicle(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 201
    assert response.json()["vin"] == vehicle_data["vin"]
    assert response.json()["manufacturer_name"] == "Honda"
    assert response.json()["horse_power"] == 160


# Test 3: Test the POST /vehicle endpoint with a duplicate VIN (case-insensitive)
def test_create_duplicate_vin(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    response1 = client.post("/vehicle", json=vehicle_data)
    assert response1.status_code == 201

    vehicle_data["vin"] = "1hgcm82633a004352"

    response2 = client.post("/vehicle", json=vehicle_data)
    assert response2.status_code == 422


# Test 4: Test the GET /vehicle endpoint to retrieve all vehicles
def test_get_all_vehicles(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    client.post("/vehicle", json=vehicle_data)

    response = client.get("/vehicle")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["vin"] == vehicle_data["vin"]


# Test 5: Test the GET /vehicle/{vin} endpoint to retrieve a specific vehicle
def test_get_vehicle_by_vin(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    client.post("/vehicle", json=vehicle_data)

    response = client.get("/vehicle/1HGCM82633A004352")

    assert response.status_code == 200
    assert response.json()["manufacturer_name"] == "Honda"
    assert response.json()["model_name"] == "Accord"


# Test 6: Test the GET /vehicle/{vin} endpoint with a nonexistent VIN
def test_get_nonexistent_vehicle(client):
    response = client.get("/vehicle/AAAAAAAAAAAAAAAAA")

    assert response.status_code == 404
    assert response.json()["detail"] == "Vehicle not found."


# Test 7: Test the PUT /vehicle/{vin} endpoint to update an existing vehicle
def test_update_vehicle(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    client.post("/vehicle", json=vehicle_data)

    updated_data = vehicle_data.copy()
    updated_data.pop("vin")
    updated_data["horse_power"] = 175
    updated_data["purchase_price"] = 16500.00

    response = client.put(
        "/vehicle/1HGCM82633A004352",
        json=updated_data
    )

    assert response.status_code == 200
    assert response.json()["horse_power"] == 175
    assert float(response.json()["purchase_price"]) == 16500.00

    get_response = client.get("/vehicle/1HGCM82633A004352")
    assert get_response.json()["horse_power"] == 175


# Test 8: Test the PUT /vehicle/{vin} endpoint with a nonexistent VIN
def test_update_nonexistent_vehicle(client):
    updated_data = {
        "manufacturer_name": "Honda",
        "description": "Updated sedan",
        "horse_power": 175,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 16500.00,
        "fuel_type": "Gasoline"
    }

    response = client.put(
        "/vehicle/AAAAAAAAAAAAAAAAA",
        json=updated_data
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Vehicle not found."


# Test 9: Test the DELETE /vehicle/{vin} endpoint to delete an existing vehicle
def test_delete_vehicle(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    client.post("/vehicle", json=vehicle_data)

    response = client.delete("/vehicle/1HGCM82633A004352")

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get("/vehicle/1HGCM82633A004352")
    assert get_response.status_code == 404


# Test 10: Test the DELETE /vehicle/{vin} endpoint with a nonexistent VIN
def test_delete_nonexistent_vehicle(client):
    response = client.delete("/vehicle/AAAAAAAAAAAAAAAAA")

    assert response.status_code == 404
    assert response.json()["detail"] == "Vehicle not found."


# Test 11: Test the POST /vehicle endpoint with malformed JSON
def test_malformed_json(client):
    bad_json = '{"vin": "1HGCM82633A004352" "manufacturer_name": "Honda"}'

    response = client.post(
        "/vehicle",
        content=bad_json,
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400
    assert "detail" in response.json()


# Test 12: Test the POST /vehicle endpoint with invalid vehicle attributes
def test_invalid_vehicle(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": -100,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": -5000,
        "fuel_type": "Gasoline"
    }

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()
    assert len(response.json()["detail"]) == 2


# Test 13: Test the POST /vehicle endpoint with a missing required attribute
def test_missing_attribute(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50
    }

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()


# Test 14: Test the POST /vehicle endpoint with an unexpected attribute
def test_extra_attribute(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline",
        "color": "Blue"
    }

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()


# Test 15: Test the POST /vehicle endpoint with a whitespace-only attribute
def test_whitespace_attribute(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "   ",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert "detail" in response.json()


# Test 16: Test the PUT /vehicle/{vin} endpoint with an attempted VIN change
def test_update_vin_rejected(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    client.post("/vehicle", json=vehicle_data)

    updated_data = vehicle_data.copy()
    updated_data["vin"] = "2HGFA16598H123456"

    response = client.put(
        "/vehicle/1HGCM82633A004352",
        json=updated_data
    )

    assert response.status_code == 422

    get_response = client.get("/vehicle/1HGCM82633A004352")
    assert get_response.status_code == 200
    assert get_response.json()["vin"] == "1HGCM82633A004352"


# Test 17: Test the POST /vehicle endpoint with a null attribute
def test_null_attribute(client):
    vehicle_data = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": None,
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert any(
        error["loc"][-1] == "manufacturer_name"
        for error in response.json()["detail"]
    )


# Test 18: Test the POST /vehicle endpoint with an invalid VIN length
def test_invalid_vin_length(client):
    vehicle_data = {
        "vin": "ABC123",
        "manufacturer_name": "Honda",
        "description": "Four-door sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 18500.50,
        "fuel_type": "Gasoline"
    }

    response = client.post("/vehicle", json=vehicle_data)

    assert response.status_code == 422
    assert any(
        error["loc"][-1] == "vin"
        for error in response.json()["detail"]
    )
