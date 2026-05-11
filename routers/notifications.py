from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from database import Notification, SessionLocal, User, SurahInfoExtended
from models.schemas import NotificationRead
from datetime import datetime, date
import random

router = APIRouter(tags=["Notifications"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Helper to get current user ID
def get_current_user_id(request: Request):
    from jose import jwt
    import os
    SECRET_KEY = os.getenv("SECRET_KEY", "qiraat_ai_super_secret_key_123")
    ALGORITHM = "HS256"
    
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required.")
    token = auth_header.split(" ")[1]
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return int(user_id)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@router.get("/", response_model=List[NotificationRead])
def get_notifications(db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    today = date.today()
    now = datetime.now()

    # If the user cleared notifications today, we skip re-generating them for the rest of today
    # unless it's a critical one. For now, let's just skip Shane Nuzool and Reminders if cleared today.
    recently_cleared = False
    if user.notifications_cleared_at:
        if user.notifications_cleared_at.date() == today:
            recently_cleared = True

    # 1. Welcome Notification (One-time)
    if not user.received_welcome:
        welcome_n = Notification(
            user_id=user_id,
            title="Welcome to QiraatAI!",
            subtitle="MashaAllah! Start your recitation journey today and improve your Tajweed.",
            type="info"
        )
        db.add(welcome_n)
        user.received_welcome = True
        db.commit()

    if not recently_cleared:
        # 2. Daily Shane Nuzool Fact
        shane_nuzool_sent = db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.type == "shane_nuzool",
            Notification.created_at >= datetime.combine(today, datetime.min.time())
        ).first()

        if not shane_nuzool_sent:
            surah_fact = db.query(SurahInfoExtended).filter(
                SurahInfoExtended.shaane_nuzool_short != None
            ).all()
            if surah_fact:
                picked = random.choice(surah_fact)
                new_fact = Notification(
                    user_id=user_id,
                    title=f"Shane Nuzool: Surah {picked.surah_name_arabic}",
                    subtitle=picked.shaane_nuzool_short[:150] + "...", 
                    type="shane_nuzool"
                )
                db.add(new_fact)
                db.commit()

        # 3. Prayer / Surah Reminders
        now_hour = now.hour
        reminder_type = None
        reminder_title = ""
        reminder_subtitle = ""

        if 4 <= now_hour < 8: # Fajr
            reminder_type = "prayer_fajr"
            reminder_title = "Fajr Reminder"
            reminder_subtitle = "Recite Surah Yaseen for a blessed start to your day."
        elif 18 <= now_hour < 20: # Maghrib
            reminder_type = "prayer_maghrib"
            reminder_title = "Maghrib Reminder"
            reminder_subtitle = "Recite Surah Waqiah for barakah in sustenance."
        elif 20 <= now_hour < 24: # Isha
            reminder_type = "prayer_isha"
            reminder_title = "Isha Reminder"
            reminder_subtitle = "Recite Surah Mulk before sleeping for protection."

        if reminder_type:
            reminder_sent = db.query(Notification).filter(
                Notification.user_id == user_id,
                Notification.type == reminder_type,
                Notification.created_at >= datetime.combine(today, datetime.min.time())
            ).first()

            if not reminder_sent:
                new_reminder = Notification(
                    user_id=user_id,
                    title=reminder_title,
                    subtitle=reminder_subtitle,
                    type=reminder_type
                )
                db.add(new_reminder)
                db.commit()

    return db.query(Notification).filter(Notification.user_id == user_id).order_by(Notification.created_at.desc()).all()

@router.post("/{notification_id}/read")
def mark_as_read(notification_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    notification = db.query(Notification).filter(Notification.id == notification_id, Notification.user_id == user_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    db.commit()
    return {"message": "Notification marked as read"}

@router.delete("/")
def clear_all_notifications(db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.notifications_cleared_at = datetime.now()
    
    db.query(Notification).filter(Notification.user_id == user_id).delete()
    db.commit()
    return {"message": "All notifications cleared"}
