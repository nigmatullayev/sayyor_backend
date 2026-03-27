import sqlite3
import psycopg2
from sqlalchemy import create_engine, MetaData, Table, select
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Bu script SQLite ma'lumotlarini Postgresga ko'chiradi
load_dotenv()

SQLITE_URL = "sqlite:///./sayyor.db"
POSTGRES_URL = os.getenv("DATABASE_URL")

def migrate_data():
    print("🚀 SQLite -> PostgreSQL migratsiya boshlandi...")
    
    sqlite_engine = create_engine(SQLITE_URL)
    postgres_engine = create_engine(POSTGRES_URL)
    
    # Postgresda jadvallarni yaratish (agar yo'q bo'lsa)
    from app.database import Base
    print("🛠️ Shartli jadvallar yaratilmoqda...")
    Base.metadata.create_all(bind=postgres_engine)
    
    metadata = MetaData()
    metadata.reflect(bind=sqlite_engine)
    
    # Jadvallar tartibi (Foreign keys hisobga olingan holda)
    tables = [
        'users', 'categories', 'service_types', 'master_profiles', 
        'master_categories', 'master_services', 'services', 
        'orders', 'ratings', 'messages', 'earnings', 
        'platform_earnings', 'notifications', 'otp_codes'
    ]
    
    for table_name in tables:
        if table_name not in metadata.tables:
            continue
            
        print(f"📦 {table_name} ko'chirilmoqda...")
        source_table = metadata.tables[table_name]
        
        with sqlite_engine.connect() as sqlite_conn:
            rows = sqlite_conn.execute(source_table.select()).fetchall()
            if not rows:
                print(f"ℹ️ {table_name} bo'sh.")
                continue
            
            with postgres_engine.connect() as pg_conn:
                # Malumotlarni o'chirish (tozalash)
                pg_conn.execute(Table(table_name, MetaData(), autoload_with=postgres_engine).delete())
                
                # Insert
                for row in rows:
                    data = dict(row._mapping)
                    pg_conn.execute(Table(table_name, MetaData(), autoload_with=postgres_engine).insert().values(**data))
                pg_conn.commit()
                print(f"✅ {table_name}: {len(rows)} qator ko'chirildi.")

    # Sequence larni yangilash (Postgres auto-increment uchun muhim)
    print("🔄 Sequence larni yangilash...")
    with postgres_engine.connect() as pg_conn:
        for table_name in tables:
            try:
                pg_conn.execute(f"SELECT setval(pg_get_serial_sequence('{table_name}', 'id'), (SELECT MAX(id) FROM {table_name}))")
            except:
                pass
        pg_conn.commit()

    print("🏁 Migratsiya muvaffaqiyatli tugadi!")

if __name__ == "__main__":
    migrate_data()
