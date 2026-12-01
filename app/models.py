# Import necessary packages/modules
from decimal import Decimal
from sqlalchemy import Column, Integer, String, Numeric
from sqlalchemy.orm import DeclarativeBase

# Define base class from SQLAlchemy
class Base(DeclarativeBase):
    pass

# Create a Vehicle class that acts like the vehicle database for the project
class Vehicle(Base):
    __tablename__ = 'vehicle'

    vin = Column(String(17, collation="NOCASE"), primary_key=True)

    manufacturer_name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=False)
    horse_power = Column(Integer, nullable=False)
    model_name = Column(String(100), nullable=False)
    model_year = Column(Integer, nullable=False)
    purchase_price = Column(Numeric(10, 2), nullable=False)
    fuel_type = Column(String(50), nullable=False)