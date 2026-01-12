
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path("heo.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection()
    cur = conn.cursor()

    # Products table - Enhanced for Medical Equipment & Supplies
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            sku TEXT,
            item_code TEXT UNIQUE,
            description TEXT,
            category TEXT DEFAULT 'General',
            origin TEXT DEFAULT 'Local',
            manufacturer TEXT,
            country_of_origin TEXT,
            unit TEXT DEFAULT 'pcs',
            unit_price REAL NOT NULL,
            quantity_in_stock REAL NOT NULL DEFAULT 0,
            min_stock_level REAL NOT NULL DEFAULT 100,
            qr_code TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            last_restocked_at TEXT
        )
        """
    )
    
    # Stock movement tracking table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS stock_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            movement_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            reference_type TEXT,
            reference_id INTEGER,
            notes TEXT,
            created_by INTEGER,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
        """
    )
    
    # Low stock notifications table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS stock_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            notification_type TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
        """
    )
    
    # Suppliers table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            company_name TEXT,
            contact_person TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            country TEXT,
            tax_id TEXT,
            payment_terms TEXT,
            rating INTEGER DEFAULT 0,
            notes TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        )
        """
    )
    
    # Purchase Orders table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_number TEXT UNIQUE NOT NULL,
            supplier_id INTEGER NOT NULL,
            supplier_name TEXT NOT NULL,
            order_date TEXT DEFAULT (datetime('now')),
            expected_delivery_date TEXT,
            actual_delivery_date TEXT,
            status TEXT DEFAULT 'Pending',
            items_json TEXT NOT NULL,
            subtotal REAL NOT NULL,
            tax REAL DEFAULT 0,
            shipping_cost REAL DEFAULT 0,
            total REAL NOT NULL,
            currency TEXT DEFAULT 'USD',
            payment_status TEXT DEFAULT 'Unpaid',
            notes TEXT,
            created_by INTEGER,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
        """
    )
    
    # WhatsApp notifications settings
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS whatsapp_numbers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT NOT NULL,
            name TEXT,
            notification_type TEXT DEFAULT 'all',
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )
        """
    )
    
    # Daily stock reports
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS daily_stock_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_date TEXT NOT NULL,
            shift_end_time TEXT DEFAULT '17:00',
            total_products INTEGER,
            low_stock_count INTEGER,
            out_of_stock_count INTEGER,
            fast_moving_items TEXT,
            slow_moving_items TEXT,
            stagnant_items TEXT,
            total_value REAL,
            report_json TEXT,
            generated_by INTEGER,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (generated_by) REFERENCES users(id)
        )
        """
    )
    
    # Product movement velocity tracking
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS product_velocity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            period_start TEXT NOT NULL,
            period_end TEXT NOT NULL,
            total_sold INTEGER DEFAULT 0,
            total_restocked INTEGER DEFAULT 0,
            velocity_category TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
        """
    )

    # Clients table (NO email)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
        """
    )

    # Invoices table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE,
            client_id INTEGER,
            client_name TEXT NOT NULL,
            client_phone TEXT,
            client_address TEXT,
            items_json TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL DEFAULT 0,
            tax REAL NOT NULL DEFAULT 0,
            total REAL NOT NULL,
            currency TEXT NOT NULL DEFAULT 'USD',
            exchange_rate REAL NOT NULL DEFAULT 1.0,
            status TEXT NOT NULL DEFAULT 'Pending',
            language TEXT NOT NULL DEFAULT 'English',
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
        """
    )

    # Settings table (single row: id = 1)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            company_name TEXT,
            company_address TEXT,
            company_phone TEXT,
            company_tax_id TEXT,
            logo_path TEXT,
            default_currency TEXT DEFAULT 'USD',
            default_language TEXT DEFAULT 'English'
        )
        """
    )

    # Ensure single settings row exists
    cur.execute("SELECT COUNT(*) as c FROM settings WHERE id = 1")
    row = cur.fetchone()
    if row["c"] == 0:
        cur.execute(
            """
            INSERT INTO settings (id, company_name, company_address, company_phone,
                                  company_tax_id, logo_path, default_currency, default_language)
            VALUES (1, 'HEO Company', 'Address here', '+0000000000',
                    'TAX-0000', 'assets/logo.png', 'USD', 'English')
            """
        )

    # Users table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','agent','accountant','viewer')),
            signature_path TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            last_login TEXT
        )
        """
    )

    # Activity logs table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """
    )
    
    # Create indices for activity_logs
    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id ON activity_logs(user_id)"
    )
    cur.execute(
        "CREATE INDEX IF NOT EXISTS idx_activity_logs_created_at ON activity_logs(created_at)"
    )

    # Add status management columns if missing
    _add_status_management_columns()
    
    # Add invoice_type column if missing
    _add_invoice_type_column()
    
    # Add signature_path column to users if missing
    _add_user_signature_column()

    # Add signature_style column if missing
    _add_signature_style_column()
    
    conn.commit()
    conn.close()


def _add_status_management_columns() -> None:
    """Add status management columns to invoices table."""
    conn = get_connection()
    cur = conn.cursor()
    
    # Check existing columns
    cur.execute("PRAGMA table_info(invoices)")
    existing_columns = {row["name"] for row in cur.fetchall()}
    
    # Columns to add for status management
    new_columns = {
        "status_locked": "INTEGER DEFAULT 0",
        "status_changed_at": "TEXT",
        "status_change_source": "TEXT"
    }
    
    for column_name, column_def in new_columns.items():
        if column_name not in existing_columns:
            try:
                cur.execute(f"ALTER TABLE invoices ADD COLUMN {column_name} {column_def}")
                print(f"✓ Added column: {column_name}")
            except Exception as e:
                print(f"✗ Could not add column {column_name}: {e}")
    
    conn.commit()
    conn.close()


def _add_invoice_type_column() -> None:
    """Add invoice_type column to invoices table."""
    conn = get_connection()
    cur = conn.cursor()
    
    # Check existing columns
    cur.execute("PRAGMA table_info(invoices)")
    existing_columns = {row["name"] for row in cur.fetchall()}
    
    if "invoice_type" not in existing_columns:
        try:
            cur.execute("ALTER TABLE invoices ADD COLUMN invoice_type TEXT DEFAULT 'Quotation Request'")
            print("✓ Added column: invoice_type")
        except Exception as e:
            print(f"✗ Could not add column invoice_type: {e}")
    
    conn.commit()
    conn.close()


def _add_signature_style_column() -> None:
    """Add a signature_style column to invoices table if missing."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(invoices)")
    existing_columns = {row["name"] for row in cur.fetchall()}

    if "signature_style" not in existing_columns:
        try:
            cur.execute("ALTER TABLE invoices ADD COLUMN signature_style TEXT DEFAULT 'standard'")
            print("✓ Added column: signature_style")
        except Exception as e:
            print(f"✗ Could not add column signature_style: {e}")

    conn.commit()
    conn.close()


def _add_user_signature_column() -> None:
    """Add a signature_path column to users table if missing."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(users)")
    existing_columns = {row["name"] for row in cur.fetchall()}
    if "signature_path" not in existing_columns:
        try:
            cur.execute("ALTER TABLE users ADD COLUMN signature_path TEXT")
            print("✓ Added column: signature_path to users table")
        except Exception as e:
            print(f"✗ Could not add signature_path column: {e}")
    conn.commit()
    conn.close()


