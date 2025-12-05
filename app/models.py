from sqlalchemy import Column, String, Integer, Numeric
from .database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    vin = Column(String(17), primary_key=True, index=True)
    manufacturer_name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=False)
    horse_power = Column(Integer, nullable=False)
    model_name = Column(String(100), nullable=False)
    model_year = Column(Integer, nullable=False)
    purchase_price = Column(Numeric(12, 2), nullable=False)
    fuel_type = Column(String(50), nullable=False)