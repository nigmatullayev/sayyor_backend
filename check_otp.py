import psycopg2
import datetime

try:
    conn = psycopg2.connect("postgresql://postgres:Ahmadjon27_@localhost:5432/sayyor")
    cur = conn.cursor()
    
    phone = '+998330022234'
    print(f"Checking OTPs for {phone}...")
    
    cur.execute("SELECT id, code, created_at, expires_at, verified FROM otp_codes WHERE phone = %s ORDER BY created_at DESC LIMIT 5", (phone,))
    rows = cur.fetchall()
    
    if not rows:
        print("❌ No OTPs found for this phone.")
    else:
        print(f"Found {len(rows)} OTPs:")
        for row in rows:
            otp_id, code, created_at, expires_at, verified = row
            now = datetime.datetime.utcnow()
            valid = "VALID" if expires_at > now and not verified else "INVALID"
            print(f"  OTP: {code} | Created: {created_at} | Expires: {expires_at} | Verified: {verified} | Status: {valid}")
            
    conn.close()
except Exception as e:
    print(f"❌ Error: {e}")