def log_activity(user_id: int, username: str, action: str, details: str = "") -> None:
    """Log user activity to activity_logs table."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO activity_logs (user_id, username, action, details)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, username, action, details)
        )
        conn.commit()
    except Exception as e:
        print(f"Failed to log activity: {e}")
    finally:
        conn.close()


def add_stock_movement(product_id: int, movement_type: str, quantity: float, 
                       reference_type: str = None, reference_id: int = None, 
                       notes: str = None, created_by: int = None) -> None:
    """Record stock movement (IN/OUT/ADJUSTMENT)."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO stock_movements 
            (product_id, movement_type, quantity, reference_type, reference_id, notes, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (product_id, movement_type, quantity, reference_type, reference_id, notes, created_by)
        )
        conn.commit()
    except Exception as e:
        print(f"Failed to log stock movement: {e}")
    finally:
        conn.close()


def check_low_stock_and_notify() -> List[Dict[str, Any]]:
    """Check for products below minimum stock level and create notifications."""
    conn = get_connection()
    cur = conn.cursor()
    
    # Find products below minimum stock
    cur.execute(
        """
        SELECT id, name, item_code, quantity_in_stock, min_stock_level
        FROM products
        WHERE is_active = 1 AND quantity_in_stock < min_stock_level
        """
    )
    low_stock_products = [dict(row) for row in cur.fetchall()]
    
    # Create notifications for each
    for product in low_stock_products:
        # Check if notification already exists
        cur.execute(
            """
            SELECT id FROM stock_notifications
            WHERE product_id = ? AND is_read = 0 AND notification_type = 'LOW_STOCK'
            """,
            (product["id"],)
        )
        if not cur.fetchone():
            message = f"⚠️ Low Stock Alert: {product['name']} (Code: {product['item_code']}) - Only {product['quantity_in_stock']:.0f} units left (Min: {product['min_stock_level']:.0f})"
            cur.execute(
                """
                INSERT INTO stock_notifications (product_id, notification_type, message)
                VALUES (?, 'LOW_STOCK', ?)
                """,
                (product["id"], message)
            )
    
    conn.commit()
    conn.close()
    return low_stock_products


def get_unread_notifications() -> List[Dict[str, Any]]:
    """Get all unread stock notifications."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT n.*, p.name as product_name, p.item_code
        FROM stock_notifications n
        JOIN products p ON n.product_id = p.id
        WHERE n.is_read = 0
        ORDER BY n.created_at DESC
        """
    )
    notifications = [dict(row) for row in cur.fetchall()]
    conn.close()
    return notifications


