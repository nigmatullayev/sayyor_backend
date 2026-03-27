from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from app.database import get_db, User, OTPCode
from app.schemas import (
    OTPRequest,
    OTPVerify,
    RefreshTokenRequest,
    TokenPair,
    SendOtpResponse,
    VerifyOtpResponse,
)
from app.auth import create_access_token, create_refresh_token, verify_refresh_token
from app.config import settings
from app.telegram_bot import send_otp_sync

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/send-otp", response_model=SendOtpResponse)
async def send_otp(
    request: OTPRequest, 
    telegram_id: int = Query(None, include_in_schema=False),  # Hide from Swagger
    db: Session = Depends(get_db)
):
    """
    OTP kod yuborish
    
    - Telefon raqam orqali bazadan telegram_id ni avtomatik qidiradi
    - Agar foydalanuvchi botdan ro'yxatdan o'tgan bo'lsa, kod Telegram'ga boradi
    - Aks holda console'ga chiqadi
    """
    
    # Bazadan foydalanuvchini va uning telegram_id sini qidirish
    user = db.query(User).filter(User.phone == request.phone).first()
    
    effective_telegram_id = telegram_id
    if not effective_telegram_id and user and user.telegram_id:
        try:
            effective_telegram_id = int(user.telegram_id)
        except (ValueError, TypeError):
            pass

    # Faqat Telegram ID borganlarga kod yuborish
    if not effective_telegram_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Iltimos, avval Telegram botimizga kiring (@Sayyor_verify_bot) va 'Start' bosib raqamingizni tasdiqlang. Shundan so'ng kod keladi."
        )

    # Random 6 raqamli OTP
    otp_code = str(random.randint(100000, 999999))
    expires_at = datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
    
    # OTP'ni database'ga saqlash
    otp = OTPCode(
        phone=request.phone,
        code=otp_code,
        expires_at=expires_at
    )
    db.add(otp)
    db.commit()
    
    # Yuborish usuli
    if settings.TELEGRAM_ENABLED:
        from app.telegram_bot import send_otp_to_chat_id
        try:
            result = await send_otp_to_chat_id(effective_telegram_id, otp_code)
            
            if result["success"]:
                return {
                    "success": True,
                    "message": "OTP kod Telegram'ga yuborildi!",
                    "user_exists": True if user else False,
                    "via": "telegram"
                }
            else:
                error_msg = result.get("message", "")
                if "chat not found" in error_msg.lower():
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Telegram botimiz sizni taniy olmadi. Iltimos, @Sayyor_verify_bot botiga kiring, 'Start' tugmasini bosing va raqamingizni yuboring."
                    )
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Telegram botga xabar yuborishda texnik xatolik: {error_msg}"
                )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Xatolik yuz berdi: {str(e)}"
            )

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Telegram orqali yuborish o'chirilgan."
    )

@router.post("/verify-otp", response_model=VerifyOtpResponse)
async def verify_otp(request: OTPVerify, db: Session = Depends(get_db)):
    """OTP tekshirish va login/register"""
    
    print(f"\n🔍 VERIFY OTP: Phone={request.phone}, Code={request.code}")
    print(f"🕒 Server Time (UTC): {datetime.utcnow()}")

    # OTP'ni tekshirish
    otp = db.query(OTPCode).filter(
        OTPCode.phone == request.phone,
        OTPCode.code == request.code,
        OTPCode.verified == False,
        OTPCode.expires_at > datetime.utcnow()
    ).order_by(OTPCode.created_at.desc()).first()
    
    if not otp:
        # Debugging: Nega o'xshamadi?
        check = db.query(OTPCode).filter(
            OTPCode.phone == request.phone, 
            OTPCode.code == request.code
        ).order_by(OTPCode.created_at.desc()).first()
        
        if check:
            print(f"❌ OTP found but invalid: Expires={check.expires_at}, Verified={check.verified}")
            if check.expires_at <= datetime.utcnow():
                print("   Reason: Expired")
            if check.verified:
                print("   Reason: Already verified")
        else:
            print("❌ OTP code not found in DB at all for this phone")

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP kod noto'g'ri yoki muddati tugagan!"
        )
    
    print(f"✅ OTP Valid! Expires={otp.expires_at}")
    
    try:
        # OTP'ni verified qilish (commit keyinroq)
        otp.verified = True
        
        # Foydalanuvchi bormi tekshirish
        user = db.query(User).filter(User.phone == request.phone).first()
        
        is_new_user = False
        if not user:
            print(f"Creating new user for {request.phone}")
            # Yangi foydalanuvchi yaratish (Sign Up)
            role = request.role or "client"
            if role not in ["client", "master"]:
                role = "client"
                
            user = User(
                phone=request.phone,
                name=request.name or f"User_{request.phone[-4:]}",
                role=role,
                is_client=True,
                is_master=True if role == "master" else False,
                verified=True
            )
            db.add(user)
            db.flush() # ID olish uchun
            is_new_user = True
        else:
            print(f"Updating existing user {user.id}")
            # Foydalanuvchi mavjud
            if not user.verified:
                if request.name:
                    user.name = request.name
                
                # Rolni o'rnatish
                if request.role == "master":
                    user.role = "master"
                    user.is_master = True
                else:
                    user.role = "client"
                    user.is_client = True
            
            # Foydalanuvchini verified qilish
            user.verified = True
            db.flush()

        # Commit transaction (OTP + User updates)
        db.commit()
        db.refresh(user)

        # JWT token yaratish
        access_token = create_access_token({
            "id": user.id,
            "phone": user.phone,
            "role": user.role
        })
        refresh_token = create_refresh_token({
            "id": user.id,
            "phone": user.phone,
            "role": user.role
        })
        
        print("✅ Verify/Login successful")
        
        return {
            "success": True,
            "message": "Xush kelibsiz!",
            "token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "phone": user.phone,
                "name": user.name,
                "role": user.role,
                "is_client": user.is_client,
                "is_master": user.is_master,
                "profile_photo": user.profile_photo,
                "client_rating": float(user.client_rating or 0),
                "client_total_ratings": user.client_total_ratings,
                "master_rating": float(user.master_rating or 0),
                "master_total_ratings": user.master_total_ratings,
                "verified": user.verified
            }

    except Exception as e:
        db.rollback()
        print(f"❌ Error in verify_otp: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Tizimda xatolik yuz berdi. Iltimos qaytadan urinib ko'ring."
        )


@router.post("/refresh", response_model=TokenPair)
async def refresh_access_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh token orqali yangi access token olish"""

    token_data = verify_refresh_token(request.refresh_token)

    user = db.query(User).filter(User.id == token_data.id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Foydalanuvchi topilmadi"
        )

    access_token = create_access_token({
        "id": user.id,
        "phone": user.phone,
        "role": user.role
    })
    refresh_token = create_refresh_token({
        "id": user.id,
        "phone": user.phone,
        "role": user.role
    })

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }