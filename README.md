# Vehicle API

A RESTful CRUD API for managing vehicle records, built with FastAPI and SQLAlchemy.

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Testing**: pytest

## Setup

### Prerequisites

- Python 3.12+

### Installation
```bash
# Clone the repository
git clone https://github.com/anh-ngo-q/apollo-engineering-coding-exercise.git
cd apollo-engineering-coding-exercise

# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Server
```bash
uvicorn app.main:app --reload
```

The API will be available at http://127.0.0.1:8000

API documentation is at http://127.0.0.1:8000/docs

### Running Tests
```bash
python -m pytest -v
```

## API Endpoints

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|-------------|
| GET | `/vehicle` | List all vehicles | 200 |
| POST | `/vehicle` | Create a vehicle | 201 |
| GET | `/vehicle/{vin}` | Get vehicle by VIN | 200 |
| PUT | `/vehicle/{vin}` | Update a vehicle | 200 |
| DELETE | `/vehicle/{vin}` | Delete a vehicle | 204 |

## Vehicle Schema
```json
{
  "vin": "1HGCM82633A004352",
  "manufacturer_name": "Honda",
  "description": "A reliable sedan",
  "horse_power": 200,
  "model_name": "Accord",
  "model_year": 2023,
  "purchase_price": "28999.99",
  "fuel_type": "Gasoline"
}
```

## Error Handling

- **400 Bad Request**: Invalid JSON format
- **404 Not Found**: Vehicle with specified VIN does not exist
- **409 Conflict**: Vehicle with specified VIN already exists
- **422 Unprocessable Entity**: Validation error (missing/invalid fields)

## Project Structure
```
├── app/
│   ├── __init__.py
│   ├── database.py    # Database connection
│   ├── models.py      # SQLAlchemy models
│   ├── schemas.py     # Pydantic validation
│   └── main.py        # API endpoints
├── tests/
│   ├── __init__.py
│   └── test_api.py    # pytest tests
├── requirements.txt
└── README.md
```