def mark_notification_as_read(notification_id: int) -> None:
    """Mark a notification as read."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE stock_notifications SET is_read = 1 WHERE id = ?", (notification_id,))
    conn.commit()
    conn.close()


def generate_qr_code_data(product_id: int, item_code: str, name: str) -> str:
    """Generate QR code data string for a product."""
    import json
    from datetime import datetime
    
    qr_data = {
        "id": product_id,
        "code": item_code,
        "name": name,
        "type": "medical_equipment",
        "system": "HEO",
        "generated": datetime.now().isoformat()
    }
    return json.dumps(qr_data)


def send_whatsapp_notification(message: str, phone_number: str = "01069146905") -> bool:
    """Send notification via Telegram (FREE, no browser) or WhatsApp (fallback)."""
    
    # Try Telegram first (100% free, instant, no browser needed!)
    telegram_success = send_telegram_notification(message)
    if telegram_success:
        return True
    
    # Fallback to WhatsApp if Telegram not configured
    try:
        import requests
        import urllib.parse
        
        # Format phone number for CallMeBot (needs format: 201069146905 without +)
        if phone_number.startswith('0'):
            phone_number = phone_number[1:]  # Remove leading 0
        full_number = f"20{phone_number}"  # Egypt code without + sign
        
        conn = get_connection()
        cur = conn.cursor()
        
        # Check if API key exists in settings
        cur.execute("SELECT value FROM settings WHERE key = 'callmebot_api_key'")
        api_key_row = cur.fetchone()
        conn.close()
        
        if not api_key_row:
            # Fallback to browser method if no API key
            print("⚠️ No CallMeBot API key found. Using browser method...")
            return send_whatsapp_browser(message, phone_number)
        
        api_key = api_key_row['value']
        
        # Encode message for URL
        encoded_message = urllib.parse.quote(message)
        
        # Send via CallMeBot API
        url = f"https://api.callmebot.com/whatsapp.php?phone={full_number}&text={encoded_message}&apikey={api_key}"
        
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            print(f"✓ WhatsApp message sent successfully to: {full_number}")
            return True
        else:
            print(f"⚠️ Failed to send. Status: {response.status_code}")
            # Fallback to browser method
            return send_whatsapp_browser(message, phone_number)
            
    except Exception as e:
        print(f"⚠️ API send failed: {e}. Trying browser method...")
        # Fallback to browser method
        return send_whatsapp_browser(message, phone_number)


def send_telegram_notification(message: str) -> bool:
    """Send notification via Telegram Bot (FREE, instant, no browser!)"""
    try:
        import requests
        
        conn = get_connection()
        cur = conn.cursor()
        
        # Get Telegram bot token and chat ID from settings
        cur.execute("SELECT value FROM settings WHERE key = 'telegram_bot_token'")
        token_row = cur.fetchone()
        
        cur.execute("SELECT value FROM settings WHERE key = 'telegram_chat_id'")
        chat_row = cur.fetchone()
        
        conn.close()
        
        if not token_row or not chat_row:
            print("⚠️ Telegram not configured. Skipping...")
            return False
        
        bot_token = token_row['value']
        chat_id = chat_row['value']
        
        # Send message via Telegram Bot API
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML"
        }
        
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            print(f"✓ Telegram message sent successfully!")
            return True
        else:
            print(f"⚠️ Telegram send failed. Status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"⚠️ Telegram error: {e}")
        return False


def send_whatsapp_browser(message: str, phone_number: str) -> bool:
    """Fallback method: Send WhatsApp via browser (requires user interaction)."""
    try:
        import webbrowser
        import urllib.parse
        
        # Format phone number
        if phone_number.startswith('0'):
            phone_number = phone_number[1:]
        full_number = f"20{phone_number}"
        
        # Encode message
        encoded_message = urllib.parse.quote(message)
        
        # Open WhatsApp Web
        web_url = f"https://web.whatsapp.com/send?phone={full_number}&text={encoded_message}"
        webbrowser.open(web_url)
        
        print(f"✓ WhatsApp Web opened (manual send required): +{full_number}")
        return True
        
    except Exception as e:
        print(f"Failed to open WhatsApp: {e}")
        return False


def check_profit_margin_and_notify(product_id: int, purchase_price: float, selling_price: float, quantity: int = 1) -> float:
    """Check if profit margin is less than 25% and send WhatsApp notification."""
    from datetime import datetime
    
    profit = selling_price - purchase_price
    margin_percent = (profit / purchase_price) * 100 if purchase_price > 0 else 0
    net_profit = profit * quantity
    
    if margin_percent < 25:
        conn = get_connection()
        cur = conn.cursor()
        
        # Get product details
        cur.execute("SELECT name, item_code, category FROM products WHERE id = ?", (product_id,))
        product = cur.fetchone()
        
        if product:
            # Get active WhatsApp numbers for PROFIT_MARGIN or ALL notifications
            cur.execute("""
                SELECT phone_number, name 
                FROM whatsapp_numbers 
                WHERE is_active = 1 
                AND (notification_type = 'PROFIT_MARGIN' OR notification_type = 'ALL')
            """)
            numbers = cur.fetchall()
            
            if numbers:
                current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                message = f"""🚨 HEO ALERT - Low Profit Margin!

📦 Product: {product['name']}
🔢 Code: {product['item_code'] or 'N/A'}
📂 Category: {product['category'] or 'N/A'}

