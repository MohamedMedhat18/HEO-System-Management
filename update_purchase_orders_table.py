"""
Update purchase_orders table - Remove selling price and profit fields
"""
import sqlite3

conn = sqlite3.connect('heo.db')
cur = conn.cursor()

print("=" * 60)
print("Updating Purchase Orders Table Structure")
print("=" * 60)

# Create new table without selling_price, profit fields, client_name
cur.execute("""
    CREATE TABLE IF NOT EXISTS purchase_orders_new (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        purchase_date TEXT NOT NULL,
        seller_name TEXT NOT NULL,
        seller_phone TEXT,
        seller_address TEXT,
        product_name TEXT NOT NULL,
        quantity REAL NOT NULL,
        purchase_price REAL NOT NULL,
        notes TEXT,
        created_by TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
""")

# Copy existing data (only purchase-related fields)
try:
    cur.execute("""
        INSERT INTO purchase_orders_new 
        (id, purchase_date, seller_name, seller_phone, seller_address, 
         product_name, quantity, purchase_price, notes, created_by, created_at)
        SELECT id, purchase_date, seller_name, seller_phone, seller_address,
               product_name, quantity, purchase_price, notes, created_by, created_at
        FROM purchase_orders
    """)
    print(f"✓ Copied {cur.rowcount} existing records")
except:
    print("⚠️ No existing data to copy (table might be empty)")

# Drop old table
cur.execute("DROP TABLE IF EXISTS purchase_orders")

# Rename new table
cur.execute("ALTER TABLE purchase_orders_new RENAME TO purchase_orders")

conn.commit()
conn.close()

print("\n✅ Table updated successfully!")
print("\nRemoved fields:")
print("  ❌ selling_price")
print("  ❌ profit_amount")
print("  ❌ profit_margin")
print("  ❌ client_name")
print("\nRemaining fields:")
print("  ✅ purchase_date")
print("  ✅ seller_name, seller_phone, seller_address")
print("  ✅ product_name, quantity, purchase_price")
print("  ✅ notes, created_by, created_at")

print("\n" + "=" * 60)
