from models import *
from database import SessionLocal
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_sample_users_data():
    """Return sample user data for initialization"""
    hashed_password = pwd_context.hash("password")
    return [
        {
            "email": "john@example.com",
            "full_name": "John Doe",
            "phone": "+91-9876543210",
            "loyalty_tier": "gold",
            "user_type": "existing_booking",
            "hashed_password": hashed_password
        },
        {
            "email": "priya@example.com", 
            "full_name": "Priya Sharma",
            "phone": "+91-9876543211",
            "loyalty_tier": "standard",
            "user_type": "price_sensitive",
            "hashed_password": hashed_password
        },
        {
            "email": "rahul@example.com",
            "full_name": "Rahul Kumar", 
            "phone": "+91-9876543212",
            "loyalty_tier": "silver",
            "user_type": "ancillary_lover",
            "hashed_password": hashed_password
        },
        {
            "email": "meera@example.com",
            "full_name": "Meera Patel",
            "phone": "+91-9876543213", 
            "loyalty_tier": "standard",
            "user_type": "payment_dropoff",
            "hashed_password": hashed_password
        }
    ]

def get_sample_flights_data():
    return [
        {
            "airline": "IndiGo",
            "flight_number": "6E-101",
            "origin": "DEL",
            "destination": "BOM", 
            "departure_time": datetime(2024, 2, 15, 8, 0),
            "arrival_time": datetime(2024, 2, 15, 10, 30),
            "duration": 150,
            "price": 4500.0,
            "available_seats": 12,
            "cabin_class": "economy",
            "fare_family": "Lite"
        },
        {
            "airline": "IndiGo",
            "flight_number": "6E-102",
            "origin": "DEL",
            "destination": "BOM",
            "departure_time": datetime(2024, 2, 15, 14, 0),
            "arrival_time": datetime(2024, 2, 15, 16, 30),
            "duration": 150,
            "price": 5200.0,
            "available_seats": 5,
            "cabin_class": "economy",
            "fare_family": "Flex"
        }
    ]

def get_sample_ancillaries_data():
    return [
        {
            "name": "Window Seat",
            "type": "seat",
            "price": 300.0,
            "description": "Preferred window seat with extra legroom"
        },
        {
            "name": "Aisle Seat", 
            "type": "seat",
            "price": 250.0,
            "description": "Aisle seat for easy access"
        },
        {
            "name": "Vegetarian Meal",
            "type": "meal",
            "price": 200.0,
            "description": "Special vegetarian meal"
        }
    ]

def initialize_sample_data(db: Session):
    """Initialize database with sample data"""
    
    # Check if data already exists
    if db.query(UserDB).count() == 0:
        # Add sample users
        for user_data in get_sample_users_data():
            db_user = UserDB(**user_data)
            db.add(db_user)
        
        # Add sample flights
        for flight_data in get_sample_flights_data():
            db_flight = FlightDB(**flight_data)
            db.add(db_flight)
        
        # Add sample ancillaries
        for ancillary_data in get_sample_ancillaries_data():
            db_ancillary = AncillaryItemDB(**ancillary_data)
            db.add(db_ancillary)
        
        db.commit()