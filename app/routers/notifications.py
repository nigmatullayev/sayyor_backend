from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db, Notification, User
from app.auth import get_current_user
from app.schemas import NotificationListResponse, NotificationReadResponse, DeviceTokenUpdate, MessageResponseOnly


router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=NotificationListResponse)
async def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id
    ).order_by(Notification.created_at.desc()).all()

    return {"success": True, "notifications": notifications}


@router.post("/device-token", response_model=MessageResponseOnly)
async def update_device_token(
    payload: DeviceTokenUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mobil qurilma tokenini yangilash (Push notification)"""
    current_user.device_token = payload.token
    db.commit()
    return {"success": True, "message": "Token yangilandi"}


@router.delete("/device-token", response_model=MessageResponseOnly)
async def remove_device_token(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mobil qurilma tokenini o'chirish (Logout)"""
    current_user.device_token = None
    db.commit()
    return {"success": True, "message": "Token o'chirildi"}


@router.post("/{notification_id}/read", response_model=NotificationReadResponse)
async def mark_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification topilmadi"
        )

    notification.is_read = True
    db.commit()

    return {"success": True, "message": "Notification o'qildi"}
