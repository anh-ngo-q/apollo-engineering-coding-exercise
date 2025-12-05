from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from typing import List

from .database import engine, get_db, Base
from .models import Vehicle
from .schemas import VehicleCreate, VehicleUpdate, VehicleResponse

from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError
import json

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Vehicle API", version="1.0.0")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # check if it's a JSON decode error (should be 400, not 422)
    for error in exc.errors():
        if error["type"] == "json_invalid":
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"detail": "Invalid JSON format"}
            )
    
    # otherwise it's a validation error (422)
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"][1:]),
            "message": error["msg"],
            "type": error["type"]
        })
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation error", "errors": errors}
    )

def get_vehicle_or_404(db: Session, vin: str) -> Vehicle:
    normalized_vin = vin.strip().upper()
    vehicle = db.query(Vehicle).filter(Vehicle.vin == normalized_vin).first()
    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with VIN '{vin}' not found"
        )
    return vehicle


@app.get("/vehicle", response_model=List[VehicleResponse])
def get_all_vehicles(db: Session = Depends(get_db)):
    return db.query(Vehicle).all()


@app.post("/vehicle", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def create_vehicle(vehicle: VehicleCreate, db: Session = Depends(get_db)):
    existing = db.query(Vehicle).filter(Vehicle.vin == vehicle.vin).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Vehicle with VIN '{vehicle.vin}' already exists"
        )
    
    db_vehicle = Vehicle(
        vin=vehicle.vin,
        manufacturer_name=vehicle.manufacturer_name,
        description=vehicle.description,
        horse_power=vehicle.horse_power,
        model_name=vehicle.model_name,
        model_year=vehicle.model_year,
        purchase_price=vehicle.purchase_price,
        fuel_type=vehicle.fuel_type
    )
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle


@app.get("/vehicle/{vin}", response_model=VehicleResponse)
def get_vehicle(vin: str, db: Session = Depends(get_db)):
    return get_vehicle_or_404(db, vin)


@app.put("/vehicle/{vin}", response_model=VehicleResponse)
def update_vehicle(vin: str, vehicle: VehicleUpdate, db: Session = Depends(get_db)):
    db_vehicle = get_vehicle_or_404(db, vin)
    
    db_vehicle.manufacturer_name = vehicle.manufacturer_name
    db_vehicle.description = vehicle.description
    db_vehicle.horse_power = vehicle.horse_power
    db_vehicle.model_name = vehicle.model_name
    db_vehicle.model_year = vehicle.model_year
    db_vehicle.purchase_price = vehicle.purchase_price
    db_vehicle.fuel_type = vehicle.fuel_type
    
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle


@app.delete("/vehicle/{vin}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(vin: str, db: Session = Depends(get_db)):
    db_vehicle = get_vehicle_or_404(db, vin)
    db.delete(db_vehicle)
    db.commit()
    return None