# Import relevant packages/modules
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from fastapi import Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import SessionLocal, create_tables
from app.models import Vehicle
from app.schemas import VehicleCreate, VehicleUpdate, VehicleResponse

# Create FastAPI app instance
app = FastAPI()

# Create custom exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors() # Get the list of validation errors from the exception

    # By default, FastAPI returns a 422 Unprocessable Entity status code for validation errors.
    # However, if the error is due to invalid JSON in the request body, we want to return a 400 Bad Request status code instead.
    if any(error['type'] == 'json_invalid' for error in errors): # Check if any of the errors are value errors
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": jsonable_encoder(errors)})

    # If the error is not due to being unable to parse the JSON body, raise a 422 error
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": jsonable_encoder(errors)}
    )


# Create database session for an API request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

create_tables()  # Create tables in the database if they don't exist

# Create API endpoint for GET request to retrieve all vehicles 
@app.get("/vehicle", response_model=list[VehicleResponse])
def get_vehicles(db: Session = Depends(get_db)):
    vehicles = db.query(Vehicle).all()
    return vehicles

# Create API endpoint for POST request to create a new vehicle
@app.post("/vehicle", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def create_vehicle(vehicle: VehicleCreate, db: Session = Depends(get_db)):
    new_vehicle = Vehicle(**vehicle.model_dump()) # Unpack the vehicle data from the request body and create a new Vehicle instance
    db.add(new_vehicle) # Add the new vehicle to the database session
    try:
        db.commit() # Commit the transaction to save the new vehicle to the database
    except IntegrityError: # Handle the case where a vehicle with the same VIN already exists in the database
        db.rollback() # Rollback the transaction to avoid leaving the session in an inconsistent state
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Vehicle with this VIN already exists.")
    db.refresh(new_vehicle) # Refresh the new vehicle instance to get the updated data from the database
    return new_vehicle # Return the newly created vehicle as the response

# Create API endpoint for GET request to retrieve a vehicle by VIN
@app.get("/vehicle/{vin}", response_model=VehicleResponse)
def get_vehicle(vin: str, db: Session = Depends(get_db)):
    vehicle = db.query(Vehicle).filter(Vehicle.vin == vin).first() # Query the database for a vehicle with the specified VIN
    if vehicle is None: # If no vehicle is found, raise a 404 error
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    return vehicle # Return the found vehicle as the response

# Create API endpoint for PUT request to update a vehicle by VIN
@app.put("/vehicle/{vin}", response_model=VehicleResponse)
def update_vehicle(vin: str, update: VehicleUpdate, db: Session = Depends(get_db)):
    vehicle = db.query(Vehicle).filter(Vehicle.vin == vin).first() # Query the database for a vehicle with the specified VIN
    if vehicle is None: # If no vehicle is found, raise a 404 error
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    
    for key, value in update.model_dump().items(): # Update the vehicle's attributes with the new data from the request body
        setattr(vehicle, key, value)
    
    db.commit() # Commit the transaction to save the updated vehicle to the database
    db.refresh(vehicle) # Refresh the vehicle instance to get the updated data from the database
    return vehicle # Return the updated vehicle as the response

# Create API endpoint for DELETE request to delete a vehicle by VIN
@app.delete("/vehicle/{vin}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(vin: str, db: Session = Depends(get_db)):
    vehicle = db.query(Vehicle).filter(Vehicle.vin == vin).first() # Query the database for a vehicle with the specified VIN
    if vehicle is None: # If no vehicle is found, raise a 404 error
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    
    db.delete(vehicle) # Delete the vehicle from the database session
    db.commit() # Commit the transaction to save the changes to the database
    return None # Return a 204 No Content response to indicate successful deletion

