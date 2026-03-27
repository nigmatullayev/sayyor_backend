import psycopg2

try:
    conn = psycopg2.connect("postgresql://postgres:Ahmadjon27_@localhost:5432/sayyor")
    cur = conn.cursor()
    
    print("Checking for 'device_token' column in users table...")
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='users' AND column_name='device_token'")
    if not cur.fetchone():
        print("Adding 'device_token' column...")
        cur.execute("ALTER TABLE users ADD COLUMN device_token VARCHAR(255)")
        conn.commit()
        print("Column added successfully.")
    else:
        print("Column already exists.")
            
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")
