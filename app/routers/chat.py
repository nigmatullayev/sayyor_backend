from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect, Query, WebSocketException
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from app.database import get_db, Message, Order, User
from app.schemas import MessageCreate, MessageSendResponse, MessageListResponse, UnreadCountResponse
from app.auth import get_current_user, verify_token
import re
import json
from datetime import datetime

router = APIRouter(prefix="/chat", tags=["Chat"])

def _contains_contact_info(text: str) -> bool:
    if not text:
        return False

    patterns = [
        r"\+?\d[\d\s\-()]{8,}",  # phone numbers
        r"@\w+",  # usernames
        r"t\.me\/\S+",
        r"telegram\.me\/\S+",
        r"telegram",
        r"whatsapp",
        r"wa\.me\/\S+",
        r"instagram\.com\/\S+",
    ]

    for pattern in patterns:
        if re.search(pattern, text.lower()):
            return True
    return False

# WebSocket Connection Manager
class ConnectionManager:
    def __init__(self):
        # order_id -> list of websockets
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, order_id: int):
        await websocket.accept()
        if order_id not in self.active_connections:
            self.active_connections[order_id] = []
        self.active_connections[order_id].append(websocket)

    def disconnect(self, websocket: WebSocket, order_id: int):
        if order_id in self.active_connections:
            if websocket in self.active_connections[order_id]:
                self.active_connections[order_id].remove(websocket)
            if not self.active_connections[order_id]:
                del self.active_connections[order_id]

    async def broadcast(self, order_id: int, message: dict):
        if order_id in self.active_connections:
            to_remove = []
            for connection in self.active_connections[order_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    to_remove.append(connection)
            
            for conn in to_remove:
                self.disconnect(conn, order_id)

manager = ConnectionManager()


@router.websocket("/ws/{order_id}")
async def websocket_endpoint(
    websocket: WebSocket, 
    order_id: int, 
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    # Authenticate via Token (Query param)
    try:
        token_data = verify_token(token)
        user = db.query(User).filter(User.id == token_data.id).first()
        if not user:
            raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
    except Exception:
        # If token invalid
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # Check if user belongs to this order
    order = db.query(Order).filter(
        Order.id == order_id,
        or_(Order.client_id == user.id, Order.master_id == user.id)
    ).first()

    if not order:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(websocket, order_id)

    try:
        while True:
            data = await websocket.receive_json()
            # data format: {"message": "text", "type": "text", "data": {}}
            message_text = data.get("message")
            message_type = data.get("type", "text")
            message_data = data.get("data")

            # Validation logic
            # Order qabul qilinmaguncha kontakt ma'lumotlarni bloklash
            if order.status not in ["accepted", "in_progress", "completed"]:
                if _contains_contact_info(message_text):
                    await websocket.send_json({
                        "error": "Kontakt ma'lumotlarni faqat buyurtma qabul qilingandan keyin yuborish mumkin",
                        "code": "CONTACT_INFO_FORBIDDEN"
                    })
                    continue

            # Save to DB
            new_message = Message(
                order_id=order_id,
                sender_id=user.id,
                message=message_text,
                type=message_type,
                data=message_data
            )
            db.add(new_message)
            db.commit()
            db.refresh(new_message)

            # Response object
            response_msg = {
                "id": new_message.id,
                "order_id": new_message.order_id,
                "sender_id": new_message.sender_id,
                "sender_name": user.name,
                "sender_photo": user.profile_photo,
                "message": new_message.message,
                "type": new_message.type,
                "data": new_message.data,
                "read": new_message.read,
                "created_at": new_message.created_at.isoformat()
            }

            # Broadcast to all connected clients in this order room
            await manager.broadcast(order_id, response_msg)

            # Determine receiver for notification logic (if not connected)
            receiver_id = order.master_id if user.id == order.client_id else order.client_id
            
            # Send Push Notification (async fire & forget)
            try:
                from app.services.notification_service import NotificationService
                NotificationService.notify_new_message(
                    db=db,
                    order_id=order.id,
                    sender_id=user.id,
                    receiver_id=receiver_id,
                    message_text=new_message.message
                )
            except Exception as e:
                print(f"⚠️ Chat notification xato: {e}")

    except WebSocketDisconnect:
        manager.disconnect(websocket, order_id)
    except Exception as e:
        print(f"WebSocket Error: {e}")
        manager.disconnect(websocket, order_id)


@router.post("/send", status_code=status.HTTP_201_CREATED, response_model=MessageSendResponse)
async def send_message(
    message: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Xabar yuborish (REST Fallback)"""
    
    # Buyurtma mavjudligini va foydalanuvchi qatnashayotganligini tekshirish
    order = db.query(Order).filter(
        Order.id == message.order_id,
        or_(Order.client_id == current_user.id, Order.master_id == current_user.id)
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu buyurtmaga xabar yozish huquqingiz yo'q!"
        )

    # Order qabul qilinmaguncha kontakt ma'lumotlarni bloklash
    if order.status not in ["accepted", "in_progress", "completed"]:
        if _contains_contact_info(message.message):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Kontakt ma'lumotlarni faqat buyurtma qabul qilingandan keyin yuborish mumkin"
            )
    
    # Xabar saqlash
    new_message = Message(
        order_id=message.order_id,
        sender_id=current_user.id,
        message=message.message,
        type=message.type or "text",
        data=message.data
    )
    
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    
    # Response prep
    response_data = {
        "id": new_message.id,
        "order_id": new_message.order_id,
        "sender_id": new_message.sender_id,
        "sender_name": current_user.name,
        "sender_photo": current_user.profile_photo,
        "message": new_message.message,
        "type": new_message.type,
        "data": new_message.data,
        "read": new_message.read,
        "created_at": new_message.created_at.isoformat() if hasattr(new_message.created_at, 'isoformat') else new_message.created_at
    }

    # Broadcast via WebSocket if any listeners
    await manager.broadcast(message.order_id, response_data)

    # Kimga yuborilayotganini aniqlash
    receiver_id = order.master_id if current_user.id == order.client_id else order.client_id
    
    # Notification yuborish
    try:
        from app.services.notification_service import NotificationService
        NotificationService.notify_new_message(
            db=db,
            order_id=order.id,
            sender_id=current_user.id,
            receiver_id=receiver_id,
            message_text=new_message.message
        )
    except Exception as e:
        print(f"⚠️ Chat notification xato: {e}")
    
    return {
        "success": True,
        "message": "Xabar yuborildi!",
        "data": response_data
    }

@router.get("/{order_id}", response_model=MessageListResponse)
async def get_messages(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Buyurtma bo'yicha xabarlarni olish"""
    
    # Foydalanuvchi bu buyurtmada qatnashayotganligini tekshirish
    order = db.query(Order).filter(
        Order.id == order_id,
        or_(Order.client_id == current_user.id, Order.master_id == current_user.id)
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu buyurtma xabarlariga kirish huquqingiz yo'q!"
        )
    
    # Xabarlarni olish
    messages_query = db.query(
        Message,
        User.name.label("sender_name"),
        User.profile_photo.label("sender_photo")
    ).join(User, Message.sender_id == User.id
    ).filter(Message.order_id == order_id
    ).order_by(Message.created_at.asc())
    
    results = messages_query.all()
    
    messages = []
    for msg, sender_name, sender_photo in results:
        messages.append({
            "id": msg.id,
            "order_id": msg.order_id,
            "sender_id": msg.sender_id,
            "sender_name": sender_name,
            "sender_photo": sender_photo,
            "message": msg.message,
            "type": msg.type,
            "data": msg.data,
            "read": msg.read,
            "created_at": msg.created_at
        })
    
    # O'qilmagan xabarlarni "o'qilgan" deb belgilash
    db.query(Message).filter(
        Message.order_id == order_id,
        Message.sender_id != current_user.id,
        Message.read == False
    ).update({"read": True})
    db.commit()
    
    return {
        "success": True,
        "count": len(messages),
        "messages": messages
    }

@router.get("/unread/count", response_model=UnreadCountResponse)
async def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """O'qilmagan xabarlar soni"""
    
    # User qatnashgan buyurtmalardagi o'qilmagan xabarlar
    unread_count = db.query(func.count(Message.id)).join(
        Order, Message.order_id == Order.id
    ).filter(
        Message.sender_id != current_user.id,
        or_(Order.client_id == current_user.id, Order.master_id == current_user.id),
        Message.read == False
    ).scalar()
    
    return {
        "success": True,
        "unread_count": unread_count or 0
    }
