from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Union
from datetime import datetime
from decimal import Decimal
import re

# User Schemas
class UserBase(BaseModel):
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{1,14}$', description="Telefon raqami (masalan: +998901234567)")
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    role: str = Field(..., pattern='^(client|master|admin)$')  # 'client', 'master', 'admin'
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v): 
        # Faqat raqamlar, + va bo'sh joylarni qoldirish
        cleaned = re.sub(r'[^\d+]', '', v)
        if len(cleaned) < 10:
            raise ValueError('Telefon raqami juda qisqa')
        return cleaned

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = None
    profile_photo: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    city: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = None

class UserRoleUpdate(BaseModel):
    role: str = Field(..., pattern='^(client|master|admin)$')

class UserResponse(BaseModel):
    id: int
    phone: str
    name: Optional[str]
    role: str
    is_client: bool
    is_master: bool
    profile_photo: Optional[str]
    client_rating: Decimal
    client_total_ratings: int
    master_rating: Decimal
    master_total_ratings: int
    latitude: Optional[float]
    longitude: Optional[float]
    city: Optional[str]
    district: Optional[str]
    address: Optional[str]
    verified: bool
    available: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserPublic(BaseModel):
    id: int
    name: Optional[str]
    role: str
    is_client: bool
    is_master: bool
    profile_photo: Optional[str]
    client_rating: Decimal
    client_total_ratings: int
    master_rating: Decimal
    master_total_ratings: int
    city: Optional[str]
    district: Optional[str]
    verified: bool
    available: bool


class UserRatingSummary(BaseModel):
    id: int
    name: Optional[str]
    client_rating: Decimal
    client_total_ratings: int
    master_rating: Decimal
    master_total_ratings: int


class UserProfileResponse(BaseModel):
    success: bool
    user: UserResponse


class UserUpdateResponse(BaseModel):
    success: bool
    message: str
    user: UserResponse


class UserPublicResponse(BaseModel):
    success: bool
    user: UserPublic


class UserRateResponse(BaseModel):
    success: bool
    message: str
    user: UserRatingSummary


class CitiesResponse(BaseModel):
    success: bool
    cities: List[str]

# Auth Schemas
class OTPRequest(BaseModel):
    phone: str


class OTPVerify(BaseModel):
    phone: str
    code: str
    name: Optional[str] = None
    role: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class TokenData(BaseModel):
    id: int
    phone: str
    role: str


class SendOtpResponse(BaseModel):
    success: bool
    message: str
    user_exists: bool = False
    via: Optional[str] = None
    debug_otp: Optional[str] = None
    note: Optional[str] = None
    telegram_error: Optional[str] = None


class VerifyUserResponse(BaseModel):
    id: int
    phone: str
    name: Optional[str]
    role: str
    is_client: bool
    is_master: bool
    profile_photo: Optional[str]
    client_rating: Decimal
    client_total_ratings: int
    master_rating: Decimal
    master_total_ratings: int
    verified: bool


class VerifyOtpResponse(BaseModel):
    success: bool
    message: str
    token: str
    refresh_token: str
    token_type: str
    user: VerifyUserResponse

# Service Schemas
class ServiceBase(BaseModel):
    service_type_id: Optional[int] = Field(None, gt=0, description="Xizmat turi (ServiceType) ID")
    title: Optional[str] = Field(None, min_length=2, max_length=200, description="Xizmat nomi")
    description: Optional[str] = Field(None, max_length=2000, description="Xizmat tavsifi")
    category: Optional[str] = Field(None, min_length=2, max_length=100, description="Kategoriya (legacy)")
    price: Decimal = Field(..., gt=0, description="Narx (musbat son)")
    
    @field_validator('price')
    @classmethod
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Narx musbat bo\'lishi kerak')
        if v > 100000000:
            raise ValueError('Narx juda katta')
        return round(v, 2)

class ServiceCreate(ServiceBase):
    pass

class ServiceUpdate(BaseModel):
    service_type_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    price: Optional[Decimal] = None

class ServiceResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: Optional[str]
    category_id: Optional[int] = None
    service_type_id: Optional[int] = None
    price: Decimal
    master_id: int
    master_name: Optional[str] = None
    master_phone: Optional[str] = None
    master_rating: Optional[Decimal] = None
    master_verified: Optional[bool] = None
    master_photo: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ServiceListResponse(BaseModel):
    success: bool
    count: int
    total: int
    page: int
    pages: int
    services: List[ServiceResponse]


class ServiceDetailResponse(BaseModel):
    success: bool
    service: ServiceResponse


class ServiceCreateResponse(BaseModel):
    success: bool
    message: str
    service: ServiceResponse


class ServiceUpdateResponse(BaseModel):
    success: bool
    message: str
    service: ServiceResponse


class MessageResponseOnly(BaseModel):
    success: bool
    message: str

# Order Schemas
class OrderCreate(BaseModel):
    service_id: int = Field(..., gt=0)
    scheduled_date: datetime = Field(..., description="Buyurtma sanasi va vaqti")
    address: str = Field(..., min_length=10, max_length=500, description="To'liq manzil")
    notes: Optional[str] = Field(None, max_length=1000)
    
    @field_validator('scheduled_date')
    @classmethod
    def validate_scheduled_date(cls, v):
        if v < datetime.utcnow():
            raise ValueError('Buyurtma sanasi kelajakda bo\'lishi kerak')
        return v

class OrderStatusUpdate(BaseModel):
    status: str
    price: Optional[float] = None

class OrderResponse(BaseModel):
    id: int
    client_id: int
    master_id: Optional[int]
    service_id: int
    scheduled_date: datetime
    address: str
    status: str
    total_price: Decimal
    notes: Optional[str]
    created_at: datetime
    service_title: Optional[str] = None
    client_name: Optional[str] = None
    master_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class OrderCreateData(BaseModel):
    id: int
    status: str
    total_price: Decimal
    scheduled_date: datetime
    created_at: datetime
    service_id: int
    service_title: str
    service_category: Optional[str] = None
    service_category_id: Optional[int] = None
    service_type_id: Optional[int] = None
    master_id: Optional[int] = None


class OrderCreateResponse(BaseModel):
    success: bool
    message: str
    order: OrderCreateData


class OrderListItem(BaseModel):
    id: int
    service_id: int
    service_title: str
    service_category: Optional[str] = None
    service_category_id: Optional[int] = None
    service_type_id: Optional[int] = None
    master_name: Optional[str] = None
    master_phone: Optional[str] = None
    master_rating: Optional[Decimal] = None
    client_name: Optional[str] = None
    client_phone: Optional[str] = None
    scheduled_date: datetime
    address: str
    status: str
    total_price: Decimal
    notes: Optional[str] = None
    created_at: datetime


class OrderListResponse(BaseModel):
    success: bool
    count: int
    total: int
    page: int
    pages: int
    orders: List[OrderListItem]


class OrderDetail(BaseModel):
    id: int
    service_title: str
    service_description: Optional[str] = None
    service_category: Optional[str] = None
    service_category_id: Optional[int] = None
    service_type_id: Optional[int] = None
    client_name: Optional[str] = None
    client_phone: Optional[str] = None
    client_photo: Optional[str] = None
    master_name: Optional[str] = None
    master_phone: Optional[str] = None
    master_rating: Optional[Decimal] = None
    master_photo: Optional[str] = None
    scheduled_date: datetime
    address: str
    status: str
    total_price: Decimal
    notes: Optional[str] = None
    created_at: datetime


class OrderDetailResponse(BaseModel):
    success: bool
    order: OrderDetail


class OrderStatusUpdateData(BaseModel):
    id: int
    status: str
    updated_at: datetime


class OrderCompleteData(BaseModel):
    order_id: int
    status: str
    total_amount: Decimal
    master_earning: Decimal
    platform_commission: Decimal
    commission_percent: Decimal
    platform_commission_enabled: bool
    updated_at: datetime


class OrderStatusResponse(BaseModel):
    success: bool
    message: str
    order: Union[OrderStatusUpdateData, OrderCompleteData]

# Message Schemas
class MessageCreate(BaseModel):
    order_id: int
    message: str
    type: Optional[str] = "text"
    data: Optional[dict] = None

