from sqlalchemy.orm import Session
from app.database import Notification, User
from typing import Optional, Dict

class NotificationService:
    @staticmethod
    def _send_push_notification(token: str, title: str, body: str, data: Optional[Dict] = None):
        """
        Push notification yuborish (Mock implementation).
        Kelajakda Firebase Admin SDK yoki boshqa xizmat ulanadi.
        """
        # TODO: Firebase Admin SDK integration
        # messaging.send(Message(notification=Notification(title=title, body=body), token=token, data=data))
        print(f"🚀 PUSH NOTIFICATION SENT to {token[:10]}... | Title: {title} | Body: {body}")

    @staticmethod
    def create_notification(
        db: Session,
        user_id: int,
        title: str,
        body: str,
        notification_type: str = "general",
        data: Optional[Dict] = None
    ):
        """Xabarnoma yaratish va Push yuborish"""
        # Save to DB
        notification = Notification(
            user_id=user_id,
            title=title,
            body=body,
            type=notification_type,
            data=data
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)

        # Send Push if user has device_token
        user = db.query(User).filter(User.id == user_id).first()
        if user and user.device_token:
            try:
                NotificationService._send_push_notification(
                    token=user.device_token,
                    title=title,
                    body=body,
                    data=data
                )
            except Exception as e:
                print(f"⚠️ Push notification error: {e}")

        return notification

    @staticmethod
    def notify_new_order(db: Session, order):
        """Yangi buyurtma haqida masterga xabar berish"""
        return NotificationService.create_notification(
            db=db,
            user_id=order.master_id,
            title="Yangi buyurtma! 🆕",
            body=f"Sizda yangi xizmat so'rovi bor. Manzil: {order.address[:30]}...",
            notification_type="order",
            data={"order_id": order.id}
        )

    @staticmethod
    def notify_order_status_change(db: Session, order, new_status: str):
        """Buyurtma holati o'zgarganda clientga xabar berish"""
        status_map = {
            "accepted": "qabul qilindi ✅",
            "in_progress": "boshlandi 🛠️",
            "completed": "yakunlandi 🎉",
            "cancelled": "bekor qilindi ❌"
        }
        status_text = status_map.get(new_status, new_status)
        
        return NotificationService.create_notification(
            db=db,
            user_id=order.client_id,
            title="Buyurtma holati o'zgardi",
            body=f"Sizning buyurtmangiz {status_text}.",
            notification_type="order_status",
            data={"order_id": order.id, "status": new_status}
        )

    @staticmethod
    def notify_new_message(db: Session, order_id: int, sender_id: int, receiver_id: int, message_text: str):
        """Yangi xabar haqida xabar berish"""
        return NotificationService.create_notification(
            db=db,
            user_id=receiver_id,
            title="Yangi xabar 💬",
            body=f"{message_text[:50]}{'...' if len(message_text) > 50 else ''}",
            notification_type="message",
            data={"order_id": order_id, "sender_id": sender_id}
        )
