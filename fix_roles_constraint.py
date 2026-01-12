"""
Fix users table CHECK constraint to support new roles
"""

import sqlite3

def fix_roles_constraint():
    print("🔧 Fixing users table CHECK constraint...")
    
    conn = sqlite3.connect('heo.db')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    # 1. Get existing users data
    print("\n1️⃣ Backing up existing users...")
    cur.execute("SELECT * FROM users")
    users_backup = [dict(row) for row in cur.fetchall()]
    print(f"   ✅ Backed up {len(users_backup)} users")
    
    # 2. Drop old table
    print("\n2️⃣ Dropping old users table...")
    cur.execute("DROP TABLE IF EXISTS users_old")
    cur.execute("ALTER TABLE users RENAME TO users_old")
    print("   ✅ Old table renamed to users_old")
    
    # 3. Create new table with updated constraint
    print("\n3️⃣ Creating new users table with updated roles...")
    cur.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN (
                'admin',
                'manager',
                'sales_agent',
                'purchase_agent',
                'warehouse_manager',
                'agent',
                'accountant',
                'viewer'
            )),
            full_name TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            last_login TEXT
        )
    """)
    print("   ✅ New table created with all roles")
    
    # 4. Restore data
    print("\n4️⃣ Restoring user data...")
    for user in users_backup:
        # Get columns that exist
        columns = []
        values = []
        
        if 'id' in user and user['id']:
            columns.append('id')
            values.append(user['id'])
        
        columns.extend(['username', 'password', 'role'])
        values.extend([user['username'], user['password'], user['role']])
        
        if 'full_name' in user and user['full_name']:
            columns.append('full_name')
            values.append(user['full_name'])
        
        if 'created_at' in user and user['created_at']:
            columns.append('created_at')
            values.append(user['created_at'])
        
        if 'last_login' in user and user['last_login']:
            columns.append('last_login')
            values.append(user['last_login'])
        
        placeholders = ','.join(['?' for _ in values])
        cols_str = ','.join(columns)
        
        cur.execute(f"INSERT INTO users ({cols_str}) VALUES ({placeholders})", values)
    
    print(f"   ✅ Restored {len(users_backup)} users")
    
    # 5. Drop old table
    print("\n5️⃣ Cleaning up...")
    cur.execute("DROP TABLE users_old")
    print("   ✅ Old table removed")
    
    # 6. Verify
    print("\n6️⃣ Verifying users...")
    cur.execute("SELECT id, username, role FROM users")
    users = cur.fetchall()
    
    print("\n   ID | Username        | Role")
    print("   " + "-" * 60)
    for user in users:
        print(f"   {user[0]:<3} | {user[1]:<15} | {user[2]}")
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*70)
    print("✅ Users table constraint fixed successfully!")
    print("="*70)
    print("\n💡 You can now create users with these roles:")
    print("   - admin")
    print("   - manager")
    print("   - sales_agent")
    print("   - purchase_agent")
    print("   - warehouse_manager")
    print("   - agent (legacy)")
    print("   - accountant (legacy)")
    print("   - viewer (legacy)")

if __name__ == "__main__":
    try:
        fix_roles_constraint()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
