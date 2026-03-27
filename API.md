# Sayyor API (Request/Response)

**Base URL:** `http://localhost:8000/api`

---

## Auth
### POST /auth/send-otp
**Request**
```json
{ "phone": "+998901234567", "is_login": true }
```
**Response**
```json
{ "success": true, "message": "OTP kod yuborildi! (Console'da ko'ring)", "via": "console" }
```

### POST /auth/verify-otp
**Request (register)**
```json
{ "phone": "+998901234567", "code": "123456", "name": "Ali", "role": "master" }
```
**Response**
```json
{
  "success": true,
  "message": "Muvaffaqiyatli ro'yxatdan o'tdingiz!",
  "token": "<access>",
  "refresh_token": "<refresh>",
  "user": {
    "id": 1,
    "phone": "+998901234567",
    "name": "Ali",
    "role": "master",
    "is_client": true,
    "is_master": true
  }
}
```

---

## User
### GET /user/profile
**Response**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "phone": "+998901234567",
    "name": "Ali",
    "role": "master",
    "is_client": true,
    "is_master": true,
    "client_rating": 4.9,
    "master_rating": 4.8,
    "city": "Toshkent",
    "district": "Yunusobod"
  }
}
```

### PUT /user/profile
**Request**
```json
{ "name": "Ali", "city": "Toshkent", "district": "Yunusobod", "address": "..." }
```
**Response**
```json
{ "success": true, "message": "Profil yangilandi!", "user": { "id": 1, "name": "Ali" } }
```

---

## Master
### GET /master/profile
**Response**
```json
{
  "success": true,
  "profile": {
    "user_id": 1,
    "bio": "5 yillik tajriba",
    "price_type": "negotiable",
    "min_price": 30000,
    "max_price": 60000,
    "categories": [{"id":1,"name_uz":"Santexnik"}]
  }
}
```

### PUT /master/profile
**Request**
```json
{ "bio": "Tajriba 5 yil", "min_price": 30000, "max_price": 60000 }
```

### POST /master/categories
**Request**
```json
{ "category_ids": [1, 2] }
```

### POST /master/services
**Request**
```json
{ "service_type_ids": [10, 11] }
```

### POST /master/services/request
**Request**
```json
{ "category_id": 1, "service_name": "Quvur ustasi", "description": "..." }
```

---

## Services
### GET /services
**Response**
```json
{ "success": true, "count": 1, "total": 1, "page": 1, "pages": 1, "services": [ ... ] }
```

### POST /services
**Request**
```json
{ "service_type_id": 10, "price": 50000 }
```

---

## Orders
### POST /orders
**Request**
```json
{ "service_id": 1, "scheduled_date": "2026-02-05T12:00:00Z", "address": "..." }
```
**Response**
```json
{ "success": true, "order": { "id": 1, "service_type_id": 10, "master_id": 2 } }
```

---

## Chat
### POST /chat/send
**Request**
```json
{ "order_id": 1, "message": "Salom" }
```
**Response**
```json
{ "success": true, "message": "Xabar yuborildi!", "data": { "id": 1, "message": "Salom" } }
```

**Kontakt cheklovi:** order `accepted` bo‘lmaguncha telefon/telegram/whatsapp bloklanadi.

---

## Search
### GET /search/masters
**Query**
```
?lat=41.2995&lon=69.2401&radius_km=10&category_id=1&min_rating=4
```

---

## Admin
**Header:** `X-Admin-Key: <ADMIN_SECRET>`

### GET /admin/service-requests
**Response**
```json
{ "success": true, "requests": [ { "id": 1, "service_name": "Quvur ustasi", "status": "pending" } ] }
```

---

## Notifications
### GET /notifications
**Response**
```json
{ "success": true, "notifications": [ { "id": 1, "title": "Yangi order" } ] }
```
