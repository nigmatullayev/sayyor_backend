import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

try:
    conn = psycopg2.connect("postgresql://postgres:Ahmadjon27_@localhost:5432/sayyor")
    cur = conn.cursor()
    cur.execute("SELECT phone, telegram_id, name, is_client, is_master FROM users WHERE phone = '+998330022234'")
    rows = cur.fetchall()
    
    if not rows:
        print("❌ User not found in database.")
    else:
        for row in rows:
            print(f"✅ User found: Phone={row[0]}, TelegramID={row[1]}, Name={row[2]}, Client={row[3]}, Master={row[4]}")
            
    conn.close()
except Exception as e:
    print(f"❌ Error: {e}")
