# Import relevant packages
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator, ConfigDict

# Create a Pydantic model for vehicle creation with validation rules
class VehicleCreate(BaseModel):

    # This configuration forbids extra fields in the request body and strips leading/trailing whitespace from string fields
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True) 
    
    # Define fields with validation rules for the vehicle creation model
    vin: str = Field(min_length=17, max_length=17)
    manufacturer_name: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    horse_power: int = Field(strict=True, gt=0) # Strict means that Pydantic won't automatically convert non-integer fields into integers
    model_name: str = Field(min_length=1, max_length=100)
    model_year: int = Field(strict=True, ge=1886, le=2027)
    purchase_price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    fuel_type: str = Field(min_length=1, max_length=50)

    # Confirms that vin code is valid, containing only alphanumeric, ASCII characters 
    @field_validator("vin")
    @classmethod
    def validate_vin(cls, vin: str) -> str:
        vin = vin.upper()

        if not vin.isascii() or not vin.isalnum():
            raise ValueError("VIN must be alphanumeric and contain only ASCII characters.")
        return vin

# Create a Pydantic model for vehicle update with validation rules
class VehicleUpdate(BaseModel):

    # This configuration forbids extra fields in the request body and strips leading/trailing whitespace from string fields
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True) 

    # Define fields with validation rules for the vehicle update model
    # Same fields as VehicleCreate, except for vin, which is not included since it is the primary key and should not be updated
    manufacturer_name: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    horse_power: int = Field(strict=True, gt=0)
    model_name: str = Field(min_length=1, max_length=100)
    model_year: int = Field(strict=True, ge=1886, le=2027)
    purchase_price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    fuel_type: str = Field(min_length=1, max_length=50)

# Create a Pydantic model for vehicle response with validation rules
class VehicleResponse(VehicleCreate): # Inherits from VehicleCreate

    model_config = ConfigDict(from_attributes=True) # This allows the model to be created from an ORM model, such as the Vehicle class in app/models.py
