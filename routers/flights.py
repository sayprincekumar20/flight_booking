from fastapi import APIRouter, HTTPException
from typing import List
from models import FlightSearch, Flight, AncillaryItem, PaymentOffer
from database import db
from dependencies import get_current_user
from routers.tracking import track_page_visit


router = APIRouter(prefix="/flights", tags=["flights"])

@router.post("/search", response_model=List[Flight])
async def search_flights(search: FlightSearch, token: str):
    user = get_current_user(token)
     # Track page visit
    await track_page_visit("search", token)
    
    filtered_flights = [
        flight for flight in db.flights 
        if flight["origin"] == search.origin 
        and flight["destination"] == search.destination
        and flight["departure_time"].date() == search.departure_date
    ]
    return [Flight(**flight) for flight in filtered_flights]

@router.get("/{flight_id}", response_model=Flight)
async def get_flight_details(flight_id: int, token: str):
    user = get_current_user(token)
      # Track flight selection page
    await track_page_visit("flight_selection", token)
    
    flight = next((f for f in db.flights if f["id"] == flight_id), None)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    return Flight(**flight)

@router.get("/ancillaries/all", response_model=List[AncillaryItem])
async def get_all_ancillaries(token: str):
    user = get_current_user(token)
    return [AncillaryItem(**item) for item in db.ancillaries]

@router.get("/payment-offers/all", response_model=List[PaymentOffer])
async def get_payment_offers(token: str):
    user = get_current_user(token)
    return [PaymentOffer(**offer) for offer in db.payment_offers]


# Update your existing flights.py router

@router.post("/search", response_model=List[Flight])
async def search_flights(search: FlightSearch, token: str):
    user = get_current_user(token)
    
    # NEW: Track page visit
    from routers.tracking import track_page_visit
    await track_page_visit("search", token)
    
    filtered_flights = [
        flight for flight in db.flights 
        if flight["origin"] == search.origin 
        and flight["destination"] == search.destination
        and flight["departure_time"].date() == search.departure_date
    ]
    return [Flight(**flight) for flight in filtered_flights]

@router.get("/{flight_id}", response_model=Flight)
async def get_flight_details(flight_id: int, token: str):
    user = get_current_user(token)
    
    # NEW: Track flight selection page
    from routers.tracking import track_page_visit
    await track_page_visit("flight_selection", token)
    
    flight = next((f for f in db.flights if f["id"] == flight_id), None)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    return Flight(**flight)