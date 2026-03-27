"""
Commission Service - Komissiya hisoblash business logikasi

Bu service platform komissiyasini hisoblash uchun javobgar.
Kelajakda komissiya yoqilganda bu logika avtomatik ishga tushadi.
"""

from decimal import Decimal
from typing import Optional, Dict
from sqlalchemy.orm import Session
from app.database import PlatformEarning, Order
from app.config import settings


class CommissionService:
    """Platform komissiyasini hisoblash uchun service"""
    
    @staticmethod
    def calculate_commission(order_amount: float) -> Dict[str, float]:
        """
        Komissiya hisoblash
        
        Args:
            order_amount: Order summasi (total_price)
            
        Returns:
            Dict with:
                - commission_amount: Platform komissiyasi
                - master_amount: Ustaga to'lanadigan summa
                - commission_percent: Foiz
        """
        if not settings.PLATFORM_COMMISSION_ENABLED:
            # Komissiya yoqilmagan bo'lsa, hamma pul ustaga ketadi
            return {
                'commission_amount': 0.0,
                'master_amount': order_amount,
                'commission_percent': 0.0
            }
        
        # Komissiya hisoblash
        commission_percent = settings.PLATFORM_COMMISSION_PERCENT
        commission_amount = (order_amount * commission_percent) / 100.0
        
        # Minimal komissiya tekshirish
        if commission_amount < settings.MIN_COMMISSION_AMOUNT:
            commission_amount = settings.MIN_COMMISSION_AMOUNT
        
        # Ustaga qolgan summa
        master_amount = order_amount - commission_amount
        
        return {
            'commission_amount': round(commission_amount, 2),
            'master_amount': round(master_amount, 2),
            'commission_percent': commission_percent
        }
    
    @staticmethod
    def create_platform_earning(
        db: Session,
        order: Order,
        commission_data: Dict[str, float]
    ) -> Optional[PlatformEarning]:
        """
        Platform daromadini database'ga yozish
        
        Args:
            db: Database session
            order: Order object
            commission_data: calculate_commission() dan qaytgan data
            
        Returns:
            PlatformEarning object yoki None (agar komissiya yoqilmagan bo'lsa)
        """
        if not settings.PLATFORM_COMMISSION_ENABLED:
            return None
        
        # PlatformEarning yaratish
        platform_earning = PlatformEarning(
            order_id=order.id,
            amount=Decimal(str(commission_data['commission_amount'])),
            commission_percent=commission_data['commission_percent'],
            total_order_amount=order.total_price
        )
        
        db.add(platform_earning)
        db.commit()
        db.refresh(platform_earning)
        
        return platform_earning
    
    @staticmethod
    def get_total_platform_earnings(
        db: Session,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Platform umumiy daromadini olish
        
        Kelajakda admin panel uchun kerak bo'ladi.
        
        Args:
            db: Database session
            start_date: Boshlanish sanasi (optional)
            end_date: Tugash sanasi (optional)
            
        Returns:
            Dict with total earnings, count, average
        """
        query = db.query(PlatformEarning)
        
        # Sana filtri (agar berilgan bo'lsa)
        if start_date:
            query = query.filter(PlatformEarning.created_at >= start_date)
        if end_date:
            query = query.filter(PlatformEarning.created_at <= end_date)
        
        earnings = query.all()
        
        total = sum(float(e.amount) for e in earnings)
        count = len(earnings)
        average = total / count if count > 0 else 0
        
        return {
            'total_earnings': round(total, 2),
            'count': count,
            'average_per_order': round(average, 2),
            'currency': 'UZS'
        }
