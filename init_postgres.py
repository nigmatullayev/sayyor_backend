import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
from dotenv import load_dotenv

load_dotenv()

def create_postgres_db():
    print("🔄 PostgreSQL bazasi tekshirilmoqda...")
    
    # Postgresga ulanish (default postgres bazasiga)
    try:
        conn = psycopg2.connect(
            user="postgres",
            password="Ahmadjon27_",
            host="localhost",
            port="5432"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Baza bormi tekshirish
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'sayyor'")
        exists = cursor.fetchone()
        
        if not exists:
            print("➕ 'sayyor' bazasi yaratilmoqda...")
            cursor.execute('CREATE DATABASE sayyor')
            print("✅ Baza yaratildi!")
        else:
            print("ℹ️ 'sayyor' bazasi allaqachon mavjud.")
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"❌ Xatolik: {e}")

if __name__ == "__main__":
    create_postgres_db()
