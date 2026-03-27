# 🏗️ Xizmat Bozori - Texnik Hujjat

## Maqsadi
Bu hujjat sayyor_backend ilovasining barcha business logikalarini batafsil tushuntiradi. Ilovani oxirigacha tushunish uchun har bir qismning murakkab mexanizmsi yozilgan.

---

## 📋 MUNDARIJA
1. [Umumiy Arxitektura](#umumiy-arxitektura)
2. [Database Modellari](#database-modellari)
3. [Autentifikatsiya Tizimi](#autentifikatsiya-tizimi)
4. [Buyurtma Tizimi](#buyurtma-tizimi)
5. [Ustaning Profil Tizimi](#ustaning-profil-tizimi)
6. [Reytinq va Baholanish](#reytinq-va-baholanish)
7. [Kommissiya Hisoblash](#kommissiya-hisoblash)
8. [Xizmatlar va Kategoriyalar](#xizmatlar-va-kategoriyalar)
9. [Chat va Xabarlar](#chat-va-xabarlar)
10. [Admin Panel](#admin-panel)
11. [API Endpoints](#api-endpoints)

---

# 🏗️ UMUMIY ARXITEKTURA

## Backend Strukturasi

Ilovaning bahvosi `FastAPI` framework'iga asoslangan va quyidagi qatlamlardan iborat:

```
┌─────────────────────────────────────────────────────────────┐
│                     HTTP REQUEST LAYER                       │
│         (Client → FastAPI Routers → HTTP Response)           │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                  ROUTERS & ENDPOINTS                         │
│  (auth, services, orders, master, user, chat, admin...)     │
│  Business logic'ni service'lardan chaqiradi                  │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   SERVICES LAYER                             │
│        (Business Logic - OrderService, CommissionService)    │
│        Asosiy mantiqlari va hisoblash ishlarini bajaradi     │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                  DATABASE LAYER                              │
│       (SQLAlchemy ORM - Models, Relationships)               │
│        PostgreSQL/SQLite bilan ishlanadi                     │
└─────────────────────────────────────────────────────────────┘
```

## Fayl Tuzilishi

```
sayyor_backend/
├── main.py                 # FastAPI app initialization
├── requirements.txt        # Python dependencies
├── app/
│   ├── config.py          # Sozlamalar (.env'dan olinadi)
│   ├── database.py        # SQLAlchemy models va sessions
│   ├── auth.py            # JWT token logic
│   ├── schemas.py         # Pydantic request/response models
│   ├── services/          # Business logic
│   │   ├── order_service.py
│   │   ├── commission_service.py
│   │   └── __init__.py
│   └── routers/           # API endpoints
│       ├── auth.py        # Login, Register, Tokens
│       ├── orders.py      # Order management
│       ├── services.py    # Service CRUD
│       ├── master.py      # Master profile
│       ├── user.py        # User profile
│       ├── chat.py        # Messages
│       ├── search.py      # Service search
│       ├── notifications.py  # Notifications
│       └── admin.py       # Admin panel
└── admin_panel/           # Frontend files
    ├── index.html
    ├── app.js
    └── styles.css
```

## Muqim Teknologiyalar

| Komponent | Texnologiya | Maqsadi |
|-----------|------------|--------|
| **Web Framework** | FastAPI 0.115.0 | API server |
| **Database ORM** | SQLAlchemy 2.0.36 | Database bilan ishlash |
| **Database Driver** | psycopg2/asyncpg | PostgreSQL bilan bog'lanish |
| **Authentication** | PyJWT + python-jose | Token yaratish va tekshirish |
| **Password Hashing** | passlib + bcrypt | Parol xavfsizligi |
| **Telegram Bot** | python-telegram-bot | OTP yuborish orqali |
| **Server** | Uvicorn | ASGI server |

---

# 🗄️ DATABASE MODELLARI

Database 9 ta asosiy model (jadval) dan iborat. Ularning o'zaro munasabatlari murakkab va bitta ikki yo'nalishli sistema:

## 1️⃣ User Model (Foydalanuvchilar)

```
┌──────────────────────────────────────────────────┐
│                    USERS                          │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ phone (str, UNIQUE) ← Ro'yxatdan o'tishning asosi│
│ name (str)                                        │
│ role (str) - 'client' yoki 'master'              │
│ is_client (bool) - Har bir user client           │
│ is_master (bool) - Faqat usta bo'lsa True        │
│ profile_photo (str)                              │
│ telegram_id (str, UNIQUE)                        │
│ location data: latitude, longitude, city, etc    │
│ client_rating (0-5) ← Ustadan olgan rating       │
│ master_rating (0-5) ← Clientdan olgan rating     │
│ verified (bool) - Phone verified                 │
│ available (bool) - Mavjudlik holati              │
│ created_at, updated_at                           │
└──────────────────────────────────────────────────┘
```

**Muqim Tafsilot:**
- **Ikki rol tizimi (Dual Role)**: Bir user ham client ham master bo'lishi mumkin!
  - `is_client=True` bo'lsa u mijoz (buyurtma qilishi mumkin)
  - `is_master=True` bo'lsa u usta (xizmat ko'rsatishi mumkin)
  
- **Ikki xil rating**:
  - `client_rating`: Master'dan olgan rating (u qanday usta ekanini ko'rsatadi)
  - `master_rating`: Client'dan olgan rating (u qanday client ekanini ko'rsatadi)
  - Har biri alohida hisoblansa va saqlanadi

**Relationship'lar:**
```
User → Services (1:Many) - Master o'zi ko'rsatadigan xizmatlar
User → Orders (2 yo'naliş):
  - client_orders: U qilgan buyurtmalar
  - master_orders: Unga kelgan buyurtmalar (u master bo'lsa)
User → Messages: O'zi yuborgan xabarlar
User → Earnings: Usta bo'lsa, ellgan daromadlar
User → Notifications: Uni olgan bildirishnomalar
```

---

## 2️⃣ OTPCode Model (Bir martalik Kodlar)

```
┌──────────────────────────────────────────────────┐
│                   OTP_CODES                       │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ phone (str) - Qaysi telefonga OTP yuborilgan     │
│ code (str) - 6 raqamli kod                       │
│ expires_at (datetime) - Qachon tugaydi           │
│ verified (bool) - Tekshirilgan yo'q?             │
│ created_at (datetime)                            │
└──────────────────────────────────────────────────┘
```

**Muqim Tafsilot:**
- **Muddati cheklangan**: Odatda 5 daqiqa (config'dan o'zgartiriladi)
- **Har ro'yxatdan o'tish uchun yangi OTP**: Xavfsizlik uchun
- **Telegram orqali yuborish**: Bot token bo'lsa, Telegram'ga yuboradi
- **Test rejimida**: `DEBUG=True` bo'lsa console'da console'da chiqadi

---

## 3️⃣ Category (Kategoriya)

```
┌──────────────────────────────────────────────────┐
│                  CATEGORIES                       │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ name_uz, name_en, name_ru (str)                  │
│ icon (str) - Emoji yoki rasm URL                 │
│ parent_id (int, FOREIGN KEY)                     │
│ is_active (bool)                                 │
│ sort_order (int) - Ko'rsatish tartibi            │
└──────────────────────────────────────────────────┘
```

**Misol:**
```
Main Category: 🏠 Uy ta'mirlash
├─ Sub: Elektr (parent_id=1)
├─ Sub: Suv (parent_id=1)
└─ Sub: Psixolog (parent_id=1)

Main Category: 💼 Bizneslash
```

**Relationship:**
```
Category → ServiceType (1:Many) - Kategoriya ichidagi xizmat turlari
Category → ServiceRequest (1:Many) - Master'lardan yangi xizmat so'rovlari
Category → MasterCategory (Many:Many) - Master qaysi kategoriyalarda ishlaydi
```

---

## 4️⃣ ServiceType (Xizmat Turi)

```
┌──────────────────────────────────────────────────┐
│              SERVICE_TYPES                        │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ category_id (int, FK → Categories)               │
│ name_uz, name_en, name_ru (str)                  │
│ description (text)                               │
│ is_default (bool) - Admin qo'shganmi?            │
│ is_active (bool)                                 │
│ created_by (str) - 'admin', 'master', 'system'   │
│ created_at (datetime)                            │
└──────────────────────────────────────────────────┘
```

**Misol:**
```
Category: Uy ta'mirlash
├─ ServiceType: Quvur o'rnatish
├─ ServiceType: Vannaxona ta'mirlash
└─ ServiceType: Yangilanish

Category: Texnik xizmatlar
├─ ServiceType: Kompyuter ta'mirlash
└─ ServiceType: Telefonni ta'mirlash
```

**Relationship:**
```
ServiceType → MasterService (1:Many) - Master bu xizmatni taklif qilaydi
Category → ServiceType (1:Many)
```

---

## 5️⃣ MasterProfile (Ustaning To'liq Profili)

```
┌──────────────────────────────────────────────────┐
│            MASTER_PROFILES                        │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ user_id (int, FK, UNIQUE) - Qaysi user usta     │
│ bio (text) - Biografiya                          │
│ experience_years (int)                           │
│ price_type (enum) - hourly|fixed|negotiable      │
│ min_price, max_price (decimal)                   │
│ currency (str) - odatda "UZS"                    │
│ working_hours (JSON)                             │
│   {"mon": "9:00-18:00", "tue": "9:00-18:00"}    │
│ is_verified (bool) - Admin tasdiqladimi?         │
│ verification_documents (JSON) - Hujjat URL'lari  │
│ trust_level (str) - new|beginner|trusted|pro     │
│ trust_score (int) - 0-100                        │
│ completed_orders (int)                           │
│ dispute_count (int)                              │
│ on_time_rate (float) - 0-100                     │
└──────────────────────────────────────────────────┘
```

**Muqim Tafsilot:**

1. **Working Hours (Ish Vaqti)**: JSON formatida saqlanadi
   ```json
   {
     "mon": "9:00-18:00",
     "tue": "9:00-18:00",
     "wed": "10:00-20:00",
     "thu": "9:00-18:00",
     "fri": "9:00-18:00",
     "sat": "10:00-16:00",
     "sun": "off"
   }
   ```

2. **Trust System** (Ishonch Tizimi):
   - `trust_level`: Yangi master "new" bilan boshlanadi
   - Buyurtmalar yig'ilgan sari "beginner" → "trusted" → "pro" ga o'tadi
   - `trust_score`: O'z ixtiyorida hisoblanydi (yakuniy usul belgilanishi kerak)

3. **Verification** (Tekshiruv):
   - Admin pasport, selfie va boshqa hujjatlarni talab qilishi mumkin
   - `verification_documents` - JSON'da URL'lar saqlanadi
   - `verified_at` - Miss vaqti saqlanadi

**Relationship:**
```
MasterProfile ← User (1:1) - Har bir user'ning 1 ta profili
MasterProfile → MasterCategory (1:Many) - Master qaysi kategoriyalarda ishlaydi
MasterProfile → MasterService (1:Many) - Master qaysi xizmatlarni taklif qiladi
```

---

## 6️⃣ MasterCategory & MasterService (Many-to-Many)

```
┌─────────────────────────────────────┐
│       MASTER_CATEGORIES              │
├─────────────────────────────────────┤
│ id (int)                             │
│ master_profile_id (FK)               │
│ category_id (FK)                     │
│ created_at                           │
│ UNIQUE(master_id, category_id)       │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│       MASTER_SERVICES                │
├─────────────────────────────────────┤
│ id (int)                             │
│ master_profile_id (FK)               │
│ service_type_id (FK)                 │
│ custom_price (decimal) - Alohida narx│
│ created_at                           │
│ UNIQUE(master_id, service_id)        │
└─────────────────────────────────────┘
```

**Nega 2 ta alohida model?**
- Bir master bir necha kategoriyada ishlashi mumkin
- Bir kategoriya ichida one master bir necha xizmat taklif qilishi mumkin
- Har bir xizmat uchun alohida narx belgilashi mumkin (`custom_price`)

**Misol:**
```
Master: Ali (id=1)
├─ MasterCategory: Uy ta'mirlash
├─ MasterCategory: Texnik xizmatlar
│
└─ MasterService: 
   ├─ Quvur o'rnatish (custom_price=50000)
   ├─ Vannaxona ta'mirlash (custom_price=75000)
   └─ Kompyuter ta'mirlash (custom_price=30000)
```

---

## 7️⃣ Service Model (Xizmat - Legacy)

```
┌──────────────────────────────────────────────────┐
│                  SERVICES                         │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ title (str) - Xizmat nomi                        │
│ description (text)                               │
│ category (str) - Legacy (kategoriya nomi)        │
│ category_id (FK) - Yangi tizim                   │
│ service_type_id (FK)                             │
│ price (decimal) - Narxi                          │
│ master_id (FK) - Kim taklif qilaydi              │
│ created_at, updated_at                           │
└──────────────────────────────────────────────────┘
```

**Muqim Tafsilot:**
- Bu model Legacy (eski) o'qida, yangi tizim `MasterService`'dan foydalanadi
- Faqat database'da turadi, API'da MasterService ishlatiladi

**Relationship:**
```
Service → User (N:1) - Master
Service → Order (1:Many) - Qaysi buyurtmalar shu xizmat uchun
```

---

## 8️⃣ Order (Buyurtma)

```
┌──────────────────────────────────────────────────┐
│                   ORDERS                          │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ client_id (FK) - Kim buyurtma qildi              │
│ master_id (FK) - Kim bajarar (usta)              │
│ service_id (FK) - Qaysi xizmat uchun             │
│ scheduled_date (datetime) - Ishlash sanasi       │
│ address (text) - Manzil                          │
│ status (str) - Holati (quyida tafsilot)         │
│ total_price (decimal) - Umumiy narx              │
│ notes (text) - Izohlar                           │
│ created_at, updated_at                           │
└──────────────────────────────────────────────────┘
```

**Order Status Hayoti (Lifecycle):**

```
1. PENDING (Kutilmoqda)
   └─> Client xizmatni tanlab buyurtma qildi
   └─> Master hali qabul qilmadi yoki ko'rmadi

2. ACCEPTED (Qabul qilingan)
   └─> Master "Bu buyurtmani bajaramiz" dedi
   └─> Client bildirildi, usta kelib qoladi

3. IN_PROGRESS (Jarayonda)
   └─> Master ish boshlanadi
   └─> Chat orqali muloqot mavjud

4. COMPLETED (Tugallangan) ⭐ MUHIM
   └─> Master "Ish tugallandi" dedi
   └─> KOMISSIYA HISOBLASH SHUNING UCHUN KETADI!
   └─> Earning yaratiladi
   └─> Rating mumkin bo'ladi

5. CANCELLED (Bekor qilingan)
   └─> Istalgan tomondan bekor qilish mumkin
   └─> Pul qaytariladi (future feature)
```

**Relationship:**
```
Order → User (Client) (N:1)
Order → User (Master) (N:1)
Order → Service (N:1)
Order → Message (1:Many) - Chat
Order → Rating (1:Many) - Client/Master ratinglari
Order → Earning (1:1) - Master ning daromadi
Order → PlatformEarning (1:1) - Platform komissiyasi
```

---

## 9️⃣ Rating (Baholanish)

```
┌──────────────────────────────────────────────────┐
│                   RATINGS                         │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ order_id (FK) - Qaysi buyurtma uchun             │
│ rater_id (FK) - Kim rating bermoqda              │
│ rated_id (FK) - Kimga rating berilmoqda          │
│ rating (1-5) - Baho                              │
│ rating_type (str) - Turi (quyida tafsilot)      │
│ quality_rating (int) - Sifat (optional)          │
│ communication_rating (int) - Aloqa (optional)    │
│ timeliness_rating (int) - O'z vaqtida (optional)║
│ comment (text) - Sharh                           │
│ created_at                                        │
└──────────────────────────────────────────────────┘
```

**Rating Tiplari:**

1. **client_to_master**: Client master'ni baholaydi
   - Misol: Client "Usta juda yaxshi ish qildi" → 5 yulduz
   - Bu master'ning `client_rating`'ini ko'taradi

2. **master_to_client**: Master client'ni baholaydi
   - Misol: Master "Client juda yaxshi inson" → 4 yulduz
   - Bu client'ning `master_rating`'ini ko'taradi

**Constraint'lar:**
- Rating 1 dan 5 gacha (CheckConstraint)
- Bir order uchun faqat 1 ta rating turdan (client_to_master yoki master_to_client)

**Calculation Logic (Hisoblash Formulasi):**
```
User.client_rating = SUM(all client_to_master ratings) / COUNT(ratings)
User.master_rating = SUM(all master_to_client ratings) / COUNT(ratings)
```

---

## 🔟 Message (Chat Xabarlari)

```
┌──────────────────────────────────────────────────┐
│                   MESSAGES                        │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ order_id (FK) - Qaysi buyurtma uchun chat        │
│ sender_id (FK) - Kim yubordi (Client yoki Master)│
│ message (text) - Xabar mazmuni                   │
│ read (bool) - O'qilganmi?                        │
│ created_at (datetime)                            │
└──────────────────────────────────────────────────┘
```

**Muqim Tafsilot:**
- Chat har doim order ichida bo'ladi
- Order yaratilish vaqtida chat awtomatik tayyorlanadi
- Direct message yo'q, faqat order-level chat

---

## 1️⃣1️⃣ Earning (Usta ning Daromadi)

```
┌──────────────────────────────────────────────────┐
│                   EARNINGS                        │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ master_id (FK) - Qaysi usta uchun                │
│ order_id (FK) - Qaysi buyurtmadan               │
│ amount (decimal) - Summa (KOMISSIYA AYRILGAN)   │
│ paid (bool) - To'langan yo'q?                    │
│ created_at (datetime)                            │
└──────────────────────────────────────────────────┘
```

**Muqim Tafsilot:**
- Order "completed" bo'lganda awtomatik yaratiladi
- `amount` = total_price - commission (komissiya ayrilgan)
- Future: Hisobot chiqarish uchun (withdrawal system)

**Misol:**
```
Order: id=5, total_price=500,000
Commission: 5% = 25,000
Earning: amount = 475,000 (usta bunga oladi!)
```

---

## 1️⃣2️⃣ PlatformEarning (Platform Komissiyasi)

```
┌──────────────────────────────────────────────────┐
│            PLATFORM_EARNINGS                      │
├──────────────────────────────────────────────────┤
│ id (int, PRIMARY KEY)                            │
│ order_id (FK) - Qaysi buyurtmadan               │
│ amount (decimal) - Komissiya summasi             │
│ commission_percent (float) - 5%, 10%, vs         │
│ total_order_amount (decimal) - Order'ning summasi│
│ created_at (datetime)                            │
└──────────────────────────────────────────────────┘
```

**Muqim Tafsilot:**
- `PLATFORM_COMMISSION_ENABLED=False` bo'lsa, bu jadval bo'sh turun (hozircha)
- Kelajakda `PLATFORM_COMMISSION_ENABLED=True` qilingan vaqt, komissiya avtomatik hisoblanadi
- Admin panel'dan daromadlarni ko'rish uchun kerak

---

## 1️⃣3️⃣ Notification (Bildirishnomalar)

```
┌──────────────────────────────────────────────────┐
│              NOTIFICATIONS                        │
├──────────────────────────────────────────────────┤
│ id (int)                                          │
│ user_id (FK) - Kimga bildirishnoma                │
│ title (str) - Sarlavha                            │
│ body (text) - Mazmuni                             │
│ type (str) - order|message|rating|warning        │
│ data (JSON) - Qo'shimcha ma'lumot                │
│ is_read (bool) - O'qilganmi?                     │
│ created_at                                        │
└──────────────────────────────────────────────────┘
```

**Misol Bildirishnomalar:**
```
1. type="order", data={"order_id": 5}
   "Xuddi yangi buyurtma qabul qilindi!"

2. type="message", data={"order_id": 3}
   "Ustadan sizga yangi xabar!"

3. type="rating", data={"rating": 5}
   "Client siz uchun 5 yulduz berdi!"
```

---

## 🔗 Database Relationship Diagramma

```
┌────────────┐      ┌──────────────┐      ┌────────────┐
│   Users    │◄────►│MasterProfiles│◄────►│ Categories │
│            │      │              │      │            │
├────────────┤      └──────────────┘      └────────────┘
│ id         │         ▲
│ phone      │         │
│ name       │         │
│ is_master  │         │
│ is_client  │         └─MasterService─┐
│ ratings!2  │                          │
└────────────┘                          │
     ▲                                   │
     │                    ┌──────────────┘
     │                    │
┌────┴─────┬─────────────►│◄─────────────────┐
│           │              │                  │
│         Services    ServiceTypes       ServiceRequest
│           │           ▲                    │
│           │           │                    │
│    ┌──────▼────────────┘                   │
│    │                                       │
│  Orders ────────────────► Message         │
│    │                        ▲             │
│    │                        │             │
│    ├──────Earnings ◄────────┘             │
│    │     (usta daromadi)                  │
│    │                                       │
│    └──────Rating ◄────────────────────────┘
│    │     (5 yulduzli sistem)
│    │
│    └──────PlatformEarning
│           (komissiya)
│
└───────►Notification
         (bildirishnomalar)
```

---

# 🔐 AUTENTIFIKATSIYA TIZIMI

Bu bo'limi ilovanyng "QPL asosiy xavfsizlik" qismini tushuntiradi.

## 🚀 Autentifikatsiya Qisqacha Sxema

```
CLIENT                          SERVER
  │                                │
  │──1. /auth/send-otp ────────►   │
  │    {phone, is_login}           │
  │                                │ Generate OTP code
  │                                │ Save to DB (5 min exp)
  │◄───────────OTP yuborish────────│
  │    (Telegram yoki Console)     │
  │                                │
  │──2. /auth/verify-otp ────────► │
  │    {phone, code, [name,role]}  │
  │                                │ Tekshirish
  │                                │ Access Token yarata
  │                                │ Refresh Token yarata
  │◄─── access_token, refresh ─────│
  │────── token ────────────────────│
  │                                │
  │──3. API Request ──────────────►│
  │    Header: Authorization:...   │
  │                                │ Token verify
  │◄───── Response (user data) ────│
```

## 📱 OTP (One-Time Password) Yuborish

### Qadami 1: `/auth/send-otp` Endpoint

**Request:**
```json
{
  "phone": "+998901234567",
  "is_login": false  // true bo'lsa register (yangi), false bo'lsa login
}
```

**Business Logic:**
```python
# 1. Agar login bo'lsa, user database'da mavjudligini tekshira
if request.is_login == true:
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException("Foydalanuvchi topilmadi!")

# 2. Random 6 raqamli OTP kod yarata
otp_code = random_number(100000, 999999)  # Misol: 573821

# 3. OTP kodini database'ga saqlaya va expiry time'ni belgilaya
expires_at = now() + 5_minutes  # config'dan o'z vaqti
otp = OTPCode(
    phone=phone,
    code=otp_code,
    expires_at=expires_at
)
db.save(otp)

# 4. Telegramga yuborish (agar token bo'lsa)
if TELEGRAM_ENABLED and telegram_id:
    send_to_telegram(telegram_id, f"Your OTP: {otp_code}")
else:
    print(f"📱 OTP: {otp_code}")  # Console'da chiqarish
```

**Response:**
```json
{
  "success": true,
  "message": "OTP kod yuborildi!",
  "via": "telegram",  // yoki "console"
  "debug_otp": "573821"  // DEBUG mode faqat
}
```

### Qadami 2: `/auth/verify-otp` Endpoint

**Request:**
```json
{
  "phone": "+998901234567",
  "code": "573821",
  "name": "Ali",        // Register uchun
  "role": "master"      // yoki "client"
}
```

**Business Logic:**
```python
# 1. OTP kodini tekshira
otp = db.query(OTPCode).filter(
    OTPCode.phone == phone and OTPCode.code == code
).first()

if not otp:
    raise HTTPException("OTP kod notog'ri!")

# 2. OTP muddatini tekshira
if now() > otp.expires_at:
    raise HTTPException("OTP muddati tugagan!")

# 3. User borligini tekshira
user = db.query(User).filter(User.phone == phone).first()

# 4. Agar user yo'q bo'lsa (REGISTER), yangi user yarata
if not user:
    user = User(
        phone=phone,
        name=name or "User",
        role=role or "client",
        is_client=True,
        is_master=(role == "master")
    )
    db.save(user)

# 5. JWT tokenlar yarata (access va refresh)
access_token = create_access_token({
    "id": user.id,
    "phone": user.phone,
    "role": user.role,
    "type": "access"  # Token turi
})

refresh_token = create_refresh_token({
    "id": user.id,
    "phone": user.phone,
    "role": user.role,
    "type": "refresh"  # Token turi
})

# 6. OTP'ni verified holati bilan belgilaya
otp.verified = True
db.save(otp)

return {
    "access_token": access_token,
    "refresh_token": refresh_token,
    "token_type": "bearer",
    "user": {...}
}
```

## 🔑 JWT Token Tizimi

### Token Yaratish

```python
def create_access_token(data: dict):
    """Access token yaratish - 30 kun amal qiladi"""
    payload = {
        "id": user_id,           # User ID
        "phone": phone,          # Phone raqami
        "role": role,            # 'client' yoki 'master'
        "type": "access",        # Token turi
        "exp": now + 30_days     # Expiry time
    }
    token = JWT_ENCODE(payload, SECRET_KEY, "HS256")
    return token

def create_refresh_token(data: dict):
    """Refresh token yaratish - 60 kun amal qiladi"""
    payload = {
        "id": user_id,
        "phone": phone,
        "role": role,
        "type": "refresh",       # Token turi
        "exp": now + 60_days
    }
    token = JWT_ENCODE(payload, SECRET_KEY, "HS256")
    return token
```

### Token Tekshirish

```python
async def get_current_user(token: str, db: Session):
    """API request har bir chaqiruvshida token tekshiradi"""
    
    # 1. Token decode qila
    try:
        payload = JWT_DECODE(token, SECRET_KEY)
    except:
        raise HTTPException("Token yaroqsiz!")
    
    # 2. Token turi tekshira
    if payload.get("type") != "access":
        raise HTTPException("Token turi noto'g'ri!")
    
    # 3. Token expiry tekshira (automatic by JWT library)
    # Agar exp < now, exception raise qiladi
    
    # 4. User ID'dan user'ni database'dan oladi
    user = db.query(User).filter(User.id == payload["id"]).first()
    
    return user
```

### Token Yangilash (Refresh)

**Request:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Business Logic:**
```python
# 1. Refresh token tekshira
payload = JWT_DECODE(refresh_token, SECRET_KEY)
if payload.get("type") != "refresh":
    raise HTTPException("Bu refresh token emas!")

# 2. Yangi access token yarata
new_access_token = create_access_token({
    "id": payload["id"],
    "phone": payload["phone"],
    "role": payload["role"]
})

return {
    "access_token": new_access_token,
    "token_type": "bearer"
}
```

## 🛡️ Role-Based Access Control (RBAC)

```python
# Middleware'lar yordamida kirish cheklash

# Faqat client'lar uchun
async def get_current_client(user: User = Depends(get_current_user)):
    if not user.is_client:
        raise HTTPException("Faqat client'lar foydalana oladi!")
    return user

# Faqat master'lar uchun
async def get_current_master(user: User = Depends(get_current_user)):
    if not user.is_master:
        raise HTTPException("Faqat master'lar foydalana oladi!")
    return user

# Faqat admin'lar uchun (future)
async def get_current_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException("Faqat admin'lar!")
    return user
```

---

# 🛒 BUYURTMA TIZIMI

Buyurtma tizimi ilovaning qalbi! Bu qismi order yaratish, yangilash va tugallashni tushuntiradi.

## 📋 Buyurtma Hayoti (Order Lifecycle)

### 1. PENDING → ACCEPTED (Master qabul qilish)

```
┌──────────────────────────────────┐
│  CLIENT: "Bu xizmatni xoxlayman"  │
│  /orders POST                    │
│  {                               │
│    "service_id": 5,              │
│    "scheduled_date": "2026-02-20"│
│    "address": "Tashkent",        │
│    "notes": "Tez bajarishni xoxla│
│  }                               │
└──────────────────────────────────┘
           │
           ▼
    ✅ Order yaratiladi
    Order(
        id=123,
        client_id=1,
        master_id=5,
        service_id=10,
        status="pending",
        total_price=500000,
        scheduled_date="2026-02-20"
    )
           │
           ▼
  NOTIFICATION: Master'ga bildirishnoma!
  "Yangi buyurtma! Client: Ali, Manzil: Tashkent"
           │
           ▼
┌──────────────────────────────────┐
│  MASTER: "Ok, men bajaramn!"     │
│  /orders/{id}/accept POST        │
└──────────────────────────────────┘
           │
           ▼
    ✅ Status: pending → accepted
    Notification: Client'ga bildirishnoma!
    "Usta buyurtmani qabul qildi!"
```

### 2. ACCEPTED → IN_PROGRESS (Ish boshlanadi)

```
┌──────────────────────────────────┐
│  MASTER: "Ish boshlandі!"        │
│  /orders/{id}/start POST         │
└──────────────────────────────────┘
           │
           ▼
    ✅ Status: accepted → in_progress
```

### 3. IN_PROGRESS → COMPLETED (Ish tugallandi) ⭐ MUHIM

```
┌──────────────────────────────────┐
│  MASTER: "Ish tugallandi!"       │
│  /orders/{id}/complete POST      │
└──────────────────────────────────┘
           │
           ▼
    ✅ Status: in_progress → completed
    
    🔴 KOMISSIYA HISOBLASH:
    ├─ total_price = 500,000
    ├─ commission = 5% = 25,000
    ├─ master_earning = 475,000
    └─ Earning object va PlatformEarning yaratiladi
    
    ✅ Earning yaratiladi:
    Earning(
        master_id=5,
        order_id=123,
        amount=475000,
        paid=False
    )
    
    ✅ PlatformEarning yaratiladi (agar enabled):
    PlatformEarning(
        order_id=123,
        amount=25000,
        commission_percent=5.0,
        total_order_amount=500000
    )
           │
           ▼
    NOTIFICATION:
    ├─ Master'ga: "Ish tugallandi! +475,000 dan olasiz"
    └─ Client'ga: "Usta ish tugalladi! Reyting bera olasiz"
           │
           ▼
    🌟 RATING MUMKIN:
    Client master'ni baholaya oladi (5 yulduzli)
    Master client'ni baholaya oladi (5 yulduzli)
```

## 💼 OrderService Business Logic (Asosiy Mantiq)

Register'dan keyin ko'rib chiqilgan har bir funksiya:

### `OrderService.create_order()`

```python
def create_order(db, client_id, service_id, scheduled_date, address, notes):
    """Buyurtma yaratish"""
    
    # 1. Service'ni olish
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise ValueError("Xizmat topilmadi!")
    
    # 2. Order object yaratish
    order = Order(
        client_id=client_id,
        master_id=service.master_id,  # Service owner = master
        service_id=service_id,
        scheduled_date=scheduled_date,
        address=address,
        total_price=service.price,     # Service narxini qo'l
        notes=notes,
        status="pending"
    )
    
    # 3. Database'ga saqlash
    db.add(order)
    db.commit()
    
    # 4. Notification: Master'ga bildirishnoma
    create_notification(
        user_id=service.master_id,
        title="Yangi buyurtma!",
        type="order",
        data={"order_id": order.id}
    )
    
    return order_to_dict(order)
```

### `OrderService.complete_order()`

```python
def complete_order(db, order_id, master_id):
    """Buyurtmani topshlash va komissiya hisoblash"""
    
    # 1. Order'ni olish (master faqat o'zi buyurtmasini tugata oladi)
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.master_id == master_id
    ).first()
    
    if not order:
        raise ValueError("Buyurtma topilmadi yoki noto'g'ri master!")
    
    if order.status == "completed":
        raise ValueError("Buyurtma allaqachon tugallangan!")
    
    # 2. KOMISSIYA HISOBLASH (MUHIM!)
    commission_data = CommissionService.calculate_commission(
        float(order.total_price)
    )
    # commision_data = {
    #     'commission_amount': 25000.0,
    #     'master_amount': 475000.0,
    #     'commission_percent': 5.0
    # }
    
    # 3. Order statusini yangilash
    order.status = "completed"
    
    # 4. Earning yaratish (master uchun)
    earning = Earning(
        master_id=master_id,
        order_id=order_id,
        amount=Decimal(commission_data['master_amount'])  # 475000
    )
    db.add(earning)
    
    # 5. Platform komissiyasini saqlash (agar enabled bo'lsa)
    platform_earning = CommissionService.create_platform_earning(
        db=db,
        order=order,
        commission_data=commission_data
    )
    
    # 6. Database'ga saqlash
    db.commit()
    
    # 7. Notification: Client'ga "Usta ish tugalladi"
    create_notification(
        user_id=order.client_id,
        title="Usta isingizni tugalladi!",
        type="order",
        data={"order_id": order.id}
    )
    
    return {
        "order_id": order.id,
        "status": "completed",
        "total_amount": 500000,
        "master_earning": 475000,
        "platform_commission": 25000,
        "commission_percent": 5.0
    }
```

### `OrderService.update_order_status()`

```python
def update_order_status(db, order_id, master_id, new_status):
    """Status yangilash (complete emas)"""
    
    # accepted, in_progress, cancelled statuses uchun
    if new_status == "completed":
        raise ValueError("complete_order() istomali!")
    
    valid_statuses = ["accepted", "in_progress", "cancelled"]
    if new_status not in valid_statuses:
        raise ValueError(f"Noto'g'ri status!")
    
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.master_id == master_id
    ).first()
    
    if not order:
        raise ValueError("Buyurtma topilmadi!")
    
    order.status = new_status
    db.commit()
    
    return order_to_dict(order)
```

## 📉 Order Statuses va Permissions

| Status | Master | Client | Izoh |
|--------|--------|--------|------|
| **pending** | Ko'radi ✅ | Ko'radi ✅ | Kutilmoqda |
| **accepted** | O'zgartira oladi ✅ | Ko'radi ✅ | Master qabul |
| **in_progress** | O'zgartira oladi ✅ | Ko'radi ✅ | Ish boshlanib |
| **completed** | Faqat ko'radi ❌ | Faqat ko'radi ❌ | Rating mumkin |
| **cancelled** | Bittasi bekor qila oladi ✅ | Bittasi bekor qila oladi ✅ | Tugatildi |

---

# 👨‍💼 USTANING PROFIL TIZIMI

Master profili ilovaning eng murakkab qismi. Yangi master'dan xizmatlar qo'shish va tekshiruvgacha barcha qadam bor.

## Master Profil Yaratish va Yangilash

### 1. Master Profilini Yaratish (Dastlabki)

```python
# Master /master/profile GET qilganda:
# 1. User uchun MasterProfile mavjudligini tekshira
# 2. Yo'q bo'lsa, yangi profile yarata (empty)

def _get_or_create_master_profile(db, user):
    """Master bo'lsu uchun profile yarata (lazy creation)"""
    
    profile = db.query(MasterProfile).filter(
        MasterProfile.user_id == user.id
    ).first()
    
    if profile:
        return profile
    
    # Profile yo'q bo'lsa, yangi yarata
    profile = MasterProfile(
        user_id=user.id,
        bio=None,
        experience_years=0,
        price_type=PriceType.NEGOTIABLE,
        trust_level="new",
        trust_score=0,
        completed_orders=0
    )
    
    user.is_master = True  # User now is master
    
    db.add(profile)
    db.commit()
    
    return profile
```

### 2. Master Profil Info Yangilash

**Endpoint:** `/master/profile-update PUT`

**Request:**
```json
{
  "bio": "Men 10 yillik elektr ustasiman",
  "experience_years": 10,
  "price_type": "hourly",  // hourly | fixed | negotiable
  "min_price": 30000,
  "max_price": 100000,
  "working_hours": {
    "mon": "9:00-18:00",
    "tue": "9:00-18:00",
    "wed": "10:00-20:00",
    "thu": "9:00-18:00",
    "fri": "9:00-18:00",
    "sat": "10:00-16:00",
    "sun": "off"
  }
}
```

**Business Logic:**
```python
# Master profil ma'lumotlarini yangilash
profile.bio = request.bio
profile.experience_years = request.experience_years
profile.price_type = request.price_type
profile.min_price = request.min_price
profile.max_price = request.max_price
profile.working_hours = request.working_hours

db.commit()
```

### 3. Master Kategoriyalarini Belgilash

Master qaysi kategoriyalarda ishlaydi?

**Endpoint:** `/master/categories-update PUT`

**Request:**
```json
{
  "category_ids": [1, 3, 5]  // Kategoriya ID'lari
}
```

**Business Logic:**
```python
profile = _get_or_create_master_profile(db, user)

# 1. Eski kategoriyalarni o'chirish
db.query(MasterCategory).filter(
    MasterCategory.master_profile_id == profile.id
).delete()

# 2. Yangi kategoriyalar qo'shish
for category_id in request.category_ids:
    master_cat = MasterCategory(
        master_profile_id=profile.id,
        category_id=category_id
    )
    db.add(master_cat)

db.commit()
```

**Misol:**
```
Master Ali:
├─ Category: Uy ta'mirlash
├─ Category: Texnik xizmatlar
└─ Category: Elektr ishlari
```

### 4. Master Xizmatlarini (ServiceTypes) Belgilash

Master kategoriya ichidagi qaysi exact xizmatlarni taklif qiladi?

**Endpoint:** `/master/services-update PUT`

**Request:**
```json
{
  "services": [
    {
      "service_type_id": 5,
      "custom_price": 50000
    },
    {
      "service_type_id": 10,
      "custom_price": 75000
    },
    {
      "service_type_id": 12,
      "custom_price": null  // Default narxdan foydalanish
    }
  ]
}
```

**Business Logic:**
```python
profile = _get_or_create_master_profile(db, user)

# 1. Eski xizmatlarni o'chirish
db.query(MasterService).filter(
    MasterService.master_profile_id == profile.id
).delete()

# 2. Yangi xizmatlar qo'shish
for service_data in request.services:
    master_service = MasterService(
        master_profile_id=profile.id,
        service_type_id=service_data['service_type_id'],
        custom_price=service_data.get('custom_price')
    )
    db.add(master_service)

db.commit()
```

**Misol:**
```
Master Ali quyidagi xizmatlarni taklif qiladi:

ServiceType: Quvur tiklash → Price: 50,000
ServiceType: Vannaxona ta'mirlash → Price: 75,000
ServiceType: Elektr o'rnatish → Price: 30,000 (default)
```

### 5. Yangi Xizmat So'rov Yuborish (Service Request)

Master yangi (Custom) xizmat qo'shmoqchi bo'lsa?

**Endpoint:** `/master/request-service POST`

**Request:**
```json
{
  "category_id": 1,
  "service_name": "Gaz bo'rusiligini o'rnatish",
  "description": "10 metrgaracha bo'ru"
}
```

**Business Logic:**
```python
# 1. ServiceRequest yaratish
request_obj = ServiceRequest(
    master_id=current_user.id,
    category_id=request.category_id,
    service_name=request.service_name,
    description=request.description,
    status=ServiceRequestStatus.PENDING  # Admin tekshishi kerak
)

db.add(request_obj)
db.commit()

# 2. Admin notification
create_notification(
    user_id=admin_id,
    title="Yangi xizmat so'rovi!",
    type="service_request",
    data={"request_id": request_obj.id}
)

return {"success": True, "message": "So'rov yuborildi, admin tekshiri kutilmoqda"}
```

**Admin Qadam:**
```python
# Admin /admin/serviceRequests/{id}/approve POST
request_obj = db.query(ServiceRequest).filter(id=id).first()
request_obj.status = ServiceRequestStatus.APPROVED  # yoki REJECTED

# Approved bo'lsa, yangi ServiceType yaratish (optional)
if request_obj.status == "APPROVED":
    service_type = ServiceType(
        category_id=request_obj.category_id,
        name_uz=request_obj.service_name,
        description=request_obj.description,
        is_default=False,
        created_by="admin"
    )
    db.add(service_type)

db.commit()
```

## Trust System (Ishonch Tizimi)

Master'ni baholash tizimi:

```python
class TrustLevel(Enum):
    NEW = "new"              # 0-10 buyurtma
    BEGINNER = "beginner"    # 11-30 buyurtma
    TRUSTED = "trusted"      # 31-100 buyurtma
    PRO = "pro"              # 100+ buyurtma va high rating
```

**Hisoblash Logikasi:**
```python
def calculate_trust_score(master_profile):
    """Trust score hisoblash (0-100 scale)"""
    
    score = 0
    
    # Buyurtma soni asosida
    completed = master_profile.completed_orders
    if completed >= 100:
        score += 40
    elif completed >= 50:
        score += 30
    elif completed >= 20:
        score += 20
    elif completed >= 10:
        score += 10
    
    # Rating asosida
    rating = master_profile.user.client_rating
    if rating >= 4.8:
        score += 40
    elif rating >= 4.5:
        score += 30
    elif rating >= 4.0:
        score += 20
    elif rating >= 3.5:
        score += 10
    
    # On-time rate
    if master_profile.on_time_rate >= 95:
        score += 15
    elif master_profile.on_time_rate >= 85:
        score += 10
    elif master_profile.on_time_rate >= 75:
        score += 5
    
    # Dispute count (negative)
    disputes = master_profile.dispute_count
    if disputes > 10:
        score -= 30
    elif disputes > 5:
        score -= 15
    elif disputes > 0:
        score -= 5
    
    return max(0, min(100, score))

def update_trust_level(master_profile):
    """Trust level yangilash"""
    score = calculate_trust_score(master_profile)
    completed = master_profile.completed_orders
    
    if completed >= 100 and score >= 80:
        master_profile.trust_level = "pro"
    elif completed >= 30 and score >= 60:
        master_profile.trust_level = "trusted"
    elif completed >= 10 and score >= 40:
        master_profile.trust_level = "beginner"
    else:
        master_profile.trust_level = "new"
    
    master_profile.trust_score = score
    db.commit()
```

### Trust Level Effects (Ta'sir)

| Level | Imkoniyatlar | Qo'shimcha |
|-------|-------------|----------|
| **new** | Faqat limitli buyurtma | Birinchi va ikkinchi buyurtmada xavf kam |
| **beginner** | Barcha xizmat turi | Yangilanishi uzoq |
| **trusted** | Barcha xizmat turi + Featured | Search'da yuqori pozitsiya |
| **pro** | Barcha xizmat + Premium Badge | "Pro Master" badge, search'da birinchi |

---

# ⭐ REYTINQ VA BAHOLANISH TIZIMI

Reytinq tizimi ikki yo'nalishli:
- Client → Master: "Bu usta qandaydi?"
- Master → Client: "Bu client qandaydi?"

## Rating Yaratish

Order completed bo'lgandan keyin:

**Endpoint:** `/orders/{id}/rate POST`

**Request (Client → Master):**
```json
{
  "rating": 5,
  "quality_rating": 5,
  "communication_rating": 4,
  "timeliness_rating": 5,
  "comment": "Juda yaxshi usta! Tavsiya qilamn!"
}
```

**Request (Master → Client):**
```json
{
  "rating": 4,
  "comment": "Client yaxshi insan edi"
}
```

**Business Logic:**
```python
def create_rating(db, order_id, rater_id, rated_id, rating_data):
    """Rating yaratish"""
    
    # 1. Order completed bo'lganini tekshira
    order = db.query(Order).filter(Order.id == order_id).first()
    if order.status != "completed":
        raise ValueError("Faqat tugallangan buyurtmalarga rating berish mumkin!")
    
    # 2. Rater va rated user'ni tekshira
    rater = check_user_exists(rater_id)
    rated = check_user_exists(rated_id)
    
    # 3. Rating turini aniqlash
    if rater_id == order.client_id:
        rating_type = "client_to_master"
    elif rater_id == order.master_id:
        rating_type = "master_to_client"
    else:
        raise ValueError("Noto'g'ri taraf!")
    
    # 4. Rating object yaratish
    rating = Rating(
        order_id=order_id,
        rater_id=rater_id,
        rated_id=rated_id,
        rating=rating_data['rating'],
        rating_type=rating_type,
        quality_rating=rating_data.get('quality_rating'),
        communication_rating=rating_data.get('communication_rating'),
        timeliness_rating=rating_data.get('timeliness_rating'),
        comment=rating_data.get('comment')
    )
    
    db.add(rating)
    
    # 5. USER RATING'NI YANGILASH (MUHIM!)
    update_user_ratings(db, rated_id, rating_type, rating_data['rating'])
    
    db.commit()
    
    return rating_to_dict(rating)

def update_user_ratings(db, user_id, rating_type, new_rating_value):
    """User rating field'larini yangilash"""
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if rating_type == "client_to_master":
        # Client master'ni baholadi → master'ning client_rating'ini ko'tarish
        user.client_total_ratings += 1
        
        # Average hisoblash
        total_sum = (
            float(user.client_rating) * (user.client_total_ratings - 1) +
            new_rating_value
        )
        user.client_rating = Decimal(total_sum / user.client_total_ratings)
        
    elif rating_type == "master_to_client":
        # Master client'ni baholadi → client'ning master_rating'ini ko'tarish
        user.master_total_ratings += 1
        
        total_sum = (
            float(user.master_rating) * (user.master_total_ratings - 1) +
            new_rating_value
        )
        user.master_rating = Decimal(total_sum / user.master_total_ratings)
    
    db.commit()
```

## Rating Formula (Formulasi)

```
Arifmetik o'rtacha:
Average = (rating1 + rating2 + rating3 + ...) / count

Misol:
Usta 3 ta rating oldi: 5, 4, 5
Average = (5 + 4 + 5) / 3 = 4.67
client_rating = 4.67
client_total_ratings = 3
```

---

# 💰 KOMMISSIYA HISOBLASH TIZIMI

Bu qismi finansial mantiq. Platform komissiya olishi yoki olmayotganligida asosiy rol o'ynaydi.

## Komissiya Sozlamalari (Config)

```python
# config.py
PLATFORM_COMMISSION_ENABLED = False  # Hozircha OFF
PLATFORM_COMMISSION_PERCENT = 5.0    # 5% platform komissiyasi
MIN_COMMISSION_AMOUNT = 1000.0       # Minimal sum (UZS)
```

## CommissionService Logic

### `calculate_commission(order_amount)`

```python
def calculate_commission(order_amount: float):
    """Komissiya hisoblash"""
    
    if not PLATFORM_COMMISSION_ENABLED:
        # Komissiya OFF bo'lsa, hamma pul master'ga ketadi
        return {
            'commission_amount': 0.0,
            'master_amount': order_amount,
            'commission_percent': 0.0
        }
    
    # Komissiya ON bo'lsa
    commission_percent = PLATFORM_COMMISSION_PERCENT
    commission_amount = (order_amount * commission_percent) / 100.0
    
    # Minimal komissiya tekshirish
    if commission_amount < MIN_COMMISSION_AMOUNT:
        commission_amount = MIN_COMMISSION_AMOUNT
    
    # Master'ga qolgan pul
    master_amount = order_amount - commission_amount
    
    return {
        'commission_amount': round(commission_amount, 2),
        'master_amount': round(master_amount, 2),
        'commission_percent': commission_percent
    }
```

## Komissiya Hisoblash Misollari

### Misol 1: Komissiya OFF (Hozirgi)

```
Order: 500,000 so'm
Komissiya: DISABLED → 0%

Master oladi: 500,000
Platform oladi: 0
```

### Misol 2: Komissiya ON (Kelajak)

```
Order: 500,000 so'm
Komissiya: 5%

Hisoblash:
commission = 500,000 × 5% = 25,000
master_amount = 500,000 - 25,000 = 475,000

Master oladi: 475,000 ✅
Platform oladi: 25,000 ✅
```

### Misol 3: Minimal Komissiya

```
Order: 50,000 so'm
Komissiya: 5% = 2,500, lekin MIN = 1,000

Hisoblash:
nominal_commission = 50,000 × 5% = 2,500 > 1,000 ✅

Master oladi: 47,500 ✅
Platform oladi: 2,500 ✅
```

### Misol 4: Juda Kichik Order

```
Order: 20,000 so'm
Komissiya: 5% = 1,000, MIN = 1,000

Hisoblash:
nominal_commission = 20,000 × 5% = 1,000 = MIN ✅

Master oladi: 19,000 ✅
Platform oladi: 1,000 ✅
```

## Komissiya Yangilash (Future)

Kelajakda admin settings'dan komissiya foizini o'zgartira oladi:

```python
# /admin/settings PUT
{
  "PLATFORM_COMMISSION_ENABLED": true,
  "PLATFORM_COMMISSION_PERCENT": 7.5,  # 5% dan 7.5% ga
  "MIN_COMMISSION_AMOUNT": 2000.0
}
```

---

# 🏪 XIZMATLAR VA KATEGORIYALAR TIZIMI

Xizmatlar ilovaning "mahsulotlari". Master qaysi xizmatlarni taklif qilaydi, client qaysi xizmatni uchun buyurtma qiladi.

## Kategoriya Tuzilmasi

### Seed Data (Dastlabki Ma'lumotlar)

`seed_data.py` file'da dastlabki kategoriyalar va service type'lar yaratiladi:

```python
def seed_categories_and_services(db):
    """Dastlabki kategoriyalar va service type'larni yaratish"""
    
    # 1. Main Categories
    categories = [
        Category(name_uz="🏠 Uy ta'mirlash", icon="🏠"),
        Category(name_uz="💼 Texnika xizmatlar", icon="💼"),
        Category(name_uz="👶 Farzand ta'rbiyasi", icon="👶"),
        # ...
    ]
    db.add_all(categories)
    db.commit()
    
    # 2. Service Types (har kategoriya uchun)
    service_types = [
        ServiceType(
            category_id=cat_id_1,  # Uy ta'mirlash
            name_uz="Quvur o'rnatish",
            name_en="Pipe installation",
            is_default=True,
            created_by="system"
        ),
        ServiceType(
            category_id=cat_id_1,
            name_uz="Vannaxona ta'mirlash",
            name_en="Bathroom repair",
            is_default=True,
            created_by="system"
        ),
        # ...
    ]
    db.add_all(service_types)
    db.commit()
```

## Master Xizmatlarini Qo'shish (Ikki Yo'l)

### 1️⃣ Dastlabki Xizmatlardan Tanlash

Master dastlabki (system) xizmatlardan tanlaydi:

```
GET /categories → Barcha kategoriyalar
GET /categories/{id}/service-types → Kategoriya ichidagi xizmatlar

Master tanlaydi:
✅ Uy ta'mirlash → Quvur o'rnatish
✅ Uy ta'mirlash → Vannaxona ta'mirlash

PUT /master/services-update
{
  "services": [
    {"service_type_id": 5, "custom_price": 50000},
    {"service_type_id": 10, "custom_price": 75000}
  ]
}
```

### 2️⃣ Custom (O'z) Xizmatni Qo'shish

Agar master yangi xizmat taklif qilmoqchi bo'lsa (system'da yo'q):

```
POST /master/request-service
{
  "category_id": 1,
  "service_name": "Gaz bo'rusiligini o'rnatish",
  "description": "Professional gaz bo'rutaxi o'rnatish"
}

Status: PENDING (admin tekshiri kutilmoqda)
↓
Admin qarama-qarshi qiladi (APPROVED/REJECTED)
↓
APPROVED bo'lsa → Yangi ServiceType yaratiladi
↓
Master bu xizmati tanlai oladi
```

## Search va Filter

### Kategoriya bo'yicha qidirish

```
GET /search/services?category_id=1
→ Uy ta'mirlash kategoriyasidagi xizmatlar
→ Har bir xizmat uchun master info
```

### Narxi bo'yicha filter

```
GET /search/services?
    category_id=1&
    min_price=30000&
    max_price=100000&
    sort=rating

→ Narxi 30k-100k orasidagi xizmatlar
→ Rating'i yuqori bo'lganlar birinchi
```

### Master bo'yicha qidirish

```
GET /search/masters?
    name=Ali&
    trust_level=pro&
    min_rating=4.5
```

---

# 💬 CHAT VA XABARLAR TIZIMI

Chat har doim order ichida bo'ladi. Direct message yo'q.

## Message Model

```python
class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, FK)  # Qaysi buyurtma uchun
    sender_id = Column(Integer, FK)  # Kim yubordi
    message = Column(Text)            # Xabar mazmuni
    read = Column(Boolean)            # O'qildi yo'q?
    created_at = Column(DateTime)
```

## Chat API

### Message yuborish

```
POST /chat/{order_id}/send
{
  "message": "Usta qachon kelib qolasiz?"
}
```

**Business Logic:**
```python
def send_message(db, current_user, order_id, message_text):
    # 1. Order mavjud va user shu order'da bo'lganini tekshira
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise ValueError("Buyurtma topilmadi!")
    
    if current_user.id not in [order.client_id, order.master_id]:
        raise ValueError("Siz bu order'da ishtirok etmaysiz!")
    
    # 2. Message yaratish
    msg = Message(
        order_id=order_id,
        sender_id=current_user.id,
        message=message_text,
        read=False
    )
    db.add(msg)
    db.commit()
    
    # 3. Notification ikkinchi tarafga
    if current_user.id == order.client_id:
        recipient_id = order.master_id
    else:
        recipient_id = order.client_id
    
    create_notification(
        user_id=recipient_id,
        title="Yangi xabar!",
        type="message",
        data={"order_id": order_id}
    )
```

### Chat historiysini olish

```
GET /chat/{order_id}?limit=50
→ Oxirgi 50 ta xabar
→ Eski tartibi bilan

[
  {
    "id": 1,
    "sender": {"id": 1, "name": "Ali"},
    "message": "Salom, qachon kelib qolasiz?",
    "read": true,
    "created_at": "2026-02-15T10:30:00"
  },
  {
    "id": 2,
    "sender": {"id": 5, "name": "Master Xasan"},
    "message": "Bugun soat 15:00 da kelib qolamn",
    "read": true,
    "created_at": "2026-02-15T10:35:00"
  }
]
```

### Chat unread status

```
PUT /chat/{order_id}/mark-as-read
```

---

# 👨‍💼 ADMIN PANEL TIZIMI

Admin panel'da administrator platform'ni boshqarad:

## Admin Features

### 1. Kategoriyalarni Boshqarish

```
GET /admin/categories → Barcha kategoriyalar
POST /admin/categories → Yangi kategoriya
PUT /admin/categories/{id} → O'zgartirish
DELETE /admin/categories/{id} → O'chirish
```

### 2. Service Type'larni Boshqarish

```
GET /admin/service-types
POST /admin/service-types → Yangi
PUT /admin/service-types/{id}
DELETE /admin/service-types/{id}
```

### 3. Service Request'larni Tekshirish

Master'lardan kelgan yangi xizmat so'rovlarini tekshira:

```
GET /admin/service-requests?status=pending

Har birini:
POST /admin/service-requests/{id}/approve
POST /admin/service-requests/{id}/reject
```

### 4. Master Verification

Master'ni tekshira va verify qilish:

```
GET /admin/masters?verified=false

PUT /admin/masters/{id}/verify
{
  "is_verified": true,
  "verification_documents": {
    "passport_url": "...",
    "selfie_url": "..."
  }
}
```

### 5. Platform Statistics

```
GET /admin/stats
{
  "total_users": 1250,
  "total_masters": 350,
  "total_orders": 5430,
  "total_earnings": 25000000,
  "commission_earned": 1250000,
  "active_orders": 125,
  "completed_orders": 5000
}
```

### 6. Complaints/Disputes

Future feature: User's o'rtasidagi munozaralar va shikayatlar.

```
GET /admin/disputes
POST /admin/disputes/{id}/resolve
```

---

# 📡 API ENDPOINTS RINGKASAN

## Authentication (`/api/auth`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| POST | `/auth/send-otp` | OTP yuborish |
| POST | `/auth/verify-otp` | OTP tekshirish va login/register |
| POST | `/auth/refresh` | Token yangilash |

## User (`/api/user`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| GET | `/user/profile` | Mening profil ma'lumotlarim |
| PUT | `/user/profile` | Profil yangilash |
| GET | `/user/profile/{id}` | Boshqa user profili |
| GET | `/user/ratings` | Mening ratinglarim |
| GET | `/user/cities` | Shaharlar ro'yxati |

## Services (`/api/services`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| GET | `/services` | Barcha xizmatlar |
| GET | `/services/{id}` | Xizmat detalları |
| GET | `/categories` | Kategoriyalar |
| GET | `/categories/{id}/services` | Kategoriya xizmatlari |
| POST | `/services` | Yangi xizmat qo'shish (master) |
| PUT | `/services/{id}` | Xizmat o'zgartirish (master) |
| DELETE | `/services/{id}` | Xizmat o'chirish (master) |

## Orders (`/api/orders`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| POST | `/orders` | Yangi buyurtma (client) |
| GET | `/orders/my-orders` | Mening buyurtmalarim |
| GET | `/orders/{id}` | Buyurtma detalları |
| PUT | `/orders/{id}/status` | Status yangilash |
| POST | `/orders/{id}/complete` | Buyurtmani tugallash |
| POST | `/orders/{id}/cancel` | Buyurtmani bekor qilish |
| POST | `/orders/{id}/rate` | Rating berish |

## Master (`/api/master`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| GET | `/master/profile` | Master profil |
| PUT | `/master/profile` | Profil yangilash |
| PUT | `/master/categories` | Master kategoriyalari |
| PUT | `/master/services` | Master xizmatlari |
| POST | `/master/request-service` | Yangi xizmat so'rovi |
| GET | `/master/dashboard` | Dashboard statistics |
| GET | `/master/earnings` | Daromadlar |
| PUT | `/master/availability` | Mavjudlik holati |

## Chat (`/api/chat`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| GET | `/chat/{order_id}` | Chat message'lari |
| POST | `/chat/{order_id}/send` | Message yuborish |
| PUT | `/chat/{order_id}/mark-read` | O'qilgan deb belgilash |

## Search (`/api/search`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| GET | `/search/services` | Xizmatlarni qidirish (filter, sort) |
| GET | `/search/masters` | Master'larni qidirish |

## Notifications (`/api/notifications`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| GET | `/notifications` | Mening bildirishnomalarim |
| PUT | `/notifications/{id}/read` | Bildirishnomani o'qilgan qilish |
| DELETE | `/notifications/{id}` | O'chirish |

## Admin (`/api/admin`)

| Method | Endpoint | Maqsadi |
|--------|----------|--------|
| GET | `/admin/categories` | Kategoriyalar |
| POST | `/admin/categories` | Yangi kategoriya |
| GET | `/admin/service-types` | Service types |
| GET | `/admin/service-requests` | Master so'rovlari |
| POST | `/admin/service-requests/{id}/approve` | So'rov tasdiqlash |
| POST | `/admin/service-requests/{id}/reject` | So'rov rad etish |
| GET | `/admin/masters` | Master ro'yxati |
| PUT | `/admin/masters/{id}/verify` | Master tekshirish |
| GET | `/admin/stats` | Platform statistikasi |

---

# 🔧 TEXNIK DETALLAR

## Environment Sozlamalari (.env)

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/sayyor_db

# JWT Secret (Secure generate qiling!)
SECRET_KEY=your-super-secret-key-change-in-production

# Token Expiry
ACCESS_TOKEN_EXPIRE_DAYS=30
REFRESH_TOKEN_EXPIRE_DAYS=60
OTP_EXPIRY_MINUTES=5

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS
CORS_ORIGINS=["*"]
CORS_ALLOW_CREDENTIALS=true

# Platform Commission (Future)
PLATFORM_COMMISSION_ENABLED=False
PLATFORM_COMMISSION_PERCENT=5.0
MIN_COMMISSION_AMOUNT=1000.0

# Telegram Bot (OTP uchun)
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
TELEGRAM_ENABLED=true

# Admin Panel
ADMIN_SECRET=change-me
```

## Database Connection Qadamlari

```python
# app/database.py

# 1. Engine yaratish
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite uchun
)

# 2. Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# 3. Base model
Base = declarative_base()

# 4. Dependency (har API call'da yangi session)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## Error Handling

```python
# Global error handler (main.py)
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Serverda xatolik!",
            "error": str(exc) if DEBUG else None
        }
    )

# Specific exceptions
HTTPException(
    status_code=404,
    detail="Topilmadi!"
)

HTTPException(
    status_code=403,
    detail="Ruxsat yo'q!"
)
```

---

# 📊 BUSINESS LOGIC SUMMARY

## Alohida Qismlarning Ish Qadamlari

### 1. Login/Register Flow
```
Client /send-otp
  ↓
Server: OTP yarata, Telegram'ga yuboradi (yoki console)
  ↓
Client /verify-otp + code
  ↓
Server: User yarata (yo'q bo'lsa), JWT token qaytaradi
  ↓
Client: Token'ni header'da saqlaydi, barcha request'larda yuboradi
```

### 2. Xizmat Taklif Etish (Master)
```
Master /master/profile
  ↓
Kategoriya tanla: /master/categories-update
  ↓
Xizmat turi tanla: /master/services-update
  ↓
(optional) Yangi xizmat: /master/request-service → Admin tekshiradi
  ↓
Master'ning profili tayyar! Search'da ko'rinadi
```

### 3. Buyurtma Qilish (Client)
```
Client /search/services (kategor, narx bo'yicha filter)
  ↓
Xizmat va master tanlaydi
  ↓
/orders POST (service_id, schedule_date, address)
  ↓
Order yaratiladi (pending status)
  ↓
Master notification oladi "Yangi buyurtma!"
```

### 4. Buyurtma Tetiklemesi (Master)
```
Master /orders/my-orders (o'zining pending buyurtmalarini ko'radi)
  ↓
/orders/{id}/accept PUT (status: pending → accepted)
  ↓
Client notification: "Usta qabul qildi!"
  ↓
/orders/{id}/start PUT (status: accepted → in_progress)
  ↓
Chat orqali muloqot: /chat/{id}/send
  ↓
Ish tugallandi: /orders/{id}/complete PUT
  ↓
🎯 KOMISSIYA HISOBLASH! ⭐
   - Earning yaratiladi (master daromadi)
   - PlatformEarning yaratiladi (platform komissiyasi)
  ↓
Rating: /orders/{id}/rate (client va master o'zaro baholaydi)
  ↓
Master trust_score yangilandi
```

### 5. Komissiya Va Earnings
```
Order: 500,000 so'm
  ↓
Complete: Komissiya = 500k × 5% = 25,000
  ↓
Earning: amount = 500k - 25k = 475,000
  ↓
PlatformEarning: amount = 25,000
  ↓
Master: +475,000 daromad +1 completed_order
```

---

# 🎯 MUHIM BAYONOTLAR

1. **Dual Role System**: Har bir user ham client ham master bo'lishi mumkin
2. **Komissiya OFF**: Hozircha `PLATFORM_COMMISSION_ENABLED=False`, kelajakda ON qilinadi
3. **Rating Ikki Yo'naliş**: Client master'ni baholaydi, master client'ni baholaydi
4. **Trust System**: Master'ni o'zini baholayish tizimi (new → pro)
5. **OTP 5 minut**: Security uchun qisqa mudda
6. **JWT Tokens**: 30 kun (access), 60 kun (refresh)
7. **Order Lifecycle**: pending → accepted → in_progress → completed
8. **Service Request**: Master yangi xizmat so'raydi, admin tasdiqlaydi

---

# 📝 XULOSA

Sayyor Backend bu qo'liqda, ishonchli, va masshtablanuvchi xizmat bozori platformasi. 

**Asosiy Komponentlar:**
- ✅ Autentifikatsiya (OTP + JWT)
- ✅ Buyurtma Tizimi (CRUDL)
- ✅ Master Profil Sistema (kategoriya, service, verification)
- ✅ Reytinq va Baholanish (ikki yo'n)
- ✅ Komissiya Hisoblash (future-ready)
- ✅ Chat (Order-level)
- ✅ Notifications
- ✅ Admin Panel
- ✅ Search va Filter

**Technology Stack:**
- FastAPI + SQLAlchemy + PostgreSQL
- JWT Authentication
- Pydantic Validation
- Python Telegram Bot

Bu hujjat ilovani oxirigacha tushunish uchun yetarli bo'lsa gerepti,  har bir qismi batafsil tushuntirilgan!

---

# 📞 Qo'shimcha Savollar?

Agar qandaydir qism noaniq bo'lsa yoki chuqurlashtirilishi kerak bo'lsa, shunga amal qiling:
1. Relevant router file'ni o'qing
2. Service logic'ni o'qing
3. Database model'ni ko'ring
4. API endpoint'ini test qiling

Omad! 🚀

