from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Numeric, CheckConstraint, Index, JSON, Enum as SQLEnum
import enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from app.config import settings

# Database engine
engine = create_engine(
    settings.DATABASE_URL
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Models

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100))
    role = Column(String(20), default="client", nullable=False, index=True)
    
    # Dual Role System - user bir vaqtning o'zida ham client ham master bo'lishi mumkin
    is_client = Column(Boolean, default=True, nullable=False)   # Har kim client
    is_master = Column(Boolean, default=False, nullable=False)  # Faqat master bo'lsa True
    
    profile_photo = Column(String(255))
    telegram_id = Column(String(50), unique=True, nullable=True, index=True)
    device_token = Column(String(255), nullable=True) # FCM/APNs token
    
    # Location fields - user manzili
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    city = Column(String(100), nullable=True, index=True)
    district = Column(String(100), nullable=True)
    address = Column(Text, nullable=True)
    
    # Bidirectional Rating - ikki xil rating
    client_rating = Column(Numeric(3, 2), default=0.0, index=True)    # Master'dan olgan rating
    client_total_ratings = Column(Integer, default=0)
    master_rating = Column(Numeric(3, 2), default=0.0, index=True)    # Client'dan olgan rating
    master_total_ratings = Column(Integer, default=0)
    
    verified = Column(Boolean, default=False)
    available = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    services = relationship("Service", back_populates="master")
    client_orders = relationship("Order", foreign_keys="Order.client_id", back_populates="client")
    master_orders = relationship("Order", foreign_keys="Order.master_id", back_populates="master")
    sent_messages = relationship("Message", back_populates="sender")
    earnings = relationship("Earning", back_populates="master")
    notifications = relationship("Notification", back_populates="user")


class OTPCode(Base):
    __tablename__ = "otp_codes"
    
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), nullable=False, index=True)
    code = Column(String(6), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class PriceType(str, enum.Enum):
    HOURLY = "hourly"
    FIXED = "fixed"
    NEGOTIABLE = "negotiable"


class ServiceRequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Category(Base):
    """
    Xizmat kategoriyalari
    Masalan: Santexnik, Elektrchi, Qurilishchi
    """
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name_uz = Column(String(100), nullable=False, index=True)
    name_en = Column(String(100), nullable=True)
    name_ru = Column(String(100), nullable=True)
    icon = Column(String(255), nullable=True)  # Emoji yoki URL
    parent_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    parent = relationship("Category", remote_side=[id], backref="subcategories")
    services = relationship("ServiceType", back_populates="category")
    master_profiles = relationship("MasterCategory", back_populates="category")


class ServiceType(Base):
    """
    Har bir kategoriya ichidagi xizmat turlari
    Masalan: Santexnik -> Quvur o'rnatish, Vannaxona ta'mirlash
    """
    __tablename__ = "service_types"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    name_uz = Column(String(200), nullable=False, index=True)
    name_en = Column(String(200), nullable=True)
    name_ru = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    is_default = Column(Boolean, default=False)  # Admin tomonidan default qo'shilgan
    is_active = Column(Boolean, default=True, index=True)
    created_by = Column(String(20), nullable=False)  # 'admin', 'master', 'system'
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    category = relationship("Category", back_populates="services")
    master_services = relationship("MasterService", back_populates="service_type")


class MasterProfile(Base):
    """
    Master'ning to'liq profil ma'lumotlari
    """
    __tablename__ = "master_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)

    # Bio & Experience
    bio = Column(Text, nullable=True)
    experience_years = Column(Integer, default=0)

    # Price Range
    price_type = Column(SQLEnum(PriceType), default=PriceType.NEGOTIABLE)
    min_price = Column(Numeric(10, 2), nullable=True)
    max_price = Column(Numeric(10, 2), nullable=True)
    currency = Column(String(10), default="UZS")

    # Working Hours (JSON: {"mon": "9:00-18:00", "tue": "9:00-18:00"})
    working_hours = Column(JSON, nullable=True)

    # Verification
    is_verified = Column(Boolean, default=False)
    verification_documents = Column(JSON, nullable=True)  # Passport, selfie URLs
    verified_at = Column(DateTime, nullable=True)
    verified_by_admin_id = Column(Integer, nullable=True)

    # Trust metrics (admin va tizim hisoblaydi)
    trust_level = Column(String(20), default="new")  # new | beginner | trusted | pro
    trust_score = Column(Integer, default=0)  # 0-100
    completed_orders = Column(Integer, default=0)
    dispute_count = Column(Integer, default=0)
    on_time_rate = Column(Float, default=0.0)  # 0-100

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="master_profile")
    categories = relationship("MasterCategory", back_populates="master_profile")
    services = relationship("MasterService", back_populates="master_profile")


