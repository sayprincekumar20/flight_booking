from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum

class UserType(str, Enum):
    NEW_USER = "new_user"
    EXISTING_BOOKING = "existing_booking"
    PRICE_SENSITIVE = "price_sensitive"
    ANCILLARY_LOVER = "ancillary_lover"
    PAYMENT_DROPOFF = "payment_dropoff"

class TripType(str, Enum):
    ONE_WAY = "one_way"
    ROUND_TRIP = "round_trip"

class CabinClass(str, Enum):
    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"
    FIRST = "first"

class AncillaryType(str, Enum):
    SEAT = "seat"
    MEAL = "meal"
    BAGGAGE = "baggage"
    PRIORITY = "priority"
    INSURANCE = "insurance"
    LOUNGE = "lounge"

class PaymentMethod(str, Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    UPI = "upi"
    NETBANKING = "netbanking"
    WALLET = "wallet"
    EMI = "emi"

class UserBase(BaseModel):
    email: str
    full_name: str
    phone: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    loyalty_tier: str = "standard"
    created_at: datetime
    user_type: UserType = UserType.NEW_USER

class FlightSearch(BaseModel):
    origin: str
    destination: str
    departure_date: date
    return_date: Optional[date] = None
    passengers: int = 1
    cabin_class: CabinClass = CabinClass.ECONOMY
    trip_type: TripType = TripType.ONE_WAY

class Flight(BaseModel):
    id: int
    airline: str
    flight_number: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    duration: int
    price: float
    available_seats: int
    cabin_class: CabinClass
    fare_family: str

class AncillaryItem(BaseModel):
    id: int
    name: str
    type: AncillaryType
    price: float
    description: str

class BookingBase(BaseModel):
    flight_id: int
    passengers: int
    total_fare: float
    ancillary_items: List[int] = []

class BookingCreate(BookingBase):
    payment_method: PaymentMethod

class Booking(BookingBase):
    id: int
    user_id: int
    pnr: str
    status: str
    created_at: datetime
    payment_status: str
    ancillary_total: float = 0.0
    payment_method: PaymentMethod

class UserBehavior(BaseModel):
    user_id: int
    pages_visited: List[str] = []
    dwell_time: Dict[str, float] = {}
    dropoff_page: Optional[str] = None
    ancillary_purchase_history: List[Dict[str, Any]] = []
    payment_attempts: int = 0
    payment_success_rate: float = 0.0

class AIWidgetConfig(BaseModel):
    component_type: str
    title: str
    body: str
    cta_list: List[Dict[str, str]]
    priority: str = "medium"
    icon: Optional[str] = None

class PaymentOffer(BaseModel):
    id: int
    name: str
    description: str
    discount_type: str
    discount_value: float
    payment_methods: List[PaymentMethod]
    eligibility_rules: Dict[str, Any]

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

class AIContext(BaseModel):
    current_page: str
    search_data: Optional[Dict[str, Any]] = None
    selected_flight: Optional[Dict[str, Any]] = None
    cart_data: Optional[Dict[str, Any]] = None

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: User
    
    
    
### tracking models ###

class PageType(str, Enum):
    SEARCH = "search"
    FLIGHT_SELECTION = "flight_selection"
    ADDONS = "addons"
    PAYMENT = "payment"
    CONFIRMATION = "confirmation"

class UserSession(BaseModel):
    user_id: int
    session_id: str
    current_page: PageType
    page_start_time: datetime
    journey_start_time: datetime
    pages_visited: List[PageType] = []
    dwell_times: Dict[PageType, float] = {}

class PageVisit(BaseModel):
    user_id: int
    page: PageType
    timestamp: datetime
    dwell_time: Optional[float] = None
    session_id: str

class TrackingData(BaseModel):
    user_sessions: Dict[str, Dict[str, Any]]  # Changed from UserSession to Dict
    page_visits: List[Dict[str, Any]]         # Changed from PageVisit to Dict  
    user_behavior: Dict[int, Dict[str, Any]]  # Changed from UserBehavior to Dict
    
class PaymentRequest(BaseModel):
    booking_id: int
    payment_method: PaymentMethod
    amount: float
    card_number: Optional[str] = None
    upi_id: Optional[str] = None
    wallet_type: Optional[str] = None

class PaymentResponse(BaseModel):
    success: bool
    message: str
    transaction_id: str
    payment_status: str = "completed"    