import sqlite3

conn = sqlite3.connect('heo.db')
cur = conn.cursor()

# Check clients table structure
cur.execute('PRAGMA table_info(clients)')
columns = cur.fetchall()

print("Clients table columns:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

conn.close()
