# Sayyor Platform

Sayyor — mijoz va ustalarni bog'laydigan xizmatlar bozori. Platforma **dual‑role** modelda: bitta foydalanuvchi ham client, ham master bo‘lishi mumkin.

## 1) Business Logic va Flovlar

### 1.1 Auth Flow
1. Telefon raqam → OTP yuborish
2. OTP tasdiq → JWT (access/refresh)
3. Login bo‘lsa user mavjudligi tekshiriladi

### 1.2 Master Onboarding Flow
1. User master bo‘lishni tanlaydi
2. Master profili yaratadi (bio, narx oraliq, ish vaqti)
3. Kategoriyalar va xizmat turlarini tanlaydi
4. Kerak bo‘lsa yangi xizmat uchun admin so‘rovi yuboradi

### 1.3 Service Flow (Master)
1. Master o‘ziga biriktirilgan **ServiceType** dan xizmat yaratadi
2. Service `category_id` va `service_type_id` bilan bog‘lanadi
3. Client search orqali xizmatlarni ko‘radi

### 1.4 Search & Filter Flow (Client)
- Filtrlar: kategoriya, xizmat turi, narx, reyting, masofa, shahar/tuman
- Natija: yaqin masterlar va ular taklif qilayotgan xizmatlar

### 1.5 Chat + Order Flow
1. Client master bilan chat ochadi
2. Narx/vaqt/joy kelishiladi
3. **Order yaratiladi**
4. Master accept/reject qiladi
5. Accept bo‘lgandan keyin **kontakt yuborish** ochiladi

### 1.6 Rating Flow (Bidirectional)
- Order tugagach:
  - Client → Master reyting
  - Master → Client reyting
- Ikkala tarafning reytingi alohida hisoblanadi

### 1.7 Admin Flow
1. Category/ServiceType boshqaruvi
2. Master so‘rovlari (approve/reject)
3. Trust/verification

### 1.8 Notification Flow
- Order, message, rating, warning kabi eventlarda notification yaratiladi

---

## 2) Backend Architecture (qisqacha)

**app/**
- `routers/` → HTTP endpointlar
- `services/` → Business logic (OrderService, CommissionService)
- `database.py` → SQLAlchemy modellari
- `schemas.py` → Pydantic request/response modellari
- `auth.py` → JWT va role tekshiruv

**Asosiy prinsip**: Routerlar faqat request/response bilan ishlaydi, biznes logika `services/` ichida.

---

## 3) Core Entities
- **User**: dual‑role, location, ratings
- **MasterProfile**: bio, price range, categories, services
- **Category**: xizmat kategoriyalari
- **ServiceType**: kategoriya ichidagi aniq xizmat turi
- **Service**: master taklif qiladigan aniq service
- **Order**: client ↔ master shartnoma
- **Message**: order chat
- **Rating**: client↔master
- **Notification**: app xabarlari

---

## 4) Run (Backend)
1. `.env` sozlash
2. `pip install -r requirements.txt`
3. `python main.py`

---

## 5) Admin Panel (Frontend)
`/sayyor_admin_panel` ichida statik admin panel UI bor (HTML/CSS/JS).

---

## 6) Important Rules
- Kontakt yuborish faqat order **accepted** bo‘lganda ochiladi
- Master faqat o‘ziga biriktirilgan xizmat turlaridan service yaratadi

---

> Bu README platformaning umumiy logikasini tushuntiradi. API endpointlar `API.md` faylda.
