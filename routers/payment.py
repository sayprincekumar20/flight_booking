from fastapi import APIRouter, HTTPException
from models import PaymentRequest, PaymentResponse
from database import db
from dependencies import get_current_user
from routers.tracking import track_page_visit

router = APIRouter(prefix="/payment", tags=["payment"])

@router.post("/process", response_model=PaymentResponse)
async def process_payment(payment_data: PaymentRequest, token: str):
    user = get_current_user(token)
    
    # NEW: Track payment page
    await track_page_visit("payment", token)
    
    # Update payment attempts in behavior data
    if user.id in db.user_behavior:
        db.user_behavior[user.id]["payment_attempts"] += 1
    
    # If payment successful, update success rate
    if user.id in db.user_behavior:
        behavior = db.user_behavior[user.id]
        success_count = behavior.get("successful_payments", 0)
        total_attempts = behavior["payment_attempts"]
        behavior["payment_success_rate"] = success_count / total_attempts if total_attempts > 0 else 0
    
    return PaymentResponse(
        success=True,
        message="Payment processed successfully",
        transaction_id="txn_12345"
    )