from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_DAYS: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 60
    OTP_EXPIRY_MINUTES: int = 5
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # CORS Settings
    CORS_ORIGINS: list = ["*"]  # Production'da faqat kerakli domenlarni kiriting
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]
    
    # Platform Commission Settings
    # Platforma komissiyasi sozlamalari
    PLATFORM_COMMISSION_ENABLED: bool = False  # Kelajakda yoqish uchun
    PLATFORM_COMMISSION_PERCENT: float = 5.0  # 5% platforma komissiyasi
    MIN_COMMISSION_AMOUNT: float = 1000.0  # Minimal komissiya summasi (so'm)
    
    # Telegram Bot Settings
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_ENABLED: bool = True  # Telegram orqali OTP yuborish (token bo'lsa)

    # Admin Panel Security
    ADMIN_SECRET: str = "change-me"  # Header: X-Admin-Key
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()