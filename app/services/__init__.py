"""
Services Layer - Business Logic

Bu paket barcha business logikani o'z ichiga oladi.
Router'lar faqat HTTP request/response bilan ishlaydi,
barcha murakkab logika services'da joylashgan.

Arxitektura:
- Routers: HTTP layer (request/response, validation)
- Services: Business logic layer (calculations, rules)
- Models: Database layer (ORM models)

Foydasi:
- Kod takrorlanmaydi
- Test yozish oson
- Business logikani o'zgartirish oson
- Boshqa dasturchilar tushunishi oson
"""

from .order_service import OrderService
from .commission_service import CommissionService

__all__ = [
    'OrderService',
    'CommissionService',
]
