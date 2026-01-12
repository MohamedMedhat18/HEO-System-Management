"""
Database Migration Script: Add Roles & Permissions System
- Adds role column to users table
- Adds status, valid_until, converted_invoice_id to quotations table
- Sets default roles for existing users
"""

import sqlite3
from datetime import datetime, timedelta

def migrate_database():
    conn = sqlite3.connect('heo.db')
    cur = conn.cursor()
    
    print("🚀 Starting database migration for Roles & Permissions System...\n")
    
    # 1. Add role column to users table
    try:
        print("1️⃣ Adding 'role' column to users table...")
        cur.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'sales_agent'")
        print("   ✅ Column added successfully")
    except sqlite3.OperationalError as e:
        if "duplicate column" in str(e).lower():
            print("   ⚠️  Column 'role' already exists, skipping...")
        else:
            raise e
    
    # 2. Set first user as admin (usually the system creator)
    try:
        print("\n2️⃣ Setting first user as Admin...")
        cur.execute("UPDATE users SET role = 'admin' WHERE id = (SELECT MIN(id) FROM users)")
        print("   ✅ First user set as Admin")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 3. Create quotations table (NEW)
    print("\n3️⃣ Creating quotations table...")
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS quotations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quotation_number TEXT UNIQUE NOT NULL,
                client_id INTEGER NOT NULL,
                client_name TEXT NOT NULL,
                client_phone TEXT,
                client_address TEXT,
                items_json TEXT NOT NULL,
                subtotal REAL NOT NULL,
                discount REAL DEFAULT 0,
                tax REAL DEFAULT 0,
                total REAL NOT NULL,
                currency TEXT DEFAULT 'USD',
                status TEXT DEFAULT 'DRAFT',
                valid_until DATE,
                converted_invoice_id INTEGER,
                notes TEXT,
                created_by TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (client_id) REFERENCES clients(id),
                FOREIGN KEY (converted_invoice_id) REFERENCES invoices(id)
            )
        """)
        print("   ✅ Quotations table created successfully")
    except Exception as e:
        print(f"   ⚠️  Quotations table already exists or error: {e}")
    
    # 4. Add full_name column to users if missing
    print("\n4️⃣ Checking users table columns...")
    cur.execute("PRAGMA table_info(users)")
    user_columns = {row[1] for row in cur.fetchall()}
    
    if "full_name" not in user_columns:
        try:
            print("   - Adding 'full_name' column to users...")
            cur.execute("ALTER TABLE users ADD COLUMN full_name TEXT")
            print("     ✅ Full_name column added")
        except Exception as e:
            print(f"     ❌ Error: {e}")
    
    # 5. Show current users and their roles
    print("\n5️⃣ Current Users and Roles:")
    cur.execute("SELECT id, username, full_name, role FROM users")
    users = cur.fetchall()
    
    print("\n   ID | Username        | Full Name              | Role")
    print("   " + "-" * 70)
    for user in users:
        role = user[3] if user[3] else 'sales_agent'
        full_name = user[2] if user[2] else 'N/A'
        print(f"   {user[0]:<3} | {user[1]:<15} | {full_name:<22} | {role}")
    
    # Commit changes
    conn.commit()
    
    print("\n" + "="*70)
    print("✅ Migration completed successfully!")
    print("="*70)
    
    print("\n📋 Summary:")
    print("   - Users table: 'role' column added")
    print("   - Quotations table: Created with status workflow support")
    print(f"   - {len(users)} users found in database")
    
    print("\n🎯 Available Roles:")
    print("   - admin: Full system access")
    print("   - manager: Manage users and view all data")
    print("   - sales_agent: Own quotations/invoices only")
    print("   - purchase_agent: Purchase orders only")
    print("   - warehouse_manager: Manage products inventory")
    
    print("\n💡 Next Steps:")
    print("   1. Go to User Management page")
    print("   2. Assign appropriate roles to each user")
    print("   3. Test role-based access controls")
    
    conn.close()

if __name__ == "__main__":
    try:
        migrate_database()
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
