from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from decimal import Decimal
from app.database import get_db, Order, Service, User, Earning, Rating
from app.schemas import (
    OrderCreate,
    OrderStatusUpdate,
    OrderCreateResponse,
    OrderListResponse,
    OrderDetailResponse,
    OrderStatusResponse,
    MessageResponseOnly,
    RatingCreate,
)
from app.auth import get_current_user
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=OrderCreateResponse)
async def create_order(
    order: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Buyurtma yaratish (client)
    
    Business logika OrderService'da joylashgan.
    Bu endpoint faqat HTTP request/response bilan ishlaydi.
    """
    try:
        # Service'dan buyurtma yaratish
        order_data = OrderService.create_order(
            db=db,
            client_id=current_user.id,
            service_id=order.service_id,
            scheduled_date=order.scheduled_date,
            address=order.address,
            notes=order.notes
        )
        
        return {
            "success": True,
            "message": "Buyurtma muvaffaqiyatli yaratildi!",
            "order": order_data
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

@router.get("/my-orders", response_model=OrderListResponse)
async def get_my_orders(
    status_filter: Optional[str] = Query(None, alias="status"),
    page: int = Query(1, ge=1, description="Sahifa raqami"),
    limit: int = Query(20, ge=1, le=100, description="Sahifadagi elementlar soni"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mening buyurtmalarim (pagination bilan)"""
    
    # User role'ga qarab filter qilish
    if current_user.is_client and not current_user.is_master:
        query = db.query(
            Order,
            Service.title.label("service_title"),
            Service.category.label("service_category"),
            Service.category_id.label("service_category_id"),
            Service.service_type_id.label("service_type_id"),
            User.name.label("master_name"),
            User.phone.label("master_phone"),
            User.master_rating.label("master_rating")
        ).join(Service, Order.service_id == Service.id
        ).join(User, Order.master_id == User.id
        ).filter(Order.client_id == current_user.id)
    else:  # master
        client_user = db.query(User).filter(User.id == Order.client_id).subquery()
        query = db.query(
            Order,
            Service.title.label("service_title"),
            Service.category.label("service_category"),
            Service.category_id.label("service_category_id"),
            Service.service_type_id.label("service_type_id"),
            client_user.c.name.label("client_name"),
            client_user.c.phone.label("client_phone")
        ).join(Service, Order.service_id == Service.id
        ).join(client_user, Order.client_id == client_user.c.id
        ).filter(Order.master_id == current_user.id)
    
    # Status filter
    if status_filter:
        query = query.filter(Order.status == status_filter)
    
    # Umumiy sonini olish
    total = query.count()
    
    # Tartiblash va pagination
    query = query.order_by(Order.created_at.desc())
    offset = (page - 1) * limit
    results = query.offset(offset).limit(limit).all()
    
    orders = []
    for result in results:
        if current_user.is_client and not current_user.is_master:
            order, service_title, service_category, service_category_id, service_type_id, master_name, master_phone, master_rating = result
            order_dict = {
                "id": order.id,
                "service_id": order.service_id,
                "service_title": service_title,
                "service_category": service_category,
                "service_category_id": service_category_id,
                "service_type_id": service_type_id,
                "master_name": master_name,
                "master_phone": master_phone,
                "master_rating": float(master_rating) if master_rating else 0,
                "scheduled_date": order.scheduled_date,
                "address": order.address,
                "status": order.status,
                "total_price": order.total_price,
                "notes": order.notes,
                "created_at": order.created_at
            }
        else:
            order, service_title, service_category, service_category_id, service_type_id, client_name, client_phone = result
            order_dict = {
                "id": order.id,
                "service_id": order.service_id,
                "service_title": service_title,
                "service_category": service_category,
                "service_category_id": service_category_id,
                "service_type_id": service_type_id,
                "client_name": client_name,
                "client_phone": client_phone,
                "scheduled_date": order.scheduled_date,
                "address": order.address,
                "status": order.status,
                "total_price": order.total_price,
                "notes": order.notes,
                "created_at": order.created_at
            }
        orders.append(order_dict)
    
    return {
        "success": True,
        "count": len(orders),
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit,
        "orders": orders
    }

@router.get("/{order_id}", response_model=OrderDetailResponse)
async def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Bitta buyurtmani ko'rish"""
    
    # Buyurtmani olish
    order = db.query(Order).filter(
        Order.id == order_id,
        or_(Order.client_id == current_user.id, Order.master_id == current_user.id)
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Buyurtma topilmadi yoki sizga tegishli emas!"
        )
    
    # Qo'shimcha ma'lumotlar
    service = db.query(Service).filter(Service.id == order.service_id).first()
    client = db.query(User).filter(User.id == order.client_id).first()
    master = db.query(User).filter(User.id == order.master_id).first()
    
    return {
        "success": True,
        "order": {
            "id": order.id,
            "service_title": service.title,
            "service_description": service.description,
            "service_category": service.category,
            "service_category_id": service.category_id,
            "service_type_id": service.service_type_id,
            "client_name": client.name,
            "client_phone": client.phone,
            "client_photo": client.profile_photo,
            "master_name": master.name if master else None,
            "master_phone": master.phone if master else None,
            "master_rating": float(master.master_rating) if master else None,
            "master_photo": master.profile_photo if master else None,
            "scheduled_date": order.scheduled_date,
            "address": order.address,
            "status": order.status,
            "total_price": order.total_price,
            "notes": order.notes,
            "created_at": order.created_at
        }
    }

@router.post("/{order_id}/accept", response_model=OrderStatusResponse)
async def accept_order(
    order_id: int,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """
    Buyurtmani qabul qilish (Master)
    Status: pending -> accepted
    """
    try:
        result = OrderService.update_order_status(
            db=db,
            order_id=order_id,
            master_id=current_user.id,
            new_status="accepted"
        )
        return {
            "success": True,
            "message": "Buyurtma qabul qilindi!",
            "order": result
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{order_id}/start", response_model=OrderStatusResponse)
async def start_order(
    order_id: int,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """
    Ishni boshlash (Master)
    Status: accepted -> in_progress
    """
    try:
        result = OrderService.update_order_status(
            db=db,
            order_id=order_id,
            master_id=current_user.id,
            new_status="in_progress"
        )
        return {
            "success": True,
            "message": "Ish boshlandi!",
            "order": result
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{order_id}/complete", response_model=OrderStatusResponse)
async def complete_order(
    order_id: int,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """
    Ishni yakunlash (Master)
    Status: in_progress -> completed
    """
    try:
        result = OrderService.complete_order(
            db=db,
            order_id=order_id,
            master_id=current_user.id
        )
        return {
            "success": True,
            "message": "Buyurtma tugallandi! Daromad hisoblandi.",
            "order": result
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{order_id}/cancel", response_model=MessageResponseOnly)
async def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Buyurtmani bekor qilish
    Client: faqat 'pending' bo'lsa
    Master: 'accepted' bo'lsa (jarima bo'lishi mumkin keyinchalik)
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Buyurtma topilmadi")

    # Permission check
    if order.client_id != current_user.id and order.master_id != current_user.id:
         raise HTTPException(status_code=403, detail="Bu buyurtmani bekor qilish huquqingiz yo'q")

    # Logic
    if current_user.is_client and not current_user.is_master:
        # Client
        if order.status != "pending":
            raise HTTPException(status_code=400, detail="Faqat kutilayotgan buyurtmani bekor qilish mumkin")
    else:
        # Master
        if order.status == "completed":
             raise HTTPException(status_code=400, detail="Tugallangan buyurtmani bekor qilib bo'lmaydi")

    order.status = "cancelled"
    db.commit()
    
    return {
        "success": True,
        "message": "Buyurtma bekor qilindi!"
    }

@router.post("/{order_id}/rate", response_model=MessageResponseOnly)
async def rate_order(
    order_id: int,
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Buyurtmaga baho berish (Completed bo'lgandan keyin)
    """
    # Buyurtmani tekshirish
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.status == "completed",
        or_(Order.client_id == current_user.id, Order.master_id == current_user.id)
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=404, 
            detail="Buyurtma topilmadi, tugallanmagan yoki sizga tegishli emas"
        )

    # Kim kimga baho beryapti
    if order.client_id == current_user.id:
        target_user_id = order.master_id
        rating_type = "client_to_master"
        rating_field = "master_rating"
        total_field = "master_total_ratings"
    elif order.master_id == current_user.id:
        target_user_id = order.client_id
        rating_type = "master_to_client"
        rating_field = "client_rating"
        total_field = "client_total_ratings"
    else:
        raise HTTPException(status_code=403, detail="Xatolik")

    if not target_user_id:
         raise HTTPException(status_code=400, detail="Baholash uchun ikkinchi tomon topilmadi")

    # Oldin baho berganmi?
    existing_rating = db.query(Rating).filter(
        Rating.order_id == order.id,
        Rating.rating_type == rating_type
    ).first()

    if existing_rating:
        raise HTTPException(
            status_code=400, 
            detail="Siz ushbu buyurtma bo'yicha allaqachon baho bergansiz!"
        )

    # Target userni topish
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    # Rating hisoblash
    current_rating = float(getattr(target_user, rating_field) or 0)
    total_ratings = getattr(target_user, total_field) or 0
    
    new_total_ratings = total_ratings + 1
    new_rating = ((current_rating * total_ratings) + rating_data.rating) / new_total_ratings
    
    setattr(target_user, rating_field, Decimal(str(round(new_rating, 2))))
    setattr(target_user, total_field, new_total_ratings)

    # Saqlash
    new_rating_obj = Rating(
        order_id=order.id,
        rater_id=current_user.id,
        rated_id=target_user.id,
        rating=rating_data.rating,
        comment=rating_data.comment,
        rating_type=rating_type
    )
    db.add(new_rating_obj)
    db.commit()
    
    return {
        "success": True,
        "message": "Baho muvaffaqiyatli saqlandi!"
    }
