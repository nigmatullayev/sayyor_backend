from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db, Category, ServiceType, ServiceRequest, MasterProfile, MasterService, User
from app.schemas import (
    CategoryCreate,
    ServiceTypeCreate,
    ServiceRequestListResponse,
    CategoryListResponse,
    AdminCategoryResponse,
    AdminCategoryDeleteResponse,
    ServiceTypeListResponse,
    AdminServiceTypeResponse,
    AdminServiceRequestApproveResponse,
    AdminServiceRequestRejectResponse,
    UserRoleUpdate,
    MessageResponseOnly,
)

# ... (skip to function)


router = APIRouter(prefix="/admin", tags=["Admin"])


def require_admin(x_admin_key: str = Header(None)):
    if not x_admin_key or x_admin_key != settings.ADMIN_SECRET:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin ruxsati yo'q"
        )


@router.get("/categories", response_model=CategoryListResponse)
async def list_categories(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    categories = db.query(Category).order_by(Category.sort_order.asc()).all()
    return {
        "success": True,
        "categories": categories
    }


@router.post("/categories", response_model=AdminCategoryResponse)
async def create_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    category = Category(
        name_uz=payload.name_uz,
        name_en=payload.name_en,
        name_ru=payload.name_ru,
        icon=payload.icon,
        parent_id=payload.parent_id,
        sort_order=payload.sort_order,
        is_active=True,
    )
    db.add(category)
    db.commit()
    db.refresh(category)

    return {"success": True, "category": category}


@router.put("/categories/{category_id}", response_model=AdminCategoryResponse)
async def update_category(
    category_id: int,
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Kategoriya topilmadi")

    category.name_uz = payload.name_uz
    category.name_en = payload.name_en
    category.name_ru = payload.name_ru
    category.icon = payload.icon
    category.parent_id = payload.parent_id
    category.sort_order = payload.sort_order

    db.commit()
    db.refresh(category)
    return {"success": True, "category": category}


@router.delete("/categories/{category_id}", response_model=AdminCategoryDeleteResponse)
async def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Kategoriya topilmadi")

    category.is_active = False
    db.commit()
    return {"success": True, "message": "Kategoriya o'chirildi"}


@router.get("/services", response_model=ServiceTypeListResponse)
async def list_services(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    services = db.query(ServiceType).all()
    return {"success": True, "services": services}


@router.post("/services", response_model=AdminServiceTypeResponse)
async def create_service(
    payload: ServiceTypeCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    service = ServiceType(
        category_id=payload.category_id,
        name_uz=payload.name_uz,
        name_en=payload.name_en,
        name_ru=payload.name_ru,
        description=payload.description,
        is_default=payload.is_default,
        is_active=payload.is_active,
        created_by=payload.created_by,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return {"success": True, "service": service}


@router.get("/service-requests", response_model=ServiceRequestListResponse)
async def list_service_requests(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    requests = db.query(ServiceRequest).order_by(ServiceRequest.created_at.desc()).all()
    return {"success": True, "requests": requests}


@router.post("/service-requests/{request_id}/approve", response_model=AdminServiceRequestApproveResponse)
async def approve_service_request(
    request_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    request = db.query(ServiceRequest).filter(ServiceRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="So'rov topilmadi")

    service = ServiceType(
        category_id=request.category_id,
        name_uz=request.service_name,
        description=request.description,
        is_default=False,
        is_active=True,
        created_by="admin",
    )
    request.status = "approved"
    db.add(service)
    db.flush()

    # Agar master profili bo'lsa, yangi xizmatni avtomatik biriktirish
    profile = db.query(MasterProfile).filter(MasterProfile.user_id == request.master_id).first()
    if profile:
        exists = db.query(MasterService).filter(
            MasterService.master_profile_id == profile.id,
            MasterService.service_type_id == service.id
        ).first()
        if not exists:
            db.add(MasterService(
                master_profile_id=profile.id,
                service_type_id=service.id
            ))

    db.commit()

    return {"success": True, "message": "So'rov tasdiqlandi", "service": service}


@router.post("/service-requests/{request_id}/reject", response_model=AdminServiceRequestRejectResponse)
async def reject_service_request(
    request_id: int,
    comment: str = None,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    request = db.query(ServiceRequest).filter(ServiceRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="So'rov topilmadi")

    request.status = "rejected"
    request.admin_comment = comment
    db.commit()

    return {"success": True, "message": "So'rov rad etildi"}


@router.post("/users/{user_id}/role", response_model=MessageResponseOnly)
async def update_user_role(
    user_id: int,
    payload: UserRoleUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    role = payload.role
    user.role = role
    
    if role == "master":
        user.is_master = True
    elif role == "client":
        user.is_master = False
    elif role == "admin":
        user.is_master = False
        
    db.commit()

    return {"success": True, "message": f"Foydalanuvchi roli '{role}' ga o'zgartirildi"}