class MessageResponse(BaseModel):
    id: int
    order_id: int
    sender_id: int
    message: str
    type: Optional[str] = "text"
    data: Optional[dict] = None
    read: bool
    created_at: datetime
    sender_name: Optional[str] = None
    sender_photo: Optional[str] = None
    
    class Config:
        from_attributes = True


class MessageSendResponse(BaseModel):
    success: bool
    message: str
    data: MessageResponse


class MessageListResponse(BaseModel):
    success: bool
    count: int
    messages: List[MessageResponse]


class UnreadCountResponse(BaseModel):
    success: bool
    unread_count: int

# Master Dashboard Schemas
class MasterStats(BaseModel):
    pending_orders: int
    accepted_orders: int
    in_progress_orders: int
    completed_orders: int
    total_orders: int

class EarningsStats(BaseModel):
    total_earnings: Decimal
    pending_earnings: Decimal
    paid_earnings: Decimal

class DashboardResponse(BaseModel):
    stats: MasterStats
    earnings: EarningsStats
    recent_orders: List[OrderResponse]

class EarningResponse(BaseModel):
    id: int
    master_id: int
    order_id: int
    amount: Decimal
    paid: bool
    created_at: datetime
    service_title: Optional[str] = None
    client_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class EarningsSummary(BaseModel):
    total: Decimal
    pending: Decimal
    paid: Decimal


class MasterRecentOrder(BaseModel):
    id: int
    service_title: str
    client_name: str
    status: str
    total_price: Decimal
    scheduled_date: datetime
    created_at: datetime


class MasterDashboardData(BaseModel):
    stats: MasterStats
    earnings: EarningsStats
    recent_orders: List[MasterRecentOrder]


class MasterDashboardResponse(BaseModel):
    success: bool
    dashboard: MasterDashboardData


class MasterEarningItem(BaseModel):
    id: int
    order_id: int
    service_title: str
    client_name: str
    amount: Decimal
    paid: bool
    created_at: datetime


class MasterEarningsResponse(BaseModel):
    success: bool
    summary: EarningsSummary
    earnings: List[MasterEarningItem]

# Rating Schema
class RatingCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    order_id: int
    comment: Optional[str] = None

# Category & Service Schemas
class CategoryCreate(BaseModel):
    name_uz: str = Field(..., min_length=2, max_length=100)
    name_en: Optional[str] = None
    name_ru: Optional[str] = None
    icon: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: int = 0

class CategoryResponse(BaseModel):
    id: int
    name_uz: str
    name_en: Optional[str]
    name_ru: Optional[str]
    icon: Optional[str]
    parent_id: Optional[int]
    is_active: bool
    sort_order: int

    class Config:
        from_attributes = True


class CategoryListResponse(BaseModel):
    success: bool
    categories: List[CategoryResponse]


class ServiceTypeCreate(BaseModel):
    category_id: int = Field(..., gt=0)
    name_uz: str = Field(..., min_length=2, max_length=200)
    name_en: Optional[str] = None
    name_ru: Optional[str] = None
    description: Optional[str] = None
    is_default: bool = False
    is_active: bool = True
    created_by: str = "admin"

class ServiceTypeResponse(BaseModel):
    id: int
    category_id: int
    name_uz: str
    name_en: Optional[str]
    name_ru: Optional[str]
    description: Optional[str]
    is_default: bool
    is_active: bool

    class Config:
        from_attributes = True


class ServiceTypeListResponse(BaseModel):
    success: bool
    services: List[ServiceTypeResponse]


class ServiceRequestCreate(BaseModel):
    category_id: Optional[int] = Field(None, gt=0)
    custom_category_name: Optional[str] = Field(None, min_length=2, max_length=100)
    service_name: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = None

class ServiceRequestResponse(BaseModel):
    id: int
    master_id: int
    category_id: Optional[int]
    custom_category_name: Optional[str]
    service_name: str
    description: Optional[str]
    status: str
    admin_comment: Optional[str]

    class Config:
        from_attributes = True


class ServiceRequestListResponse(BaseModel):
    success: bool
    requests: List[ServiceRequestResponse]

# Availability Schema
class AvailabilityUpdate(BaseModel):
    available: bool


