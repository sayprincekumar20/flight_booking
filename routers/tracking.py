from fastapi import APIRouter, HTTPException, BackgroundTasks
from datetime import datetime
from typing import Dict, Any
from models import PageType, TrackingData, UserSession
from database import db
from dependencies import get_current_user
import json
import os

router = APIRouter(prefix="/tracking", tags=["tracking"])

@router.post("/page-visit/{page}")
async def track_page_visit(page: PageType, token: str):
    """Track when user visits a page"""
    user = get_current_user(token)
    
    # Create session if doesn't exist
    if user.id not in db.active_sessions:
        session_id = db.create_user_session(user.id, page)
    else:
        # Update user's current page
        db.update_user_page(user.id, page)
        session_id = db.active_sessions[user.id]
    
    # Update user behavior data
    if user.id not in db.user_behavior:
        db.user_behavior[user.id] = {
            "pages_visited": [],
            "dwell_time": {},
            "dropoff_page": None,
            "ancillary_purchase_history": [],
            "payment_attempts": 0,
            "payment_success_rate": 0.0
        }
    
    behavior = db.user_behavior[user.id]
    if page not in behavior["pages_visited"]:
        behavior["pages_visited"].append(page)
    
    # AUTO-SAVE AFTER PAGE VISIT!
    db.auto_save()
    
    return {
        "message": f"Page visit tracked: {page}",
        "session_id": session_id,
        "user_id": user.id,
        "current_page": page
    }

@router.get("/current-page")
async def get_current_page(token: str):
    """Get user's current page"""
    user = get_current_user(token)
    current_page = db.get_current_page(user.id)
    
    return {
        "user_id": user.id,
        "current_page": current_page,
        "session_id": db.active_sessions.get(user.id)
    }

@router.get("/session-data")
async def get_session_data(token: str):
    """Get current session data for user"""
    user = get_current_user(token)
    session_id = db.active_sessions.get(user.id)
    
    if not session_id or session_id not in db.user_sessions:
        raise HTTPException(status_code=404, detail="No active session found")
    
    session = db.user_sessions[session_id]
    return session.dict()

@router.get("/export-tracking-data", response_model=TrackingData)
async def export_tracking_data(token: str):
    """Export all tracking data (Admin function)"""
    user = get_current_user(token)
    
    # In real app, add admin check here
    return db.get_tracking_data()

@router.get("/user-behavior/{user_id}")
async def get_user_behavior(user_id: int, token: str):
    """Get behavior data for specific user"""
    user = get_current_user(token)  # Auth check
    
    if user_id not in db.user_behavior:
        raise HTTPException(status_code=404, detail="User behavior data not found")
    
    return {
        "user_id": user_id,
        "behavior": db.user_behavior[user_id]
    }

@router.post("/track-dropoff")
async def track_dropoff(token: str):
    """Track when user drops off (closes browser/navigates away)"""
    user = get_current_user(token)
    
    if user.id in db.active_sessions:
        session_id = db.active_sessions[user.id]
        current_page = db.get_current_page(user.id)
        
        # Record dropoff page in behavior data
        if user.id in db.user_behavior:
            db.user_behavior[user.id]["dropoff_page"] = current_page
        
        # AUTO-SAVE ON DROPOFF - THIS WAS MISSING!
        db.auto_save()
        
        return {
            "message": f"Dropoff tracked at page: {current_page}",
            "user_id": user.id,
            "dropoff_page": current_page
        }
    
    return {"message": "No active session to track dropoff"}



@router.post("/save-data")
async def save_tracking_data(background_tasks: BackgroundTasks, token: str):
    """Manually save tracking data to JSON files"""
    user = get_current_user(token)
    
    # In real app, add admin check here
    background_tasks.add_task(db.save_tracking_data)
    
    return {
        "message": "Tracking data save initiated",
        "timestamp": datetime.utcnow().isoformat(),
        "user_id": user.id
    }

@router.post("/load-data")
async def load_tracking_data(token: str):
    """Manually load tracking data from JSON files"""
    user = get_current_user(token)
    
    # In real app, add admin check here
    db.load_tracking_data()
    
    return {
        "message": "Tracking data loaded successfully",
        "user_sessions_loaded": len(db.user_sessions),
        "page_visits_loaded": len(db.page_visits),
        "user_behavior_loaded": len(db.user_behavior),
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/stats")
async def get_tracking_stats(token: str):
    """Get tracking statistics"""
    user = get_current_user(token)
    
    total_sessions = len(db.user_sessions)
    total_page_visits = len(db.page_visits)
    active_sessions = len(db.active_sessions)
    tracked_users = len(db.user_behavior)
    
    # Calculate page popularity
    page_counts = {}
    for visit in db.page_visits:
        page_counts[visit.page] = page_counts.get(visit.page, 0) + 1
    
    # Check if JSON files exist and get their info
    json_files_info = {}
    for file_path in [db.tracking_data_file, db.user_behavior_file]:
        if os.path.exists(file_path):
            file_stats = os.stat(file_path)
            json_files_info[file_path] = {
                "exists": True,
                "size_bytes": file_stats.st_size,
                "last_modified": datetime.fromtimestamp(file_stats.st_mtime).isoformat()
            }
        else:
            json_files_info[file_path] = {"exists": False}
    
    return {
        "total_sessions": total_sessions,
        "total_page_visits": total_page_visits,
        "active_sessions": active_sessions,
        "tracked_users": tracked_users,
        "page_popularity": page_counts,
        "json_files": json_files_info,
       # "data_saved": any(info["exists"] for info in json_files_info.values())
    }

@router.get("/debug-save")
async def debug_save(token: str):
    """Debug endpoint to check why saving isn't working"""
    user = get_current_user(token)
    
    # Force save and return debug info
    db.save_tracking_data()
    
    debug_info = {
        "user_sessions_count": len(db.user_sessions),
        "page_visits_count": len(db.page_visits),
        "user_behavior_count": len(db.user_behavior),
        "active_sessions_count": len(db.active_sessions),
        "json_files": {},
        "data_directory": os.path.abspath("data"),
        "current_working_dir": os.getcwd()
    }
    
    # Check file status
    for file_path in [db.tracking_data_file, db.user_behavior_file]:
        full_path = os.path.abspath(file_path)
        debug_info["json_files"][file_path] = {
            "full_path": full_path,
            "exists": os.path.exists(full_path),
            "is_file": os.path.isfile(full_path) if os.path.exists(full_path) else False,
            "directory_exists": os.path.exists(os.path.dirname(full_path))
        }
        if os.path.exists(full_path):
            file_stats = os.stat(full_path)
            debug_info["json_files"][file_path].update({
                "size_bytes": file_stats.st_size,
                "last_modified": datetime.fromtimestamp(file_stats.st_mtime).isoformat()
            })
    
    return debug_info