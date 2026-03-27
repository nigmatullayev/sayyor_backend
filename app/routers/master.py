from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from decimal import Decimal
from app.database import (
    get_db,
    Order,
    Service,
    User,
    Earning,
    MasterProfile,
    MasterCategory,
    MasterService,
    Category,
    ServiceType,
    ServiceRequest,
    PriceType,
)
from app.schemas import (
    AvailabilityUpdate,
    MasterProfileUpdate,
    MasterCategoriesUpdate,
    MasterServicesUpdate,
    ServiceRequestCreate,
    ServiceRequestListResponse,
    MasterProfileResponse,
    MasterMessageResponse,
    MasterServiceRequestResponse,
    MasterServiceListResponse,
    MasterDashboardResponse,
    MasterEarningsResponse,
    AvailabilityResponse,
    MasterIncomingOrdersResponse,
)
from app.auth import get_current_master

router = APIRouter(prefix="/master", tags=["Master"])


def _get_or_create_master_profile(db: Session, user: User) -> MasterProfile:
    profile = db.query(MasterProfile).filter(MasterProfile.user_id == user.id).first()
    if profile:
        return profile
    profile = MasterProfile(user_id=user.id)
    db.add(profile)
    user.is_master = True
    user.role = "master"
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/profile", response_model=MasterProfileResponse)
async def get_master_profile(
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Master profilini olish"""
    profile = _get_or_create_master_profile(db, current_user)

    categories = [
        {
            "id": mc.category.id,
            "name_uz": mc.category.name_uz,
            "icon": mc.category.icon,
        }
        for mc in profile.categories
    ]
    services = [
        {
            "id": ms.service_type.id,
            "name_uz": ms.service_type.name_uz,
            "category_id": ms.service_type.category_id,
            "custom_price": float(ms.custom_price) if ms.custom_price else None,
        }
        for ms in profile.services
    ]

    return {
        "success": True,
        "profile": {
            "user_id": current_user.id,
            "name": current_user.name,
            "bio": profile.bio,
            "experience_years": profile.experience_years,
            "price_type": profile.price_type.value if profile.price_type else None,
            "min_price": float(profile.min_price) if profile.min_price else None,
            "max_price": float(profile.max_price) if profile.max_price else None,
            "currency": profile.currency,
            "working_hours": profile.working_hours,
            "is_verified": profile.is_verified,
            "trust_level": profile.trust_level,
            "trust_score": profile.trust_score,
            "completed_orders": profile.completed_orders,
            "dispute_count": profile.dispute_count,
            "on_time_rate": profile.on_time_rate,
            "categories": categories,
            "services": services,
        }
    }


@router.put("/profile", response_model=MasterMessageResponse)
async def update_master_profile(
    payload: MasterProfileUpdate,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Master profilini yangilash"""
    profile = _get_or_create_master_profile(db, current_user)

    if payload.bio is not None:
        profile.bio = payload.bio
    if payload.experience_years is not None:
        profile.experience_years = payload.experience_years
    if payload.price_type is not None:
        profile.price_type = PriceType(payload.price_type)
    if payload.min_price is not None:
        profile.min_price = payload.min_price
    if payload.max_price is not None:
        profile.max_price = payload.max_price
    if payload.currency is not None:
        profile.currency = payload.currency
    if payload.working_hours is not None:
        profile.working_hours = payload.working_hours

    db.commit()
    db.refresh(profile)

    return {"success": True, "message": "Master profil yangilandi"}


@router.post("/categories", response_model=MasterMessageResponse)
async def update_master_categories(
    payload: MasterCategoriesUpdate,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Master kategoriyalarini yangilash"""
    profile = _get_or_create_master_profile(db, current_user)

    db.query(MasterCategory).filter(
        MasterCategory.master_profile_id == profile.id
    ).delete()

    for category_id in payload.category_ids:
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail="Kategoriya topilmadi")
        db.add(MasterCategory(master_profile_id=profile.id, category_id=category_id))

    db.commit()
    return {"success": True, "message": "Kategoriyalar yangilandi"}


@router.put("/services", response_model=MasterMessageResponse)
async def update_master_services(
    payload: MasterServicesUpdate,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Master xizmatlarini yangilash"""
    profile = _get_or_create_master_profile(db, current_user)

    db.query(MasterService).filter(
        MasterService.master_profile_id == profile.id
    ).delete()

    for service_id in payload.service_type_ids:
        service = db.query(ServiceType).filter(ServiceType.id == service_id).first()
        if not service:
            raise HTTPException(status_code=404, detail="Xizmat topilmadi")
        db.add(MasterService(master_profile_id=profile.id, service_type_id=service_id))

    db.commit()
    return {"success": True, "message": "Xizmatlar yangilandi"}


@router.post("/services/request", response_model=MasterServiceRequestResponse)
async def request_new_service(
    payload: ServiceRequestCreate,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Master yangi xizmat qo'shish so'rovi"""
    if not payload.category_id and not payload.custom_category_name:
        raise HTTPException(status_code=400, detail="Kategoriya yoki maxsus kategoriya nomi talab qilinadi")

    if payload.category_id:
        category = db.query(Category).filter(Category.id == payload.category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail="Kategoriya topilmadi")

    request = ServiceRequest(
        master_id=current_user.id,
        category_id=payload.category_id,
        custom_category_name=payload.custom_category_name,
        service_name=payload.service_name,
        description=payload.description,
    )
    db.add(request)
    db.commit()
    db.refresh(request)

    return {"success": True, "message": "So'rov yuborildi", "request_id": request.id}


@router.get("/services", response_model=MasterServiceListResponse)
async def list_master_services(
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Masterga biriktirilgan xizmat turlari ro'yxati"""
    profile = db.query(MasterProfile).filter(MasterProfile.user_id == current_user.id).first()
    if not profile:
        return {"success": True, "services": []}

    services = db.query(MasterService, ServiceType, Category).join(
        ServiceType, MasterService.service_type_id == ServiceType.id
    ).join(
        Category, ServiceType.category_id == Category.id
    ).filter(MasterService.master_profile_id == profile.id).all()

    data = []
    for ms, st, cat in services:
        data.append({
            "service_type_id": st.id,
            "service_name": st.name_uz,
            "category_id": cat.id,
            "category_name": cat.name_uz,
            "custom_price": float(ms.custom_price) if ms.custom_price else None,
        })

    return {"success": True, "services": data}


@router.get("/service-requests", response_model=ServiceRequestListResponse)
async def list_master_service_requests(
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Masterning service requestlari"""
    requests = db.query(ServiceRequest).filter(
        ServiceRequest.master_id == current_user.id
    ).order_by(ServiceRequest.created_at.desc()).all()

    return {"success": True, "requests": requests}

@router.get("/dashboard", response_model=MasterDashboardResponse)
async def get_dashboard(
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Master dashboard (umumiy ma'lumotlar)"""
    
    # Buyurtmalar statistikasi
    stats = db.query(
        func.count().filter(Order.status == "pending").label("pending_orders"),
        func.count().filter(Order.status == "accepted").label("accepted_orders"),
        func.count().filter(Order.status == "in_progress").label("in_progress_orders"),
        func.count().filter(Order.status == "completed").label("completed_orders"),
        func.count().label("total_orders")
    ).filter(Order.master_id == current_user.id).first()
    
    # Daromad statistikasi
    earnings = db.query(
        func.coalesce(func.sum(Earning.amount), Decimal(0)).label("total_earnings"),
        func.coalesce(func.sum(Earning.amount).filter(Earning.paid == False), Decimal(0)).label("pending_earnings"),
        func.coalesce(func.sum(Earning.amount).filter(Earning.paid == True), Decimal(0)).label("paid_earnings")
    ).filter(Earning.master_id == current_user.id).first()
    
    # Oxirgi buyurtmalar
    recent_orders_query = db.query(
        Order,
        Service.title.label("service_title"),
        User.name.label("client_name")
    ).join(Service, Order.service_id == Service.id
    ).join(User, Order.client_id == User.id
    ).filter(Order.master_id == current_user.id
    ).order_by(Order.created_at.desc()
    ).limit(5)
    
    recent_results = recent_orders_query.all()
    recent_orders = []
    for order, service_title, client_name in recent_results:
        recent_orders.append({
            "id": order.id,
            "service_title": service_title,
            "client_name": client_name,
            "status": order.status,
            "total_price": order.total_price,
            "scheduled_date": order.scheduled_date,
            "created_at": order.created_at
        })
    
    return {
        "success": True,
        "dashboard": {
            "stats": {
                "pending_orders": stats.pending_orders or 0,
                "accepted_orders": stats.accepted_orders or 0,
                "in_progress_orders": stats.in_progress_orders or 0,
                "completed_orders": stats.completed_orders or 0,
                "total_orders": stats.total_orders or 0
            },
            "earnings": {
                "total_earnings": float(earnings.total_earnings),
                "pending_earnings": float(earnings.pending_earnings),
                "paid_earnings": float(earnings.paid_earnings)
            },
            "recent_orders": recent_orders
        }
    }

@router.get("/earnings", response_model=MasterEarningsResponse)
async def get_earnings(
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Master daromadlari"""
    
    # Daromadlar ro'yxati
    earnings_query = db.query(
        Earning,
        Order.id.label("order_id"),
        Service.title.label("service_title"),
        User.name.label("client_name")
    ).join(Order, Earning.order_id == Order.id
    ).join(Service, Order.service_id == Service.id
    ).join(User, Order.client_id == User.id
    ).filter(Earning.master_id == current_user.id
    ).order_by(Earning.created_at.desc())
    
    results = earnings_query.all()
    
    earnings_list = []
    for earning, order_id, service_title, client_name in results:
        earnings_list.append({
            "id": earning.id,
            "order_id": order_id,
            "service_title": service_title,
            "client_name": client_name,
            "amount": float(earning.amount),
            "paid": earning.paid,
            "created_at": earning.created_at
        })
    
    # Umumiy hisobot
    summary = db.query(
        func.coalesce(func.sum(Earning.amount), Decimal(0)).label("total"),
        func.coalesce(func.sum(Earning.amount).filter(Earning.paid == False), Decimal(0)).label("pending"),
        func.coalesce(func.sum(Earning.amount).filter(Earning.paid == True), Decimal(0)).label("paid")
    ).filter(Earning.master_id == current_user.id).first()
    
    return {
        "success": True,
        "summary": {
            "total": float(summary.total),
            "pending": float(summary.pending),
            "paid": float(summary.paid)
        },
        "earnings": earnings_list
    }

@router.patch("/availability", response_model=AvailabilityResponse)
async def update_availability(
    availability: AvailabilityUpdate,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Mavjudlikni o'zgartirish"""
    
    current_user.available = availability.available
    db.commit()
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": f"Siz endi {'mavjudsiz' if availability.available else 'band'}!",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "available": current_user.available
        }
    }

@router.get("/incoming-orders", response_model=MasterIncomingOrdersResponse)
async def get_incoming_orders(
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Kelayotgan buyurtmalar (pending)"""
    
    orders_query = db.query(
        Order,
        Service.title.label("service_title"),
        Service.category.label("service_category"),
        User.name.label("client_name"),
        User.phone.label("client_phone"),
        User.client_rating.label("client_rating")
    ).join(Service, Order.service_id == Service.id
    ).join(User, Order.client_id == User.id
    ).filter(
        Order.master_id == current_user.id,
        Order.status == "pending"
    ).order_by(Order.created_at.desc())
    
    results = orders_query.all()
    
    orders = []
    for order, service_title, service_category, client_name, client_phone, client_rating in results:
        orders.append({
            "id": order.id,
            "service_title": service_title,
            "service_category": service_category,
            "client_name": client_name,
            "client_phone": client_phone,
            "client_rating": float(client_rating) if client_rating else 0,
            "scheduled_date": order.scheduled_date,
            "address": order.address,
            "total_price": order.total_price,
            "notes": order.notes,
            "created_at": order.created_at
        })
    
    return {
        "success": True,
        "count": len(orders),
        "orders": orders
    }