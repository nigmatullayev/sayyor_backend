from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
import os
import uuid
import shutil
from sqlalchemy.orm import Session
from sqlalchemy import or_
from decimal import Decimal
from app.database import get_db, User, Order, Rating
from app.schemas import (
    UserUpdate,
    RatingCreate,
    UserProfileResponse,
    UserUpdateResponse,
    UserPublicResponse,
    UserRateResponse,
    CitiesResponse,
)
from app.auth import get_current_user
from app.location_utils import get_cities_list

router = APIRouter(prefix="/user", tags=["User"])

@router.get("/profile", response_model=UserProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mening profilim"""
    
    return {
        "success": True,
        "user": {
            "id": current_user.id,
            "phone": current_user.phone,
            "name": current_user.name,
            "role": current_user.role,
            "is_client": current_user.is_client,
            "is_master": current_user.is_master,
            "profile_photo": current_user.profile_photo,
            "client_rating": float(current_user.client_rating),
            "client_total_ratings": current_user.client_total_ratings,
            "master_rating": float(current_user.master_rating),
            "master_total_ratings": current_user.master_total_ratings,
            "latitude": current_user.latitude,
            "longitude": current_user.longitude,
            "city": current_user.city,
            "district": current_user.district,
            "address": current_user.address,
            "verified": current_user.verified,
            "available": current_user.available,
            "created_at": current_user.created_at
        }
    }

@router.put("/profile", response_model=UserUpdateResponse)
async def update_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Profilni yangilash"""
    
    if user_update.name:
        current_user.name = user_update.name
    if user_update.profile_photo:
        current_user.profile_photo = user_update.profile_photo
    if user_update.latitude is not None:
        current_user.latitude = user_update.latitude
    if user_update.longitude is not None:
        current_user.longitude = user_update.longitude
    if user_update.city is not None:
        current_user.city = user_update.city
    if user_update.district is not None:
        current_user.district = user_update.district
    if user_update.address is not None:
        current_user.address = user_update.address
    
    db.commit()
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": "Profil yangilandi!",
        "user": {
            "id": current_user.id,
            "phone": current_user.phone,
            "name": current_user.name,
            "role": current_user.role,
            "is_client": current_user.is_client,
            "is_master": current_user.is_master,
            "profile_photo": current_user.profile_photo,
            "client_rating": float(current_user.client_rating),
            "client_total_ratings": current_user.client_total_ratings,
            "master_rating": float(current_user.master_rating),
            "master_total_ratings": current_user.master_total_ratings,
            "latitude": current_user.latitude,
            "longitude": current_user.longitude,
            "city": current_user.city,
            "district": current_user.district,
            "address": current_user.address,
            "verified": current_user.verified,
            "available": current_user.available,
            "created_at": current_user.created_at
        }
    }

@router.get("/cities", response_model=CitiesResponse)
async def get_cities():
    """
    O'zbekiston shaharlari ro'yxati
    
    Mobil ilova uchun dropdown menu yaratish uchun ishlatiladi
    """
    return {
        "success": True,
        "cities": get_cities_list()
    }


@router.get("/{user_id}", response_model=UserPublicResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Boshqa foydalanuvchi profilini ko'rish"""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Foydalanuvchi topilmadi!"
        )
    
    return {
        "success": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "role": user.role,
            "is_client": user.is_client,
            "is_master": user.is_master,
            "profile_photo": user.profile_photo,
            "client_rating": float(user.client_rating),
            "client_total_ratings": user.client_total_ratings,
            "master_rating": float(user.master_rating),
            "master_total_ratings": user.master_total_ratings,
            "city": user.city,
            "district": user.district,
            "verified": user.verified,
            "available": user.available
        }
    }


@router.post("/upload-photo")
async def upload_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Foydalanuvchi rasm yuklashi"""
    # Fayl kengaytmasini tekshirish
    allowed_extensions = [".jpg", ".jpeg", ".png", ".webp", ".gif"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Faqat quyidagi turdagi rasmlar ruxsat etiladi: {', '.join(allowed_extensions)}"
        )
    
    # Hajmi tekshirish (Taxminan, chunki stream)
    # 5MB limit
    MAX_FILE_SIZE = 5 * 1024 * 1024
    
    # Real size check during read
    content = await file.read()
    
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Fayl hajmi 5MB dan oshmasligi kerak!"
        )

    # Uploads papkasi mavjudligini tekshirish
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    # Unikal fayl nomi yaratish
    file_name = f"profile_{current_user.id}_{uuid.uuid4().hex[:8]}{file_ext}"
    file_path = os.path.join(upload_dir, file_name)

    # Faylni saqlash
    try:
        with open(file_path, "wb") as buffer:
            buffer.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Faylni saqlashda xatolik yuz berdi: {str(e)}"
        )
    finally:
        await file.close()

    # Bazani yangilash
    photo_url = f"/api/uploads/{file_name}"
    current_user.profile_photo = photo_url
    db.commit()

    return {
        "success": True, 
        "message": "Profil rasmi yangilandi",
        "photo_url": photo_url
    }
