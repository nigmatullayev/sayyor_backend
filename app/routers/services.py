from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import Optional, List
from decimal import Decimal
from app.database import get_db, Service, User, ServiceType, Category, MasterService, MasterProfile
from app.schemas import (
    ServiceCreate,
    ServiceUpdate,
    ServiceResponse,
    ServiceListResponse,
    ServiceDetailResponse,
    ServiceCreateResponse,
    ServiceUpdateResponse,
    MessageResponseOnly,
    CategoryListResponse,
)
from app.auth import get_current_user, get_current_master

router = APIRouter(prefix="/services", tags=["Services"])

@router.get("/", response_model=ServiceListResponse)
async def get_services(
    category: Optional[str] = None,
    category_id: Optional[int] = None,
    service_type_id: Optional[int] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
    min_rating: Optional[Decimal] = None,
    search: Optional[str] = Query(None, description="Xizmat nomi yoki tavsifida qidirish"),
    page: int = Query(1, ge=1, description="Sahifa raqami"),
    limit: int = Query(20, ge=1, le=100, description="Sahifadagi elementlar soni"),
    db: Session = Depends(get_db)
):
    """Barcha xizmatlarni olish (filterlash, qidiruv va pagination bilan)"""
    
    query = db.query(
        Service,
        User.name.label("master_name"),
        User.master_rating.label("master_rating"),
        User.verified.label("master_verified")
    ).join(User, Service.master_id == User.id)
    
    # Filterlash
    if category:
        query = query.filter(Service.category == category)
    if category_id:
        query = query.filter(Service.category_id == category_id)
    if service_type_id:
        query = query.filter(Service.service_type_id == service_type_id)
    if min_price:
        query = query.filter(Service.price >= min_price)
    if max_price:
        query = query.filter(Service.price <= max_price)
    if min_rating:
        query = query.filter(User.master_rating >= min_rating)
    
    # Qidiruv
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Service.title.ilike(search_term),
                Service.description.ilike(search_term)
            )
        )
    
    # Umumiy sonini olish (pagination uchun)
    total = query.count()
    
    # Tartiblash va pagination
    query = query.order_by(User.rating.desc(), Service.created_at.desc())
    offset = (page - 1) * limit
    results = query.offset(offset).limit(limit).all()
    
    services = []
    for service, master_name, master_rating, master_verified in results:
        service_dict = {
            "id": service.id,
            "title": service.title,
            "description": service.description,
            "category": service.category,
            "category_id": service.category_id,
            "service_type_id": service.service_type_id,
            "price": service.price,
            "master_id": service.master_id,
            "master_name": master_name,
            "master_rating": master_rating,
            "master_verified": master_verified,
            "created_at": service.created_at
        }
        services.append(service_dict)
    
    return {
        "success": True,
        "count": len(services),
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit,
        "services": services
    }

@router.get("/{service_id}", response_model=ServiceDetailResponse)
async def get_service(service_id: int, db: Session = Depends(get_db)):
    """Bitta xizmatni olish"""
    
    result = db.query(
        Service,
        User.name.label("master_name"),
        User.phone.label("master_phone"),
        User.master_rating.label("master_rating"),
        User.verified.label("master_verified"),
        User.profile_photo.label("master_photo")
    ).join(User, Service.master_id == User.id).filter(Service.id == service_id).first()
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Xizmat topilmadi!"
        )
    
    service, master_name, master_phone, master_rating, master_verified, master_photo = result
    
    return {
        "success": True,
        "service": {
            "id": service.id,
            "title": service.title,
            "description": service.description,
            "category": service.category,
            "category_id": service.category_id,
            "service_type_id": service.service_type_id,
            "price": service.price,
            "master_id": service.master_id,
            "master_name": master_name,
            "master_phone": master_phone,
            "master_rating": master_rating,
            "master_verified": master_verified,
            "master_photo": master_photo,
            "created_at": service.created_at
        }
    }

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ServiceCreateResponse)
async def create_service(
    service: ServiceCreate,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Yangi xizmat qo'shish (faqat master)"""
    
    service_type = None
    category_obj = None
    if service.service_type_id:
        service_type = db.query(ServiceType).filter(ServiceType.id == service.service_type_id).first()
        if not service_type:
            raise HTTPException(status_code=404, detail="Xizmat turi topilmadi!")
        category_obj = db.query(Category).filter(Category.id == service_type.category_id).first()

        # Master faqat o'ziga biriktirilgan xizmat turini qo'sha oladi
        profile = db.query(MasterProfile).filter(MasterProfile.user_id == current_user.id).first()
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Master profili topilmadi. Avval master profilini to'ldiring"
            )

        allowed = db.query(MasterService).filter(
            MasterService.master_profile_id == profile.id,
            MasterService.service_type_id == service_type.id
        ).first()
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu xizmat turini qo'shish uchun avval master xizmatlaridan tanlang yoki so'rov yuboring"
            )

    title = service.title or (service_type.name_uz if service_type else None)
    if not title:
        raise HTTPException(status_code=400, detail="Xizmat nomi kerak (title) yoki service_type_id bering")

    new_service = Service(
        title=title,
        description=service.description,
        category=service.category or (category_obj.name_uz if category_obj else None),
        category_id=category_obj.id if category_obj else None,
        service_type_id=service_type.id if service_type else None,
        price=service.price,
        master_id=current_user.id
    )
    
    db.add(new_service)
    db.commit()
    db.refresh(new_service)
    
    return {
        "success": True,
        "message": "Xizmat muvaffaqiyatli qo'shildi!",
        "service": {
            "id": new_service.id,
            "title": new_service.title,
            "description": new_service.description,
            "category": new_service.category,
            "category_id": new_service.category_id,
            "service_type_id": new_service.service_type_id,
            "price": new_service.price,
            "master_id": new_service.master_id,
            "created_at": new_service.created_at
        }
    }

