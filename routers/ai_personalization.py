# from fastapi import APIRouter
# from typing import Optional
# from models import AIWidgetConfig, UserType
# from dependencies import get_current_user

# router = APIRouter(prefix="/ai", tags=["ai_personalization"])

# @router.post("/widget/{page}")
# async def get_ai_widget(page: str, token: str):
#     user = get_current_user(token)
    
#     user_type = user.user_type
    
#     # Persona 1: Existing Booking - Show on Page 1
#     if user_type == UserType.EXISTING_BOOKING and page == "search":
#         return AIWidgetConfig(
#             component_type="popup",
#             title="You already have a trip coming up!",
#             body="IndiGo Flight on 2024-02-20 DEL to BOM. Would you like to:",
#             cta_list=[
#                 {"label": "Manage existing trip", "action": "manage_booking"},
#                 {"label": "Add seats/meals", "action": "add_ancillaries"},
#                 {"label": "Continue new booking", "action": "continue_search"}
#             ],
#             priority="high"
#         )
    
#     # Persona 2: Price Sensitive - Show on Page 2
#     elif user_type == UserType.PRICE_SENSITIVE and page == "flight_selection":
#         return AIWidgetConfig(
#             component_type="sidepanel",
#             title="Good Price Alert!",
#             body="Fares for these dates typically go up 15-20% closer to the travel date. Booking now may help you save.",
#             cta_list=[
#                 {"label": "Book Now", "action": "book_now"},
#                 {"label": "View Price Trend", "action": "view_trend"}
#             ],
#             priority="medium"
#         )
    
#     # Persona 3: Ancillary Lover - Show on Page 3
#     elif user_type == UserType.ANCILLARY_LOVER and page == "addons":
#         return AIWidgetConfig(
#             component_type="banner",
#             title="Your usual preferences",
#             body="Based on your past trips:\n✔ Window seat\n✔ Veg meal\n✔ 20kg extra baggage\nGet all three for ₹1200.",
#             cta_list=[
#                 {"label": "Apply Bundle", "action": "apply_bundle"},
#                 {"label": "Customize", "action": "customize"}
#             ],
#             priority="medium"
#         )
    
#     # Persona 4: Payment Drop-off - Show on Page 4
#     elif user_type == UserType.PAYMENT_DROPOFF and page == "payment":
#         return AIWidgetConfig(
#             component_type="sidepanel",
#             title="Best offers for you!",
#             body="Save up to ₹500 with these payment options:",
#             cta_list=[
#                 {"label": "Apply HDFC 10% Off", "action": "apply_offer_1"},
#                 {"label": "Use UPI - ₹200 Cashback", "action": "apply_offer_2"}
#             ],
#             priority="high"
#         )
    
#     return {"message": "No AI widget for this page/persona"}


# routers/ai_personalization.py
import datetime
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from models import AIWidgetConfig, UserType
from dependencies import get_current_user
from database import db
from .ai_engine import ai_engine
import logging

router = APIRouter(prefix="/ai", tags=["ai_personalization"])
logger = logging.getLogger(__name__)

@router.post("/widget/{page}")
async def get_ai_widget(page: str, token: str) -> AIWidgetConfig:
    """Enhanced AI widget endpoint with LangGraph + Groq"""
    try:
        user = get_current_user(token)
        
        # Get user behavior data
        user_behavior = db.user_behavior.get(user.id, {})
        
        # Get current session data
        current_session = None
        if user.id in db.active_sessions:
            session_id = db.active_sessions[user.id]
            current_session = db.user_sessions.get(session_id)
        
        # Prepare data for AI engine
        ai_request_data = {
            "user_id": user.id,
            "user_type": user.user_type,
            "current_page": page,
            "user_behavior": user_behavior,
            "tracking_data": {
                "current_session": current_session.dict() if current_session else None,
                "total_sessions": len([s for s in db.user_sessions.values() if s.user_id == user.id]),
                "total_page_visits": len([v for v in db.page_visits if v.user_id == user.id])
            },
            "available_offers": db.payment_offers
        }
        
        # Generate AI-powered widget using LangGraph
        widget_data = ai_engine.generate_widget(ai_request_data)
        
        # Convert to AIWidgetConfig
        widget_config = AIWidgetConfig(
            component_type=widget_data["component_type"],
            title=widget_data["title"],
            body=widget_data["body"],
            cta_list=widget_data["cta_list"],
            priority=widget_data["priority"],
            icon=widget_data.get("icon", "🌟"),
            metadata=widget_data.get("metadata", {})
        )
        
        logger.info(f"Generated AI widget for user {user.id} on page {page}")
        return widget_config
        
    except Exception as e:
        logger.error(f"Error in AI widget endpoint: {e}")
        # Fallback to basic widget
        return await get_fallback_widget(page, user.user_type)

async def get_fallback_widget(page: str, user_type: UserType) -> AIWidgetConfig:
    """Fallback implementation"""
    # Your existing rule-based implementation here
    # ... (keep your existing fallback code)
    
    return AIWidgetConfig(
        component_type="banner",
        title="Welcome!",
        body="We're here to help with your booking.",
        cta_list=[{"label": "Continue", "action": "continue"}],
        priority="medium"
    )

@router.get("/debug/engine-status")
async def debug_engine_status(token: str):
    """Debug endpoint to check AI engine status"""
    user = get_current_user(token)
    
    return {
        "engine_status": "active",
        "groq_available": not ai_engine.mock_mode,
        "graph_nodes": len(ai_engine.graph.nodes),
        "mock_mode": ai_engine.mock_mode,
        "timestamp": datetime.utcnow().isoformat()
    }