"""Check invoices table structure"""
import sqlite3

conn = sqlite3.connect('heo.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("📋 Invoices table columns:")
print("-" * 50)

cur.execute("PRAGMA table_info(invoices)")
columns = cur.fetchall()

for col in columns:
    print(f"  {col[1]:<25} {col[2]:<15} {'NOT NULL' if col[3] else ''}")

print("\n" + "="*50)
print(f"Total columns: {len(columns)}")

conn.close()
