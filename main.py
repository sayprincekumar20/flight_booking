from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
#from routers import payment
import routers.auth as auth
import routers.flights as flights
import routers.booking as booking
import routers.ai_personalization as ai
import routers.tracking as tracking
import asyncio
from contextlib import asynccontextmanager
from database import db

# ADD THIS LIFESPAN MANAGER
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load existing data (already handled in Database.__init__)
    print("Application starting up...")
    
    # Background task for auto-saving
    async def auto_save_task():
        while True:
            await asyncio.sleep(300)  # Save every 5 minutes
            db.auto_save()
            print(f"Auto-saved tracking data at {datetime.utcnow()}")
    
    # Start the background task
    task = asyncio.create_task(auto_save_task())
    
    yield  # App runs here
    
    # Shutdown: Save data before shutdown
    print("Shutting down - saving tracking data...")
    db.save_tracking_data()
    task.cancel()

app = FastAPI(
    title="AI-Driven Flight Booking API",
    description="Dynamic personalized flight booking experience with AI",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(flights.router)
app.include_router(booking.router)
app.include_router(ai.router)
app.include_router(tracking.router)
#app.include_router(payment.router)


@app.get("/")
async def root():
    return {
        "message": "AI-Driven Flight Booking API", 
        "version": "1.0.0",
        "status": "Running with Enhanced Sample Data!",
        "new_tracking_endpoints": [
            "POST /tracking/save-data - Manually save tracking data",
            "POST /tracking/load-data - Manually load tracking data", 
            "GET /tracking/stats - Get tracking statistics",
            "GET /tracking/user-journey/{user_id} - Get user journey data",
            "GET /tracking/real-time-analytics - Live user activity",
            "DELETE /tracking/clear-data - Clear all tracking data"
        ],
        "test_users": [
            "john@example.com (password: password) - Existing Booking",
            "priya@example.com (password: password) - Price Sensitive", 
            "rahul@example.com (password: password) - Ancillary Lover",
            "meera@example.com (password: password) - Payment Drop-off",
            "anil@example.com (password: password) - New User",
            "sneha@example.com (password: password) - Ancillary Lover"
        ],
        "features": [
            "10+ sample flights across multiple routes",
            "16 different ancillary services",
            "6 payment offers from various banks",
            "Existing user bookings with history",
            "User behavior tracking for AI personalization"
        ],
        "endpoints": {
            "auth": ["POST /auth/login", "POST /auth/signup"],
            "flights": [
                "POST /flights/search", 
                "GET /flights/{flight_id}", 
                "GET /flights/ancillaries/all",
                "GET /flights/payment-offers/all"
            ],
            "bookings": ["POST /bookings/create", "GET /bookings/my-bookings"],
            "ai": ["POST /ai/widget/{page}"]
        },
        "note": "Include token in query parameter for authenticated endpoints"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)