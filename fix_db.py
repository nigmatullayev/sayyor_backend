from sqlalchemy import create_engine, text, inspect
import os

DATABASE_URL = "sqlite:///./sayyor.db"

def run_db_fix():
    print("🔄 Database to'liq tekshirilmoqda...")
    
    if not os.path.exists("./sayyor.db"):
        print("❌ sayyor.db topilmadi!")
        return

    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        inspector = inspect(engine)
        
        # 1. USERS jadvalini tekshirish
        columns = [c['name'] for c in inspector.get_columns('users')]
        user_checks = [
            ("is_client", "BOOLEAN DEFAULT 1"),
            ("is_master", "BOOLEAN DEFAULT 0"),
            ("profile_photo", "VARCHAR(255)"),
            ("telegram_id", "VARCHAR(50)"),
            ("latitude", "FLOAT"),
            ("longitude", "FLOAT"),
            ("city", "VARCHAR(100)"),
            ("district", "VARCHAR(100)"),
            ("address", "TEXT"),
            ("client_rating", "NUMERIC(3, 2) DEFAULT 0.0"),
            ("client_total_ratings", "INTEGER DEFAULT 0"),
            ("master_rating", "NUMERIC(3, 2) DEFAULT 0.0"),
            ("master_total_ratings", "INTEGER DEFAULT 0"),
            ("verified", "BOOLEAN DEFAULT 0"),
            ("available", "BOOLEAN DEFAULT 1"),
        ]
        
        for col_name, col_type in user_checks:
            if col_name not in columns:
                print(f"➕ Users: {col_name} qo'shilmoqda...")
                try:
                    conn.execute(text(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}"))
                except Exception as e:
                    print(f"❌ Xato: {e}")
        
        # 2. MASTER_PROFILES jadvalini tekshirish
        if 'master_profiles' in inspector.get_table_names():
            columns = [c['name'] for c in inspector.get_columns('master_profiles')]
            master_checks = [
                ("trust_level", "VARCHAR(20) DEFAULT 'new'"),
                ("trust_score", "INTEGER DEFAULT 0"),
                ("completed_orders", "INTEGER DEFAULT 0"),
                ("dispute_count", "INTEGER DEFAULT 0"),
                ("on_time_rate", "FLOAT DEFAULT 0.0"),
                ("is_verified", "BOOLEAN DEFAULT 0"),
            ]
            
            for col_name, col_type in master_checks:
                if col_name not in columns:
                    print(f"➕ MasterProfile: {col_name} qo'shilmoqda...")
                    try:
                        conn.execute(text(f"ALTER TABLE master_profiles ADD COLUMN {col_name} {col_type}"))
                    except Exception as e:
                        print(f"❌ Xato: {e}")
        else:
            print("⚠️ master_profiles jadvali mavjud emas, uvicorn uni yaratishi kerak.")

        # 3. SERVICES jadvalini tekshirish
        if 'services' in inspector.get_table_names():
            columns = [c['name'] for c in inspector.get_columns('services')]
            if 'category_id' not in columns:
                print(f"➕ Services: category_id qo'shilmoqda...")
                conn.execute(text(f"ALTER TABLE services ADD COLUMN category_id INTEGER REFERENCES categories(id)"))
            if 'service_type_id' not in columns:
                print(f"➕ Services: service_type_id qo'shilmoqda...")
                conn.execute(text(f"ALTER TABLE services ADD COLUMN service_type_id INTEGER REFERENCES service_types(id)"))
        
        # 4. SERVICE_REQUESTS jadvalini tekshirish
        if 'service_requests' in inspector.get_table_names():
            columns = [c['name'] for c in inspector.get_columns('service_requests')]
            if 'custom_category_name' not in columns:
                print(f"➕ ServiceRequest: custom_category_name qo'shilmoqda...")
                conn.execute(text(f"ALTER TABLE service_requests ADD COLUMN custom_category_name VARCHAR(100)"))

        # 4. MESSAGES jadvalini tekshirish
        if 'messages' in inspector.get_table_names():
            columns = [c['name'] for c in inspector.get_columns('messages')]
            message_checks = [
                ("type", "VARCHAR(20) DEFAULT 'text'"),
                ("data", "JSON"),
            ]
            
            for col_name, col_type in message_checks:
                if col_name not in columns:
                    print(f"➕ Messages: {col_name} qo'shilmoqda...")
                    try:
                        conn.execute(text(f"ALTER TABLE messages ADD COLUMN {col_name} {col_type}"))
                    except Exception as e:
                        print(f"❌ Xato: {e}")

        conn.commit()

    print("\n✅ Database barcha ustunlari moslashtirildi!")

if __name__ == "__main__":
    run_db_fix()
