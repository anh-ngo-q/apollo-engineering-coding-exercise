from decimal import Decimal
from pydantic import BaseModel, Field, field_validator


class VehicleBase(BaseModel):
    model_config = {"protected_namespaces": ()}

    manufacturer_name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1, max_length=500)
    horse_power: int = Field(..., gt=0)
    model_name: str = Field(..., min_length=1, max_length=100)
    model_year: int = Field(..., ge=1886, le=2100)
    purchase_price: Decimal = Field(..., gt=0, decimal_places=2)
    fuel_type: str = Field(..., min_length=1, max_length=50)


class VehicleCreate(VehicleBase):
    vin: str = Field(..., min_length=1, max_length=17)

    @field_validator("vin")
    @classmethod
    def normalize_vin(cls, v: str) -> str:
        return v.strip().upper()


class VehicleUpdate(VehicleBase):
    pass


class VehicleResponse(VehicleBase):
    vin: str

    model_config = {"from_attributes": True, "protected_namespaces": ()}