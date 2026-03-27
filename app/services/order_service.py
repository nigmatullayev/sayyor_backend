"""
Order Service - Order bilan bog'liq barcha business logika

Bu service order yaratish, yangilash, va komissiya hisoblash uchun javobgar.
Router'dan kelgan request'larni qabul qilib, database bilan ishlaydi.
"""

from decimal import Decimal
from typing import Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import Order, Service, User, Earning, PlatformEarning
from app.services.commission_service import CommissionService
from app.services.notification_service import NotificationService


class OrderService:
    """Order business logikasi"""
    
    @staticmethod
    def create_order(
        db: Session,
        client_id: int,
        service_id: int,
        scheduled_date: datetime,
        address: str,
        notes: Optional[str] = None
    ) -> Dict:
        """
        Buyurtma yaratish
        
        Args:
            db: Database session
            client_id: Client user ID
            service_id: Service ID
            scheduled_date: Buyurtma sanasi
            address: Manzil
            notes: Qo'shimcha izohlar
            
        Returns:
            Dict with order data
            
        Raises:
            ValueError: Agar service topilmasa
        """
        # Xizmatni olish
        service = db.query(Service).filter(Service.id == service_id).first()
        if not service:
            raise ValueError("Xizmat topilmadi!")
        
        # Buyurtma yaratish
        new_order = Order(
            client_id=client_id,
            master_id=service.master_id,
            service_id=service_id,
            scheduled_date=scheduled_date,
            address=address,
            total_price=service.price,
            notes=notes,
            status="pending"
        )
        
        db.add(new_order)
        db.commit()
        db.refresh(new_order)
        
        # Notification yuborish
        try:
            NotificationService.notify_new_order(db, new_order)
        except Exception as e:
            print(f"⚠️ Notification xato: {e}")
        
        return {
            "id": new_order.id,
            "status": new_order.status,
            "total_price": float(new_order.total_price),
            "scheduled_date": new_order.scheduled_date,
            "created_at": new_order.created_at,
            "service_id": new_order.service_id,
            "service_title": service.title,
            "service_category": service.category,
            "service_category_id": service.category_id,
            "service_type_id": service.service_type_id,
            "master_id": new_order.master_id
        }
    
    @staticmethod
    def complete_order(
        db: Session,
        order_id: int,
        master_id: int
    ) -> Dict:
        """
        Buyurtmani tugatish va komissiya hisoblash
        
        Bu funksiya order'ni 'completed' holatiga o'tkazadi va:
        1. Usta uchun Earning yaratadi (komissiya ayirilgandan keyin)
        2. Platform uchun komissiya yozadi (agar yoqilgan bo'lsa)
        
        Args:
            db: Database session
            order_id: Order ID
            master_id: Master user ID
            
        Returns:
            Dict with order data and earnings breakdown
            
        Raises:
            ValueError: Agar order topilmasa yoki noto'g'ri status bo'lsa
        """
        # Order'ni olish
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.master_id == master_id
        ).first()
        
        if not order:
            raise ValueError("Buyurtma topilmadi yoki sizga tegishli emas!")
        
        if order.status == "completed":
            raise ValueError("Buyurtma allaqachon tugallangan!")
        
        # Komissiya hisoblash
        commission_data = CommissionService.calculate_commission(
            float(order.total_price)
        )
        
        # Order statusini yangilash
        order.status = "completed"
        
        # Ustaning daromadini yozish (komissiya ayirilgandan keyin)
        existing_earning = db.query(Earning).filter(Earning.order_id == order_id).first()
        if not existing_earning:
            earning = Earning(
                master_id=master_id,
                order_id=order_id,
                amount=Decimal(str(commission_data['master_amount']))
            )
            db.add(earning)
        
        # Platform komissiyasini yozish (agar yoqilgan bo'lsa)
        platform_earning = CommissionService.create_platform_earning(
            db=db,
            order=order,
            commission_data=commission_data
        )
        
        db.commit()
        db.refresh(order)
        
        # Notification yuborish
        try:
            NotificationService.notify_order_status_change(db, order, "completed")
        except Exception as e:
            print(f"⚠️ Notification xato: {e}")
        
        return {
            "order_id": order.id,
            "status": order.status,
            "total_amount": float(order.total_price),
            "master_earning": commission_data['master_amount'],
            "platform_commission": commission_data['commission_amount'],
            "commission_percent": commission_data['commission_percent'],
            "platform_commission_enabled": platform_earning is not None,
            "updated_at": order.updated_at
        }
    
    @staticmethod
    def update_order_status(
        db: Session,
        order_id: int,
        master_id: int,
        new_status: str,
        price: Optional[float] = None
    ) -> Dict:
        """
        Buyurtma statusini yangilash
        
        'completed' status uchun complete_order() funksiyasini ishlatish kerak,
        chunki u komissiya hisoblaydi.
        
        Args:
            db: Database session
            order_id: Order ID
            master_id: Master user ID
            new_status: Yangi status (accepted, in_progress, cancelled)
            
        Returns:
            Dict with updated order data
            
        Raises:
            ValueError: Agar status noto'g'ri bo'lsa
        """
        if new_status == "completed":
            raise ValueError(
                "Buyurtmani tugatish uchun complete_order() funksiyasini ishlating!"
            )
        
        valid_statuses = ["accepted", "in_progress", "cancelled"]
        if new_status not in valid_statuses:
            raise ValueError(f"Noto'g'ri status! Faqat: {', '.join(valid_statuses)}")
        
        # Order'ni olish
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.master_id == master_id
        ).first()
        
        if not order:
            raise ValueError("Buyurtma topilmadi yoki sizga tegishli emas!")
        
        # Status yangilash
        order.status = new_status
        if price is not None:
            order.total_price = Decimal(str(price))
            
        db.commit()
        db.refresh(order)
        
        # Notification yuborish
        try:
            NotificationService.notify_order_status_change(db, order, new_status)
        except Exception as e:
            print(f"⚠️ Notification xato: {e}")
        
        return {
            "id": order.id,
            "status": order.status,
            "updated_at": order.updated_at
        }
