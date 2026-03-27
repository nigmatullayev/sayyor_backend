import sqlite3
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

SQLITE_DB = "sayyor.db"
POSTGRES_DB = "sayyor"
POSTGRES_USER = "postgres"
POSTGRES_PASS = "Ahmadjon27_"
POSTGRES_HOST = "localhost"

def migrate_simple():
    print("🚀 SQLite -> PostgreSQL oddiy migratsiya boshlandi...")
    
    try:
        sl_conn = sqlite3.connect(SQLITE_DB)
        sl_cursor = sl_conn.cursor()
        
        pg_conn = psycopg2.connect(
            dbname=POSTGRES_DB,
            user=POSTGRES_USER,
            password=POSTGRES_PASS,
            host=POSTGRES_HOST
        )
        pg_cursor = pg_conn.cursor()
        
        tables = [
            'users', 'categories', 'service_types', 'master_profiles', 
            'master_categories', 'master_services', 'services', 
            'orders', 'ratings', 'messages', 'earnings', 
            'platform_earnings', 'notifications', 'otp_codes'
        ]
        
        for table in tables:
            print(f"📦 {table} ko'chirilmoqda...")
            
            # Get columns
            sl_cursor.execute(f"PRAGMA table_info({table})")
            columns = [c[1] for c in sl_cursor.fetchall()]
            if not columns:
                continue
                
            col_names = ", ".join(columns)
            placeholders = ", ".join(["%s"] * len(columns))
            
            # Fetch data
            sl_cursor.execute(f"SELECT {col_names} FROM {table}")
            rows = sl_cursor.fetchall()
            
            if rows:
                # Clear PG table
                pg_cursor.execute(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE")
                
                # Insert data
                insert_query = f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})"
                pg_cursor.executemany(insert_query, rows)
                print(f"✅ {table}: {len(rows)} qator ko'chirildi.")
            else:
                print(f"ℹ️ {table} bo'sh.")
                
        pg_conn.commit()
        print("🏁 Migratsiya muvaffaqiyatli tugadi!")
        
    except Exception as e:
        print(f"❌ Xatolik: {e}")
    finally:
        if sl_conn: sl_conn.close()
        if pg_conn: pg_conn.close()

if __name__ == "__main__":
    migrate_simple()