@router.put("/{service_id}", response_model=ServiceUpdateResponse)
async def update_service(
    service_id: int,
    service_update: ServiceUpdate,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Xizmatni yangilash"""
    
    service = db.query(Service).filter(
        Service.id == service_id,
        Service.master_id == current_user.id
    ).first()
    
    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Xizmat topilmadi yoki sizga tegishli emas!"
        )
    
    # Yangilash
    if service_update.service_type_id:
        service_type = db.query(ServiceType).filter(ServiceType.id == service_update.service_type_id).first()
        if not service_type:
            raise HTTPException(status_code=404, detail="Xizmat turi topilmadi!")
        category_obj = db.query(Category).filter(Category.id == service_type.category_id).first()
        profile = db.query(MasterProfile).filter(MasterProfile.user_id == current_user.id).first()
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Master profili topilmadi. Avval master profilini to'ldiring"
            )

        allowed = db.query(MasterService).filter(
            MasterService.master_profile_id == profile.id,
            MasterService.service_type_id == service_type.id
        ).first()
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu xizmat turini o'zgartirish uchun avval master xizmatlaridan tanlang"
            )
        service.service_type_id = service_type.id
        service.category_id = category_obj.id if category_obj else None
        service.category = category_obj.name_uz if category_obj else service.category
        if not service_update.title:
            service.title = service_type.name_uz

    if service_update.title:
        service.title = service_update.title
    if service_update.description:
        service.description = service_update.description
    if service_update.category:
        service.category = service_update.category
    if service_update.price:
        service.price = service_update.price
    
    db.commit()
    db.refresh(service)
    
    return {
        "success": True,
        "message": "Xizmat yangilandi!",
        "service": {
            "id": service.id,
            "title": service.title,
            "description": service.description,
            "category": service.category,
            "category_id": service.category_id,
            "service_type_id": service.service_type_id,
            "price": service.price,
            "master_id": service.master_id,
            "created_at": service.created_at
        }
    }

@router.delete("/{service_id}", response_model=MessageResponseOnly)
async def delete_service(
    service_id: int,
    current_user: User = Depends(get_current_master),
    db: Session = Depends(get_db)
):
    """Xizmatni o'chirish"""
    
    service = db.query(Service).filter(
        Service.id == service_id,
        Service.master_id == current_user.id
    ).first()
    
    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Xizmat topilmadi yoki sizga tegishli emas!"
        )
    
    db.delete(service)
    db.commit()
    
    return {
        "success": True,
        "message": "Xizmat o'chirildi!"
    }

@router.get("/meta/categories", response_model=CategoryListResponse)
async def get_categories(db: Session = Depends(get_db)):
    """Kategoriyalar ro'yxati"""
    
    categories = db.query(Category).filter(Category.is_active == True).order_by(Category.sort_order).all()
    
    return {
        "success": True,
        "categories": categories
    }