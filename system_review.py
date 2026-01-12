"""
System Review Script - Check all database tables and structure
"""
import sqlite3

def review_system():
    conn = sqlite3.connect('heo.db')
    cur = conn.cursor()
    
    print("="*70)
    print("🔍 SYSTEM REVIEW - Database Structure Check")
    print("="*70)
    
    # 1. Check users table and roles
    print("\n1️⃣ USERS TABLE:")
    print("-" * 70)
    cur.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cur.fetchall()]
    print(f"   Columns: {', '.join(columns)}")
    
    cur.execute("SELECT username, role, full_name FROM users")
    users = cur.fetchall()
    print(f"   Users count: {len(users)}")
    for user in users:
        print(f"   - {user[0]} ({user[1]}) - {user[2] or 'N/A'}")
    
    # 2. Check invoices table
    print("\n2️⃣ INVOICES TABLE:")
    print("-" * 70)
    cur.execute("PRAGMA table_info(invoices)")
    columns = [row[1] for row in cur.fetchall()]
    print(f"   Columns: {', '.join(columns)}")
    has_agent_id = 'agent_id' in columns
    has_created_by = 'created_by' in columns
    print(f"   ✓ has agent_id: {has_agent_id}")
    print(f"   ✓ has created_by: {has_created_by}")
    
    cur.execute("SELECT COUNT(*) FROM invoices")
    count = cur.fetchone()[0]
    print(f"   Invoices count: {count}")
    
    # 3. Check quotations table
    print("\n3️⃣ QUOTATIONS TABLE:")
    print("-" * 70)
    try:
        cur.execute("PRAGMA table_info(quotations)")
        columns = [row[1] for row in cur.fetchall()]
        if columns:
            print(f"   Columns: {', '.join(columns)}")
            cur.execute("SELECT COUNT(*) FROM quotations")
            count = cur.fetchone()[0]
            print(f"   Quotations count: {count}")
        else:
            print("   ⚠️ Table exists but has no columns")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 4. Check clients table
    print("\n4️⃣ CLIENTS TABLE:")
    print("-" * 70)
    cur.execute("PRAGMA table_info(clients)")
    columns = [row[1] for row in cur.fetchall()]
    print(f"   Columns: {', '.join(columns)}")
    has_is_active = 'is_active' in columns
    print(f"   ✓ has is_active: {has_is_active}")
    
    cur.execute("SELECT COUNT(*) FROM clients")
    count = cur.fetchone()[0]
    print(f"   Clients count: {count}")
    
    # 5. Check products table
    print("\n5️⃣ PRODUCTS TABLE:")
    print("-" * 70)
    cur.execute("PRAGMA table_info(products)")
    columns = [row[1] for row in cur.fetchall()]
    has_is_active = 'is_active' in columns
    print(f"   ✓ has is_active: {has_is_active}")
    
    cur.execute("SELECT COUNT(*) FROM products WHERE is_active = 1")
    count = cur.fetchone()[0]
    print(f"   Active products count: {count}")
    
    # 6. Check purchase_orders table
    print("\n6️⃣ PURCHASE_ORDERS TABLE:")
    print("-" * 70)
    try:
        cur.execute("PRAGMA table_info(purchase_orders)")
        columns = [row[1] for row in cur.fetchall()]
        if columns:
            print(f"   Columns: {', '.join(columns)}")
            cur.execute("SELECT COUNT(*) FROM purchase_orders")
            count = cur.fetchone()[0]
            print(f"   Purchase orders count: {count}")
        else:
            print("   ⚠️ Table exists but has no columns")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 7. Role distribution
    print("\n7️⃣ ROLE DISTRIBUTION:")
    print("-" * 70)
    cur.execute("""
        SELECT role, COUNT(*) as count 
        FROM users 
        WHERE role IS NOT NULL
        GROUP BY role
    """)
    roles = cur.fetchall()
    for role, count in roles:
        print(f"   {role}: {count} users")
    
    # 8. Check permissions structure
    print("\n8️⃣ PERMISSION CHECKS:")
    print("-" * 70)
    
    roles_to_check = ['admin', 'manager', 'sales_agent', 'purchase_agent', 'warehouse_manager']
    for role in roles_to_check:
        cur.execute("SELECT COUNT(*) FROM users WHERE role = ?", (role,))
        count = cur.fetchone()[0]
        status = "✅" if count > 0 else "⚠️"
        print(f"   {status} {role}: {count} users")
    
    print("\n" + "="*70)
    print("✅ SYSTEM REVIEW COMPLETE")
    print("="*70)
    
    conn.close()

if __name__ == "__main__":
    try:
        review_system()
    except Exception as e:
        print(f"\n❌ Error during review: {e}")
        import traceback
        traceback.print_exc()
