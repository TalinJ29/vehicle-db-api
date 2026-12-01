# Import relevant packages
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base

# Create local file that stores SQLite database 
DATABASE_URL = "sqlite:///./vehicles.db"

# This creates an engine that allows communnication with the SQLite database through SQLAlchemy
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# This creates new temporary sessions where we can interact with the database
SessionLocal = sessionmaker(bind=engine)

# This function creates the tables in the database based on the models defined in app/models.py
def create_tables():
    Base.metadata.create_all(bind=engine)