💰 FINANCIALS:
├─ Purchase: ${purchase_price:.2f}
├─ Selling: ${selling_price:.2f}
├─ Profit/Unit: ${profit:.2f}
└─ Net Profit: ${net_profit:.2f} (Qty: {quantity})

⚠️ MARGIN: {margin_percent:.1f}% (Target: ≥25%)

🔔 Action Required:
Review pricing immediately!

📅 {current_time}
🏢 EL HEKMA ENGINEERING OFFICE Co."""
                
                # Send to all configured numbers
                for num in numbers:
                    try:
                        send_whatsapp_notification(message, num['phone_number'])
                        print(f"✓ WhatsApp alert sent to {num['name']} ({num['phone_number']})")
                    except Exception as e:
                        print(f"✗ Failed to send WhatsApp to {num['phone_number']}: {str(e)}")
        
        conn.close()
    
    return margin_percent


def generate_daily_stock_report() -> Dict[str, Any]:
    """Generate comprehensive daily stock report at 5 PM."""
    from datetime import datetime, timedelta
    
    conn = get_connection()
    cur = conn.cursor()
    
    # Get all active products
    cur.execute("SELECT * FROM products WHERE is_active = 1")
    products = [dict(row) for row in cur.fetchall()]
    
    # Calculate velocity for last 7 days
    seven_days_ago = (datetime.now() - timedelta(days=7)).isoformat()
    
    fast_moving = []
    slow_moving = []
    stagnant = []
    
    for product in products:
        # Count movements in last 7 days
        cur.execute("""
            SELECT SUM(quantity) as total_sold
            FROM stock_movements
            WHERE product_id = ? AND movement_type = 'OUT' 
            AND created_at >= ?
        """, (product['id'], seven_days_ago))
        
        result = cur.fetchone()
        total_sold = result['total_sold'] if result['total_sold'] else 0
        
        product_info = {
            'id': product['id'],
            'name': product['name'],
            'code': product.get('item_code', 'N/A'),
            'stock': product['quantity_in_stock'],
            'sold_7days': total_sold
        }
        
        # Categorize by velocity
        if total_sold >= 50:  # Fast moving
            fast_moving.append(product_info)
        elif total_sold >= 10:  # Slow moving
            slow_moving.append(product_info)
        else:  # Stagnant
            stagnant.append(product_info)
    
    # Calculate summary
    low_stock = [p for p in products if p['quantity_in_stock'] < p.get('min_stock_level', 100)]
    out_of_stock = [p for p in products if p['quantity_in_stock'] == 0]
    total_value = sum(p['quantity_in_stock'] * p['unit_price'] for p in products)
    
    report = {
        'report_date': datetime.now().date().isoformat(),
        'shift_end_time': '17:00',
        'total_products': len(products),
        'low_stock_count': len(low_stock),
        'out_of_stock_count': len(out_of_stock),
        'fast_moving_count': len(fast_moving),
        'slow_moving_count': len(slow_moving),
        'stagnant_count': len(stagnant),
        'total_value': total_value,
        'fast_moving_items': fast_moving[:10],  # Top 10
        'slow_moving_items': slow_moving[:10],
        'stagnant_items': stagnant[:10]
    }
    
    conn.close()
    return report


def save_daily_report(report: Dict[str, Any], user_id: int) -> int:
    """Save daily stock report to database."""
    import json
    
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO daily_stock_reports 
        (report_date, total_products, low_stock_count, out_of_stock_count,
         fast_moving_items, slow_moving_items, stagnant_items, total_value,
         report_json, generated_by)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        report['report_date'],
        report['total_products'],
        report['low_stock_count'],
        report['out_of_stock_count'],
        json.dumps(report['fast_moving_items']),
        json.dumps(report['slow_moving_items']),
        json.dumps(report['stagnant_items']),
        report['total_value'],
        json.dumps(report),
        user_id
    ))
    
    report_id = cur.lastrowid
    conn.commit()
    conn.close()
    
    return report_id

