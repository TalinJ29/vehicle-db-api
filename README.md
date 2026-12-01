# vehicle-db-api
A simple CRUD-style API that's connected to a database containing information about vehicles.

## Technologies Used

- **Python 3.13** — Programming language
- **FastAPI** — REST API framework
- **SQLAlchemy** — Object-Relational Mapper (ORM) for database operations
- **SQLite** — Relational database for persistent vehicle storage
- **Pydantic** — Request and response data validation
- **Pytest** — Automated API testing

## Project Structure

```text
vehicle-db-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
├── tests/
│   ├── __init__.py
│   └── test_vehicle.py
├── .gitignore
├── requirements.txt
└── README.md
```

- `main.py` defines the API endpoints and HTTP error handling.
- `database.py` configures the SQLite database connection and SQLAlchemy sessions.
- `models.py` defines the Vehicle database table.
- `schemas.py` defines request and response validation rules.
- `test_vehicle.py` contains automated API tests.

## Installation and Setup

**Requirements:** Python 3.13 and pip.

Clone the repository:

```bash
git clone https://github.com/TalinJ29/vehicle-db-api.git
cd vehicle-db-api
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment on macOS/Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

Start the FastAPI server from the project's root directory:

```bash
python -m uvicorn app.main:app --reload
```

The API will be available locally at:

`http://127.0.0.1:8000`

FastAPI's automatically generated API documentation is available at:

`http://127.0.0.1:8000/docs`

The SQLite database file (`vehicles.db`) is created automatically when the application initializes.

## Vehicle Data Model

Each vehicle contains the following attributes:

| Attribute | Type | Description |
|---|---|---|
| vin | String | Unique, case-insensitive vehicle identifier |
| manufacturer_name | String | Vehicle manufacturer |
| description | String | Vehicle description |
| horse_power | Integer | Vehicle horsepower |
| model_name | String | Vehicle model |
| model_year | Integer | Vehicle model year |
| purchase_price | Decimal | Vehicle purchase price |
| fuel_type | String | Vehicle fuel type |

The VIN serves as the database's primary key. SQLite's `NOCASE` collation prevents duplicate VINs that differ only in capitalization.

VINs are normalized to uppercase when vehicles are created. The application expects 17-character VINs.

## API Endpoints

| Method | Endpoint | Description | Success Status |
|---|---|---|---|
| GET | `/vehicle` | Retrieve all vehicles | 200 OK |
| POST | `/vehicle` | Create a vehicle | 201 Created |
| GET | `/vehicle/{vin}` | Retrieve a vehicle by VIN | 200 OK |
| PUT | `/vehicle/{vin}` | Update an existing vehicle | 200 OK |
| DELETE | `/vehicle/{vin}` | Delete a vehicle | 204 No Content |

### Example: Create a Vehicle

Send a POST request to `/vehicle` with the following JSON body:

```json
{
  "vin": "1HGCM82633A004352",
  "manufacturer_name": "Honda",
  "description": "Four-door sedan",
  "horse_power": 160,
  "model_name": "Accord",
  "model_year": 2003,
  "purchase_price": 18500.50,
  "fuel_type": "Gasoline"
}
```

Using curl:

```bash
curl -X POST http://127.0.0.1:8000/vehicle \
  -H "Content-Type: application/json" \
  -d '{"vin":"1HGCM82633A004352","manufacturer_name":"Honda","description":"Four-door sedan","horse_power":160,"model_name":"Accord","model_year":2003,"purchase_price":18500.50,"fuel_type":"Gasoline"}'
```

Retrieve all vehicles:

```bash
curl http://127.0.0.1:8000/vehicle
```

Retrieve a specific vehicle:

```bash
curl http://127.0.0.1:8000/vehicle/1HGCM82633A004352
```

## Validation and Error Handling

Pydantic validates incoming vehicle data before database operations.

Validation includes required attributes, field types, numerical constraints, VIN length, and nonempty strings. Unexpected attributes are rejected.

The API uses the following HTTP status codes:

| Status | Meaning |
|---|---|
| 200 | Successful retrieval or update |
| 201 | Vehicle created successfully |
| 204 | Vehicle deleted successfully |
| 400 | Malformed JSON request |
| 404 | Requested vehicle does not exist |
| 422 | Invalid vehicle data or uniqueness violation |

Error responses are JSON-formatted and include details explaining the failure.

## Design Decisions

- **SQLite:** Selected for its simplicity and lack of external server requirements.
- **SQLAlchemy ORM:** Separates database operations from the underlying SQL implementation.
- **Pydantic:** Provides structured validation of incoming and outgoing vehicle data.
- **VIN as primary key:** Uses the vehicle's existing unique identifier rather than introducing an additional database ID.
- **Case-insensitive VIN handling:** Enforced through SQLite's `NOCASE` collation.
- **Immutable VIN:** PUT requests update vehicle attributes without allowing changes to the VIN.
- **Full PUT updates:** All seven non-VIN attributes are required when updating a vehicle.

## Running Automated Tests

The project includes 18 automated tests covering CRUD operations, missing records, duplicate VINs, invalid JSON, invalid attributes, and validation rules.

Run the full test suite from the project root:

```bash
python -m pytest -v
```

Tests use a separate in-memory SQLite database and FastAPI's TestClient, so they do not modify the application's persistent vehicle records.

## Possible Future Improvements

Potential extensions include pagination for vehicle listings, filtering by manufacturer or model year, database migrations, and support for a production database such as PostgreSQL.
