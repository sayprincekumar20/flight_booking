from datetime import datetime
from typing import Optional,Dict,Any
from models import PageType, PageVisit, TrackingData, UserSession, UserType, CabinClass, AncillaryType, PaymentMethod

import json
import os

class Database:
    def __init__(self):
        self.users = {}
        self.flights = []
        self.bookings = []
        self.ancillaries = []
        self.payment_offers = []
        self.user_behavior = {}
        
        
        #Tracking data storage
        self.user_sessions = {}  # session_id -> UserSession
        self.page_visits = []    # List of PageVisit objects
        self.active_sessions = {}  # user_id -> session_id
        
        # json file paths
        self.tracking_data_file="data/tracking_data.json"
        self.user_behavior_file="data/user_behavior.json"
        
        # Create data directory if it doesn't exist
        os.makedirs("data", exist_ok=True)
        
        
        self.initialize_data()
        self.load_tracking_data()  # NEW: Load existing tracking data

    #NEW:JSON Save/Load methods
    def save_tracking_data(self):
        """Save all tracking data to JSON files"""
        try:
            # Save tracking data
            tracking_data = {
                "user_sessions": {
                    session_id: {
                        "user_id": session.user_id,
                        "session_id": session.session_id,
                        "current_page": session.current_page,
                        "page_start_time": session.page_start_time.isoformat(),
                        "journey_start_time": session.journey_start_time.isoformat(),
                        "pages_visited": session.pages_visited,
                        "dwell_times": session.dwell_times
                    }
                    for session_id, session in self.user_sessions.items()
                },
                "page_visits": [
                    {
                        "user_id": visit.user_id,
                        "page": visit.page,
                        "timestamp": visit.timestamp.isoformat(),
                        "dwell_time": visit.dwell_time,
                        "session_id": visit.session_id
                    }
                    for visit in self.page_visits
                ],
                "active_sessions": self.active_sessions,
                "last_updated": datetime.utcnow().isoformat()
            }
            
            with open(self.tracking_data_file, 'w') as f:
                json.dump(tracking_data, f, indent=2)
            
            # Save user behavior data
            behavior_data = {
                "user_behavior": self.user_behavior,
                "last_updated": datetime.utcnow().isoformat()
            }
            
            with open(self.user_behavior_file, 'w') as f:
                json.dump(behavior_data, f, indent=2)
                
            print(f"Tracking data saved successfully at {datetime.utcnow()}")
            
        except Exception as e:
            print(f"Error saving tracking data: {e}")
    
    def load_tracking_data(self):
        """Load tracking data from JSON files"""
        try:
            # Load tracking data
            if os.path.exists(self.tracking_data_file):
                with open(self.tracking_data_file, 'r') as f:
                    tracking_data = json.load(f)
                
                # Reconstruct user sessions
                for session_id, session_data in tracking_data.get("user_sessions", {}).items():
                    self.user_sessions[session_id] = UserSession(
                        user_id=session_data["user_id"],
                        session_id=session_data["session_id"],
                        current_page=session_data["current_page"],
                        page_start_time=datetime.fromisoformat(session_data["page_start_time"]),
                        journey_start_time=datetime.fromisoformat(session_data["journey_start_time"]),
                        pages_visited=session_data["pages_visited"],
                        dwell_times=session_data["dwell_times"]
                    )
                
                # Reconstruct page visits
                self.page_visits = [
                    PageVisit(
                        user_id=visit_data["user_id"],
                        page=visit_data["page"],
                        timestamp=datetime.fromisoformat(visit_data["timestamp"]),
                        dwell_time=visit_data["dwell_time"],
                        session_id=visit_data["session_id"]
                    )
                    for visit_data in tracking_data.get("page_visits", [])
                ]
                
                self.active_sessions = tracking_data.get("active_sessions", {})
                print(f"Loaded {len(self.user_sessions)} user sessions and {len(self.page_visits)} page visits")
            
            # Load user behavior data
            if os.path.exists(self.user_behavior_file):
                with open(self.user_behavior_file, 'r') as f:
                    behavior_data = json.load(f)
                
                self.user_behavior = behavior_data.get("user_behavior", {})
                print(f"Loaded behavior data for {len(self.user_behavior)} users")
                
        except Exception as e:
            print(f"Error loading tracking data: {e}")
    
    def auto_save(self):
        """Auto-save tracking data (call this periodically)"""
        self.save_tracking_data()

    
    
    def initialize_data(self):
        # Sample users with more diverse data
        self.users = {
            "john@example.com": {
                "id": 1, "email": "john@example.com", "full_name": "John Doe",
                "phone": "+91-9876543210", "loyalty_tier": "gold", 
                "user_type": UserType.EXISTING_BOOKING, "password": "password",
                "created_at": datetime.utcnow()
            },
            "priya@example.com": {
                "id": 2, "email": "priya@example.com", "full_name": "Priya Sharma",
                "phone": "+91-9876543211", "loyalty_tier": "standard",
                "user_type": UserType.PRICE_SENSITIVE, "password": "password",
                "created_at": datetime.utcnow()
            },
            "rahul@example.com": {
                "id": 3, "email": "rahul@example.com", "full_name": "Rahul Kumar",
                "phone": "+91-9876543212", "loyalty_tier": "silver",
                "user_type": UserType.ANCILLARY_LOVER, "password": "password",
                "created_at": datetime.utcnow()
            },
            "meera@example.com": {
                "id": 4, "email": "meera@example.com", "full_name": "Meera Patel",
                "phone": "+91-9876543213", "loyalty_tier": "standard",
                "user_type": UserType.PAYMENT_DROPOFF, "password": "password",
                "created_at": datetime.utcnow()
            },
            "anil@example.com": {
                "id": 5, "email": "anil@example.com", "full_name": "Anil Verma",
                "phone": "+91-9876543214", "loyalty_tier": "platinum",
                "user_type": UserType.NEW_USER, "password": "password",
                "created_at": datetime.utcnow()
            },
            "sneha@example.com": {
                "id": 6, "email": "sneha@example.com", "full_name": "Sneha Gupta",
                "phone": "+91-9876543215", "loyalty_tier": "gold",
                "user_type": UserType.ANCILLARY_LOVER, "password": "password",
                "created_at": datetime.utcnow()
            }
        }
        
        # Sample flights with multiple routes and dates
        self.flights = [
            # Delhi to Mumbai flights
            {
                "id": 1, "airline": "IndiGo", "flight_number": "6E-101",
                "origin": "DEL", "destination": "BOM",
                "departure_time": datetime(2025, 12, 15, 8, 0),
                "arrival_time": datetime(2025, 12, 15, 10, 30),
                "duration": 150, "price": 4500.0, "available_seats": 12,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Lite"
            },
            {
                "id": 2, "airline": "IndiGo", "flight_number": "6E-102",
                "origin": "DEL", "destination": "BOM",
                "departure_time": datetime(2025, 12, 15, 14, 0),
                "arrival_time": datetime(2025, 12, 15, 16, 30),
                "duration": 150, "price": 5200.0, "available_seats": 5,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Flex"
            },
            {
                "id": 3, "airline": "Air India", "flight_number": "AI-865",
                "origin": "DEL", "destination": "BOM",
                "departure_time": datetime(2025, 12, 15, 11, 30),
                "arrival_time": datetime(2025, 12, 15, 14, 0),
                "duration": 150, "price": 6800.0, "available_seats": 8,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Flex"
            },
            {
                "id": 4, "airline": "Vistara", "flight_number": "UK-945",
                "origin": "DEL", "destination": "BOM",
                "departure_time": datetime(2025, 12, 15, 19, 0),
                "arrival_time": datetime(2025, 12, 15, 21, 30),
                "duration": 150, "price": 7500.0, "available_seats": 3,
                "cabin_class": CabinClass.BUSINESS, "fare_family": "Premium"
            },
            
            # Delhi to Bangalore flights
            {
                "id": 5, "airline": "IndiGo", "flight_number": "6E-531",
                "origin": "DEL", "destination": "BLR",
                "departure_time": datetime(2025, 12, 16, 6, 0),
                "arrival_time": datetime(2025, 12, 16, 9, 0),
                "duration": 180, "price": 6200.0, "available_seats": 15,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Lite"
            },
            {
                "id": 6, "airline": "Air India", "flight_number": "AI-807",
                "origin": "DEL", "destination": "BLR",
                "departure_time": datetime(2025, 12, 16, 13, 0),
                "arrival_time": datetime(2025, 12, 16, 16, 15),
                "duration": 195, "price": 8500.0, "available_seats": 7,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Flex"
            },
            
            # Mumbai to Chennai flights
            {
                "id": 7, "airline": "IndiGo", "flight_number": "6E-543",
                "origin": "BOM", "destination": "MAA",
                "departure_time": datetime(2025, 12, 17, 9, 30),
                "arrival_time": datetime(2025, 12, 17, 11, 45),
                "duration": 135, "price": 4800.0, "available_seats": 10,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Lite"
            },
            
            # Delhi to Kolkata flights
            {
                "id": 8, "airline": "SpiceJet", "flight_number": "SG-123",
                "origin": "DEL", "destination": "CCU",
                "departure_time": datetime(2025, 12, 18, 7, 0),
                "arrival_time": datetime(2025, 12, 18, 9, 15),
                "duration": 135, "price": 4200.0, "available_seats": 20,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Lite"
            },
            
            # Bangalore to Hyderabad flights
            {
                "id": 9, "airline": "IndiGo", "flight_number": "6E-721",
                "origin": "BLR", "destination": "HYD",
                "departure_time": datetime(2025, 12, 19, 18, 0),
                "arrival_time": datetime(2025, 12, 19, 19, 15),
                "duration": 75, "price": 3500.0, "available_seats": 25,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Lite"
            },
            
            # Mumbai to Delhi (return flights)
            {
                "id": 10, "airline": "IndiGo", "flight_number": "6E-202",
                "origin": "BOM", "destination": "DEL",
                "departure_time": datetime(2025, 12, 20, 8, 0),
                "arrival_time": datetime(2025, 12, 20, 10, 30),
                "duration": 150, "price": 4700.0, "available_seats": 18,
                "cabin_class": CabinClass.ECONOMY, "fare_family": "Lite"
            }
        ]
        
        # Sample ancillaries with more variety
        self.ancillaries = [
            # Seat selection
            {"id": 1, "name": "Window Seat", "type": AncillaryType.SEAT, "price": 300.0, "description": "Preferred window seat with view"},
            {"id": 2, "name": "Aisle Seat", "type": AncillaryType.SEAT, "price": 250.0, "description": "Aisle seat for easy access"},
            {"id": 3, "name": "Extra Legroom Seat", "type": AncillaryType.SEAT, "price": 600.0, "description": "Seat with extra legroom space"},
            {"id": 4, "name": "Front Row Seat", "type": AncillaryType.SEAT, "price": 400.0, "description": "Seat in front row for quick exit"},
            
            # Meals
            {"id": 5, "name": "Vegetarian Meal", "type": AncillaryType.MEAL, "price": 200.0, "description": "Special vegetarian meal option"},
            {"id": 6, "name": "Non-Vegetarian Meal", "type": AncillaryType.MEAL, "price": 250.0, "description": "Chicken or fish meal option"},
            {"id": 7, "name": "Jain Meal", "type": AncillaryType.MEAL, "price": 300.0, "description": "Special Jain meal without root vegetables"},
            {"id": 8, "name": "Child Meal", "type": AncillaryType.MEAL, "price": 180.0, "description": "Special meal for children"},
            
            # Baggage
            {"id": 9, "name": "15kg Extra Baggage", "type": AncillaryType.BAGGAGE, "price": 600.0, "description": "Additional 15kg check-in baggage"},
            {"id": 10, "name": "20kg Extra Baggage", "type": AncillaryType.BAGGAGE, "price": 800.0, "description": "Additional 20kg check-in baggage"},
            {"id": 11, "name": "25kg Extra Baggage", "type": AncillaryType.BAGGAGE, "price": 1000.0, "description": "Additional 25kg check-in baggage"},
            
            # Priority Services
            {"id": 12, "name": "Priority Boarding", "type": AncillaryType.PRIORITY, "price": 400.0, "description": "Priority check-in and boarding"},
            {"id": 13, "name": "Fast Track", "type": AncillaryType.PRIORITY, "price": 300.0, "description": "Fast track security clearance"},
            
            # Insurance
            {"id": 14, "name": "Travel Insurance", "type": AncillaryType.INSURANCE, "price": 500.0, "description": "Comprehensive travel insurance coverage"},
            {"id": 15, "name": "Flight Delay Insurance", "type": AncillaryType.INSURANCE, "price": 200.0, "description": "Coverage for flight delays"},
            
            # Lounge Access
            {"id": 16, "name": "Airport Lounge Access", "type": AncillaryType.LOUNGE, "price": 800.0, "description": "Access to airport lounge before flight"}
        ]
        
        # Sample payment offers
        self.payment_offers = [
            {
                "id": 1, "name": "HDFC Bank Offer", "description": "10% instant discount on HDFC credit cards",
                "discount_type": "percentage", "discount_value": 10.0,
                "payment_methods": [PaymentMethod.CREDIT_CARD],
                "eligibility_rules": {"min_amount": 3000, "banks": ["HDFC"]}
            },
            {
                "id": 2, "name": "ICICI Bank Offer", "description": "Flat ₹500 cashback on ICICI debit cards",
                "discount_type": "fixed", "discount_value": 500.0,
                "payment_methods": [PaymentMethod.DEBIT_CARD],
                "eligibility_rules": {"min_amount": 5000, "banks": ["ICICI"]}
            },
            {
                "id": 3, "name": "UPI Cashback", "description": "Flat ₹200 cashback on UPI payments",
                "discount_type": "fixed", "discount_value": 200.0,
                "payment_methods": [PaymentMethod.UPI],
                "eligibility_rules": {"min_amount": 3000}
            },
            {
                "id": 4, "name": "PayTM Wallet Offer", "description": "15% cashback up to ₹300 on PayTM wallet",
                "discount_type": "percentage", "discount_value": 15.0,
                "payment_methods": [PaymentMethod.WALLET],
                "eligibility_rules": {"min_amount": 2000, "max_discount": 300}
            },
            {
                "id": 5, "name": "No Cost EMI", "description": "Pay in 3 easy EMIs with no cost",
                "discount_type": "fixed", "discount_value": 0.0,
                "payment_methods": [PaymentMethod.EMI],
                "eligibility_rules": {"min_amount": 8000}
            },
            {
                "id": 6, "name": "SBI Card Offer", "description": "12% discount on SBI credit cards",
                "discount_type": "percentage", "discount_value": 12.0,
                "payment_methods": [PaymentMethod.CREDIT_CARD],
                "eligibility_rules": {"min_amount": 4000, "banks": ["SBI"]}
            }
        ]
        
        # Sample bookings for existing users
        self.bookings = [
            {
                "id": 1, "user_id": 1, "pnr": "ABC123", "flight_id": 1, "passengers": 2,
                "total_fare": 9600.0, "ancillary_items": [1, 5, 9], "ancillary_total": 1100.0,
                "status": "confirmed", "payment_status": "completed", "payment_method": PaymentMethod.CREDIT_CARD,
                "created_at": datetime(2024, 1, 15, 10, 30)
            },
            {
                "id": 2, "user_id": 3, "pnr": "DEF456", "flight_id": 2, "passengers": 1,
                "total_fare": 6450.0, "ancillary_items": [1, 5, 10, 12, 14], "ancillary_total": 1250.0,
                "status": "confirmed", "payment_status": "completed", "payment_method": PaymentMethod.UPI,
                "created_at": datetime(2024, 1, 20, 14, 15)
            },
            {
                "id": 3, "user_id": 6, "pnr": "GHI789", "flight_id": 5, "passengers": 3,
                "total_fare": 20100.0, "ancillary_items": [2, 6, 9, 16], "ancillary_total": 1500.0,
                "status": "confirmed", "payment_status": "completed", "payment_method": PaymentMethod.CREDIT_CARD,
                "created_at": datetime(2024, 1, 25, 16, 45)
            }
        ]
        
        # Sample user behavior data
        self.user_behavior = {
            1: {  # John - Existing Booking
                "pages_visited": ["search", "flight_selection", "addons", "payment"],
                "dwell_time": {"search": 45.2, "flight_selection": 120.5, "addons": 60.8, "payment": 30.1},
                "dropoff_page": None,
                "ancillary_purchase_history": [
                    {"items": [1, 5, 9], "total": 1100.0, "date": "2024-01-15"},
                    {"items": [2, 6, 12], "total": 900.0, "date": "2023-12-10"}
                ],
                "payment_attempts": 3,
                "payment_success_rate": 1.0
            },
            2: {  # Priya - Price Sensitive
                "pages_visited": ["search", "flight_selection"],
                "dwell_time": {"search": 180.5, "flight_selection": 300.2},
                "dropoff_page": "flight_selection",
                "ancillary_purchase_history": [],
                "payment_attempts": 2,
                "payment_success_rate": 0.5
            },
            3: {  # Rahul - Ancillary Lover
                "pages_visited": ["search", "flight_selection", "addons", "payment"],
                "dwell_time": {"search": 30.1, "flight_selection": 45.2, "addons": 180.5, "payment": 25.3},
                "dropoff_page": None,
                "ancillary_purchase_history": [
                    {"items": [1, 5, 10, 12, 14], "total": 1250.0, "date": "2024-01-20"},
                    {"items": [3, 7, 11, 13, 16], "total": 2000.0, "date": "2023-11-15"},
                    {"items": [1, 6, 9, 12], "total": 1350.0, "date": "2023-10-05"}
                ],
                "payment_attempts": 5,
                "payment_success_rate": 1.0
            },
            4: {  # Meera - Payment Drop-off
                "pages_visited": ["search", "flight_selection", "addons", "payment"],
                "dwell_time": {"search": 60.2, "flight_selection": 90.5, "addons": 45.1, "payment": 600.8},
                "dropoff_page": "payment",
                "ancillary_purchase_history": [
                    {"items": [2, 5], "total": 450.0, "date": "2023-09-20"}
                ],
                "payment_attempts": 8,
                "payment_success_rate": 0.25
            }
        }

    # NEW: Session management methods
    def create_user_session(self, user_id: int, initial_page: PageType) -> str:
        """Create a new session for user"""
        session_id = f"session_{user_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        
        session = UserSession(
            user_id=user_id,
            session_id=session_id,
            current_page=initial_page,
            page_start_time=datetime.utcnow(),
            journey_start_time=datetime.utcnow(),
            pages_visited=[initial_page]
        )
        
        self.user_sessions[session_id] = session
        self.active_sessions[user_id] = session_id
        self.auto_save()
        return session_id
    
    def update_user_page(self, user_id: int, new_page: PageType):
        """Update user's current page and track dwell time"""
        session_id = self.active_sessions.get(user_id)
        if not session_id or session_id not in self.user_sessions:
            return
        
        session = self.user_sessions[session_id]
        
        # Calculate dwell time for previous page
        if session.current_page:
            dwell_time = (datetime.utcnow() - session.page_start_time).total_seconds()
            session.dwell_times[session.current_page] = dwell_time
            
            # Record page visit
            page_visit = PageVisit(
                user_id=user_id,
                page=session.current_page,
                timestamp=session.page_start_time,
                dwell_time=dwell_time,
                session_id=session_id
            )
            self.page_visits.append(page_visit)
        
        # Update to new page
        session.current_page = new_page
        session.page_start_time = datetime.utcnow()
        if new_page not in session.pages_visited:
            session.pages_visited.append(new_page)
        self.auto_save()    
    
    def get_current_page(self, user_id: int) -> Optional[PageType]:
        """Get user's current page"""
        session_id = self.active_sessions.get(user_id)
        if session_id and session_id in self.user_sessions:
            return self.user_sessions[session_id].current_page
        return None
    
    # def get_tracking_data(self) -> TrackingData:
    #     """Export all tracking data as JSON-serializable object"""
    #     return TrackingData(
    #         user_sessions={k: v.dict() for k, v in self.user_sessions.items()},
    #         page_visits=[visit.dict() for visit in self.page_visits],
    #         user_behavior=self.user_behavior
    #     )
        
    def get_tracking_data(self) -> TrackingData:
        """Export all tracking data as JSON-serializable object"""
        # Convert UserSession objects to dictionaries
        user_sessions_dict = {}
        for session_id, session in self.user_sessions.items():
            user_sessions_dict[session_id] = {
                "user_id": session.user_id,
                "session_id": session.session_id,
                "current_page": session.current_page,
                "page_start_time": session.page_start_time,
                "journey_start_time": session.journey_start_time,
                "pages_visited": session.pages_visited,
                "dwell_times": session.dwell_times
            }
        
        # Convert PageVisit objects to dictionaries
        page_visits_list = []
        for visit in self.page_visits:
            page_visits_list.append({
                "user_id": visit.user_id,
                "page": visit.page,
                "timestamp": visit.timestamp,
                "dwell_time": visit.dwell_time,
                "session_id": visit.session_id
            })
        
        return TrackingData(
            user_sessions=user_sessions_dict,
            page_visits=page_visits_list,
            user_behavior=self.user_behavior
        )    
# Global database instance
db = Database()