class MasterCategory(Base):
    """
    Master va uning kategoriyalari (many-to-many)
    Master bir necha kategoriyada ishlashi mumkin
    """
    __tablename__ = "master_categories"

    id = Column(Integer, primary_key=True, index=True)
    master_profile_id = Column(Integer, ForeignKey("master_profiles.id"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    master_profile = relationship("MasterProfile", back_populates="categories")
    category = relationship("Category", back_populates="master_profiles")

    __table_args__ = (
        Index('idx_master_category', 'master_profile_id', 'category_id', unique=True),
    )


class MasterService(Base):
    """
    Master va uning xizmatlari (many-to-many)
    Master bir necha xizmat turini taklif qilishi mumkin
    """
    __tablename__ = "master_services"

    id = Column(Integer, primary_key=True, index=True)
    master_profile_id = Column(Integer, ForeignKey("master_profiles.id"), nullable=False, index=True)
    service_type_id = Column(Integer, ForeignKey("service_types.id"), nullable=False, index=True)
    custom_price = Column(Numeric(10, 2), nullable=True)  # Alohida narx belgilashi mumkin
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    master_profile = relationship("MasterProfile", back_populates="services")
    service_type = relationship("ServiceType", back_populates="master_services")

    __table_args__ = (
        Index('idx_master_service', 'master_profile_id', 'service_type_id', unique=True),
    )


class ServiceRequest(Base):
    """
    Master'dan yangi xizmat qo'shish so'rovi
    Admin tasdiqlaishi kerak
    """
    __tablename__ = "service_requests"

    id = Column(Integer, primary_key=True, index=True)
    master_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    custom_category_name = Column(String(100), nullable=True)
    service_name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SQLEnum(ServiceRequestStatus), default=ServiceRequestStatus.PENDING, index=True)
    admin_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    master = relationship("User", backref="service_requests")
    category = relationship("Category", backref="service_requests")


class Rating(Base):
    """
    Bidirectional rating system
    Client → Master va Master → Client
    """
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    rater_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Kim rating bermoqda
    rated_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)  # Kimga rating
    rating = Column(Integer, nullable=False)  # 1-5
    rating_type = Column(String(30), nullable=False)  # 'client_to_master' | 'master_to_client'

    # Detail ratings (optional)
    quality_rating = Column(Integer, nullable=True)
    communication_rating = Column(Integer, nullable=True)
    timeliness_rating = Column(Integer, nullable=True)

    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    order = relationship("Order", backref="ratings")
    rater = relationship("User", foreign_keys=[rater_id], backref="given_ratings")
    rated = relationship("User", foreign_keys=[rated_id], backref="received_ratings")

    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="check_rating_range"),
        CheckConstraint("rating_type IN ('client_to_master', 'master_to_client')", name="check_rating_type"),
        Index('idx_rating_order', 'order_id', 'rating_type', unique=True),
    )


class Service(Base):
    __tablename__ = "services"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text)
    category = Column(String(100), nullable=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True, index=True)
    service_type_id = Column(Integer, ForeignKey("service_types.id"), nullable=True, index=True)
    price = Column(Numeric(10, 2), nullable=False, index=True)
    master_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    master = relationship("User", back_populates="services")
    category_ref = relationship("Category")
    service_type = relationship("ServiceType")
    orders = relationship("Order", back_populates="service")
    
    __table_args__ = (
        Index('idx_service_category_price', 'category', 'price'),
        Index('idx_service_master', 'master_id', 'created_at'),
    )


class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    master_id = Column(Integer, ForeignKey("users.id"), index=True)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False, index=True)
    scheduled_date = Column(DateTime, nullable=False, index=True)
    address = Column(Text, nullable=False)
    status = Column(String(50), default="pending", index=True)  # pending, accepted, in_progress, completed, cancelled
    total_price = Column(Numeric(10, 2), nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    client = relationship("User", foreign_keys=[client_id], back_populates="client_orders")
    master = relationship("User", foreign_keys=[master_id], back_populates="master_orders")
    service = relationship("Service", back_populates="orders")
    messages = relationship("Message", back_populates="order")
    earning = relationship("Earning", back_populates="order", uselist=False)
    
    __table_args__ = (
        CheckConstraint("status IN ('pending', 'accepted', 'in_progress', 'completed', 'cancelled')", name="check_status"),
        Index('idx_order_client_status', 'client_id', 'status'),
        Index('idx_order_master_status', 'master_id', 'status'),
        Index('idx_order_date', 'scheduled_date', 'created_at'),
    )


class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(20), default="text")  # text, location, image, etc.
    data = Column(JSON, nullable=True)  # additional data for location or images
    read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    order = relationship("Order", back_populates="messages")
    sender = relationship("User", back_populates="sent_messages")


class Earning(Base):
    __tablename__ = "earnings"
    
    id = Column(Integer, primary_key=True, index=True)
    master_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    paid = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    master = relationship("User", back_populates="earnings")
    order = relationship("Order", back_populates="earning")


class PlatformEarning(Base):
    """
    Platform daromadlari modeli
    
    Har bir order tugaganda platformaning komissiyasi bu yerga yoziladi.
    Kelajakda admin panel orqali umumiy daromadni ko'rish mumkin.
    """
    __tablename__ = "platform_earnings"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, unique=True, index=True)
    amount = Column(Numeric(10, 2), nullable=False)  # Komissiya summasi
    commission_percent = Column(Float, nullable=False)  # Qaysi foizda olingan (5.0, 10.0 va h.k.)
    total_order_amount = Column(Numeric(10, 2), nullable=False)  # Order'ning umumiy summasi
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    order = relationship("Order", backref="platform_commission")
    
    __table_args__ = (
        Index('idx_platform_earning_date', 'created_at'),
    )


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=False)
    type = Column(String(50), nullable=True)  # order, message, rating, warning
    data = Column(JSON, nullable=True)
    is_read = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = relationship("User", back_populates="notifications")


# Database initialization
def init_db():
    """Database jadvallarini yaratish"""
    Base.metadata.create_all(bind=engine)
    try:
        from app.seed_data import seed_categories_and_services
        db = SessionLocal()
        seed_categories_and_services(db)
        db.close()
    except Exception as e:
        print(f"⚠️ Seed data xatosi: {e}")
    print("✅ Database jadvallar muvaffaqiyatli yaratildi!")