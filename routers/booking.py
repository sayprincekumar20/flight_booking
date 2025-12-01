from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
import uuid
from models import BookingCreate, Booking
from database import db
from dependencies import get_current_user
from routers.tracking import track_page_visit


router = APIRouter(prefix="/bookings", tags=["bookings"])

@router.post("/create", response_model=Booking)
async def create_booking(booking_data: BookingCreate, token: str):
    user = get_current_user(token)
     # Track addons page
    await track_page_visit("addons", token)
    
    flight = next((f for f in db.flights if f["id"] == booking_data.flight_id), None)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    
    # Calculate ancillary total
    ancillary_total = sum(
        ancillary["price"] for ancillary in db.ancillaries 
        if ancillary["id"] in booking_data.ancillary_items
    )
    
    # Create booking
    new_booking = {
        "id": len(db.bookings) + 1,
        "user_id": user.id,
        "pnr": str(uuid.uuid4())[:8].upper(),
        "flight_id": booking_data.flight_id,
        "passengers": booking_data.passengers,
        "total_fare": booking_data.total_fare + ancillary_total,
        "ancillary_items": booking_data.ancillary_items,
        "status": "confirmed",
        "payment_status": "completed",
        "payment_method": booking_data.payment_method,
        "created_at": datetime.utcnow()
    }
    
    db.bookings.append(new_booking)
    return Booking(**new_booking)

@router.get("/my-bookings", response_model=List[Booking])
async def get_my_bookings(token: str):
    user = get_current_user(token)
    user_bookings = [b for b in db.bookings if b["user_id"] == user.id]
    return [Booking(**booking) for booking in user_bookings]


# Update your existing booking.py router

@router.post("/create", response_model=Booking)
async def create_booking(booking_data: BookingCreate, token: str):
    user = get_current_user(token)
    
    # NEW: Track addons page (before payment)
    from routers.tracking import track_page_visit
    await track_page_visit("addons", token)
    
    flight = next((f for f in db.flights if f["id"] == booking_data.flight_id), None)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    
   