class AvailabilityUser(BaseModel):
    id: int
    name: str
    available: bool


class AvailabilityResponse(BaseModel):
    success: bool
    message: str
    user: AvailabilityUser

# Master Profile Schemas
class MasterProfileUpdate(BaseModel):
    bio: Optional[str] = None
    experience_years: Optional[int] = None
    price_type: Optional[str] = None  # hourly | fixed | negotiable
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    currency: Optional[str] = None
    working_hours: Optional[dict] = None

class MasterCategoriesUpdate(BaseModel):
    category_ids: List[int]

class MasterServicesUpdate(BaseModel):
    service_type_ids: List[int]


class MasterProfileCategory(BaseModel):
    id: int
    name_uz: str
    icon: Optional[str]


class MasterProfileService(BaseModel):
    id: int
    name_uz: str
    category_id: int
    custom_price: Optional[Decimal] = None


class MasterProfileResponseData(BaseModel):
    user_id: int
    name: str
    bio: Optional[str]
    experience_years: Optional[int]
    price_type: Optional[str]
    min_price: Optional[Decimal]
    max_price: Optional[Decimal]
    currency: Optional[str]
    working_hours: Optional[dict]
    is_verified: bool
    trust_level: Optional[str]
    trust_score: Optional[int]
    completed_orders: Optional[int]
    dispute_count: Optional[int]
    on_time_rate: Optional[float]
    categories: List[MasterProfileCategory]
    services: List[MasterProfileService]


class MasterProfileResponse(BaseModel):
    success: bool
    profile: MasterProfileResponseData


class MasterMessageResponse(BaseModel):
    success: bool
    message: str


class MasterServiceRequestResponse(BaseModel):
    success: bool
    message: str
    request_id: int


class MasterServiceItem(BaseModel):
    service_type_id: int
    service_name: str
    category_id: int
    category_name: str
    custom_price: Optional[Decimal] = None


class MasterServiceListResponse(BaseModel):
    success: bool
    services: List[MasterServiceItem]


class MasterIncomingOrderItem(BaseModel):
    id: int
    service_title: str
    service_category: Optional[str]
    client_name: str
    client_phone: str
    client_rating: Optional[Decimal]
    scheduled_date: datetime
    address: str
    total_price: Decimal
    notes: Optional[str]
    created_at: datetime


class MasterIncomingOrdersResponse(BaseModel):
    success: bool
    count: int
    orders: List[MasterIncomingOrderItem]

# Response Wrappers
class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[dict] = None

class ErrorResponse(BaseModel):
    success: bool = False
    message: str

# Notification Schemas
class NotificationResponse(BaseModel):
    id: int
    title: str
    body: str
    type: Optional[str]
    data: Optional[dict]
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationListResponse(BaseModel):
    success: bool
    notifications: List[NotificationResponse]


class NotificationReadResponse(BaseModel):
    success: bool
    message: str


class DeviceTokenUpdate(BaseModel):
    token: str


class SearchMasterItem(BaseModel):
    id: int
    name: Optional[str]
    profile_photo: Optional[str]
    master_rating: Decimal
    master_total_ratings: int
    city: Optional[str]
    district: Optional[str]
    price_type: Optional[str]
    min_price: Optional[Decimal]
    max_price: Optional[Decimal]
    distance_km: Optional[Decimal]
    active_orders_count: Optional[int] = 0


class SearchMastersResponse(BaseModel):
    success: bool
    count: int
    total: int
    page: int
    pages: int
    masters: List[SearchMasterItem]


class SearchCategoriesResponse(BaseModel):
    success: bool
    categories: List[CategoryResponse]


class SearchServicesResponse(BaseModel):
    success: bool
    services: List[ServiceTypeResponse]


class AdminCategoryResponse(BaseModel):
    success: bool
    category: CategoryResponse


class AdminCategoryDeleteResponse(BaseModel):
    success: bool
    message: str


class AdminServiceTypeResponse(BaseModel):
    success: bool
    service: ServiceTypeResponse


class AdminServiceRequestApproveResponse(BaseModel):
    success: bool
    message: str
    service: ServiceTypeResponse


class AdminServiceRequestRejectResponse(BaseModel):
    success: bool
    message: str