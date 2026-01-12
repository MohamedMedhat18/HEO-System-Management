import sqlite3

conn = sqlite3.connect('heo.db')
cur = conn.cursor()

# Update notification type to ALL
cur.execute("UPDATE whatsapp_numbers SET notification_type = 'ALL' WHERE phone_number = '01069146905'")
conn.commit()
print(f"✓ Updated {cur.rowcount} row(s)")

# Show current numbers
cur.execute("SELECT name, phone_number, notification_type, is_active FROM whatsapp_numbers")
print("\nCurrent WhatsApp Numbers:")
for row in cur.fetchall():
    print(f"  - {row[0]}: {row[1]}")
    print(f"    Type: {row[2]}, Active: {row[3]}")

conn.close()
print("\n✓ Done!")
