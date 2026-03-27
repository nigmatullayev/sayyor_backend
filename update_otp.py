import psycopg2
import datetime

try:
    conn = psycopg2.connect("postgresql://postgres:Ahmadjon27_@localhost:5432/sayyor")
    cur = conn.cursor()
    
    phone = '+998330022234'
    code = '331411'
    
    # Check before
    cur.execute("SELECT expires_at, verified FROM otp_codes WHERE phone = %s AND code = %s", (phone, code))
    print(f"Before: {cur.fetchone()}")
    
    # Update
    cur.execute("UPDATE otp_codes SET expires_at = NOW() + INTERVAL '1 hour', verified = false WHERE phone = %s AND code = %s", (phone, code))
    conn.commit()
    print("✅ OTP updated successfully to be valid for 1 hour from now.")
    
    # Check after
    cur.execute("SELECT expires_at, verified FROM otp_codes WHERE phone = %s AND code = %s", (phone, code))
    print(f"After: {cur.fetchone()}")
            
    conn.close()
except Exception as e:
    print(f"❌ Error: {e}")
