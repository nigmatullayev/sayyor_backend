"""
Database Migration: Location Feature
=====================================

Bu script database'ga location ustunlarini qo'shadi

DIQQAT: Bu script faqat YANGI loyiha uchun!
Agar database'da allaqachon ma'lumotlar bo'lsa, boshqacha migration kerak!
"""

from sqlalchemy import create_engine, text
from app.config import settings

def run_migration():
    """Location ustunlarini qo'shish"""
    
    engine = create_engine(settings.DATABASE_URL)
    
    print("🔄 Migration boshlanmoqda...")
    
    with engine.connect() as conn:
        try:
            # 1. Users jadvaliga location ustunlari
            print("📍 Users jadvaliga location ustunlari qo'shilmoqda...")
            conn.execute(text("""
                ALTER TABLE users ADD COLUMN city VARCHAR(100);
            """))
            conn.execute(text("""
                ALTER TABLE users ADD COLUMN region VARCHAR(100);
            """))
            conn.execute(text("""
                ALTER TABLE users ADD COLUMN latitude FLOAT;
            """))
            conn.execute(text("""
                ALTER TABLE users ADD COLUMN longitude FLOAT;
            """))
            conn.commit()
            print("✅ Users jadvali yangilandi")
            
            # 2. Services jadvaliga location ustunlari
            print("📍 Services jadvaliga location ustunlari qo'shilmoqda...")
            conn.execute(text("""
                ALTER TABLE services ADD COLUMN city VARCHAR(100);
            """))
            conn.execute(text("""
                ALTER TABLE services ADD COLUMN service_radius_km INTEGER DEFAULT 10;
            """))
            conn.commit()
            print("✅ Services jadvali yangilandi")
            
            # 3. Orders jadvaliga location ustunlari
            print("📍 Orders jadvaliga location ustunlari qo'shilmoqda...")
            conn.execute(text("""
                ALTER TABLE orders ADD COLUMN client_city VARCHAR(100);
            """))
            conn.execute(text("""
                ALTER TABLE orders ADD COLUMN client_latitude FLOAT;
            """))
            conn.execute(text("""
                ALTER TABLE orders ADD COLUMN client_longitude FLOAT;
            """))
            conn.commit()
            print("✅ Orders jadvali yangilandi")
            
            # 4. Index qo'shish (tezlikni oshirish uchun)
            print("📍 Index'lar qo'shilmoqda...")
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_users_city ON users(city);
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_services_city ON services(city);
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_orders_client_city ON orders(client_city);
            """))
            conn.commit()
            print("✅ Index'lar yaratildi")
            
            print("\n✅ Migration muvaffaqiyatli yakunlandi!")
            print("\n📌 Keyingi qadamlar:")
            print("   1. app/database.py ni yangilang (model'larga ustunlar qo'shing)")
            print("   2. app/schemas.py ni yangilang (validation qo'shing)")
            print("   3. API endpoint'larni yangilang")
            
        except Exception as e:
            print(f"\n❌ Xatolik: {e}")
            print("\nÉslatma: Agar database allaqachon location ustunlariga ega bo'lsa,")
            print("bu xato normal hisoblanadi. Database'ni tekshiring:")
            print("  sqlite3 sayyor.db")
            print("  .schema users")
            conn.rollback()

if __name__ == "__main__":
    print("""
    ⚠️  DIQQAT: Migration Boshlash Oldidan!
    =====================================
    
    1. Database backup qiling:
       Windows: copy sayyor.db sayyor_backup.db
       Linux/Mac: cp sayyor.db sayyor_backup.db
    
    2. Migration'ni ishga tushiring:
       python add_location_migration.py
    
    3. Agar xato bo'lsa, backup'dan tiklay olasiz
    
    Davom ettirishni xohlaysizmi? (Enter tugmasini bosing)
    """)
    
    input()  # Foydalanuvchi Enter bosguncha kutadi
    
    run_migration()
