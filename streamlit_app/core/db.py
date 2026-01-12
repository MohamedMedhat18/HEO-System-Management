"""
Database module for HEO Invoice Management System
Handles SQLite database creation, migrations, and CRUD operations
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

# Database path
DB_PATH = Path(__file__).parent.parent / "heo_database.db"


def get_connection() -> sqlite3.Connection:
    """Get database connection with row factory"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize database with all required tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Clients table (removed email field)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    
    # Products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            sku TEXT,
            unit TEXT DEFAULT 'pcs',
            price REAL DEFAULT 0.0,
            quantity_in_stock REAL DEFAULT 0.0,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    
    # Invoices table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            client_id INTEGER,
            items TEXT NOT NULL,
            subtotal REAL DEFAULT 0.0,
            tax REAL DEFAULT 0.0,
            discount REAL DEFAULT 0.0,
            total REAL DEFAULT 0.0,
            currency TEXT DEFAULT 'USD',
            status TEXT DEFAULT 'Pending',
            invoice_date TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            notes TEXT,
            pdf_path TEXT,
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
    """)
    
    # Settings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            company_name TEXT DEFAULT 'EL HEKMA ENGINEERING OFFICE Co.',
            company_address TEXT,
            company_phone TEXT,
            company_tax_id TEXT,
            default_currency TEXT DEFAULT 'USD',
            logo_path TEXT DEFAULT 'assets/logo.png'
        )
    """)
    
    # Insert default settings if not exists
    cursor.execute("SELECT id FROM settings WHERE id = 1")
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO settings (id, company_name, company_address, company_phone, company_tax_id)
            VALUES (1, 'EL HEKMA ENGINEERING OFFICE Co.', '', '', '')
        """)
    
    conn.commit()
    conn.close()


# ============================================================
# CLIENT OPERATIONS
# ============================================================

def create_client(data: Dict[str, Any]) -> int:
    """Create new client"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO clients (name, phone, address)
        VALUES (?, ?, ?)
    """, (data['name'], data.get('phone', ''), data.get('address', '')))
    client_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return client_id


def get_client(client_id: int) -> Optional[Dict]:
    """Get client by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def list_clients(search: Optional[str] = None) -> List[Dict]:
    """List all clients with optional search"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if search:
        cursor.execute("""
            SELECT * FROM clients 
            WHERE name LIKE ? OR phone LIKE ?
            ORDER BY name
        """, (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("SELECT * FROM clients ORDER BY name")
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_client(client_id: int, data: Dict[str, Any]):
    """Update client"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE clients 
        SET name = ?, phone = ?, address = ?
        WHERE id = ?
    """, (data['name'], data.get('phone', ''), data.get('address', ''), client_id))
    conn.commit()
    conn.close()


def delete_client(client_id: int):
    """Delete client"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()


# ============================================================
# PRODUCT OPERATIONS
# ============================================================

def create_product(data: Dict[str, Any]) -> int:
    """Create new product"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO products (name, sku, unit, price, quantity_in_stock, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data['name'],
        data.get('sku', ''),
        data.get('unit', 'pcs'),
        data.get('price', 0.0),
        data.get('quantity_in_stock', 0.0),
        data.get('description', '')
    ))
    product_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return product_id


def get_product(product_id: int) -> Optional[Dict]:
    """Get product by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def list_products(search: Optional[str] = None) -> List[Dict]:
    """List all products with optional search"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if search:
        cursor.execute("""
            SELECT * FROM products 
            WHERE name LIKE ? OR sku LIKE ?
            ORDER BY name
        """, (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("SELECT * FROM products ORDER BY name")
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_product(product_id: int, data: Dict[str, Any]):
    """Update product"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE products 
        SET name = ?, sku = ?, unit = ?, price = ?, quantity_in_stock = ?, description = ?
        WHERE id = ?
    """, (
        data['name'],
        data.get('sku', ''),
        data.get('unit', 'pcs'),
        data.get('price', 0.0),
        data.get('quantity_in_stock', 0.0),
        data.get('description', ''),
        product_id
    ))
    conn.commit()
    conn.close()


def delete_product(product_id: int):
    """Delete product"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()


# ============================================================
# INVOICE OPERATIONS
# ============================================================

def create_invoice(data: Dict[str, Any]) -> Dict:
    """Create new invoice"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Serialize items to JSON
    items_json = json.dumps(data['items'])
    
    cursor.execute("""
        INSERT INTO invoices (
            invoice_number, client_id, items, subtotal, tax, discount, 
            total, currency, status, notes, pdf_path
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data['invoice_number'],
        data.get('client_id'),
        items_json,
        data['subtotal'],
        data['tax'],
        data['discount'],
        data['total'],
        data.get('currency', 'USD'),
        data.get('status', 'Pending'),
        data.get('notes', ''),
        data.get('pdf_path', '')
    ))
    
    invoice_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return get_invoice(invoice_id)


def get_invoice(invoice_id: int) -> Optional[Dict]:
    """Get invoice by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        invoice = dict(row)
        invoice['items'] = json.loads(invoice['items'])
        return invoice
    return None


def get_invoice_by_number(invoice_number: str) -> Optional[Dict]:
    """Get invoice by invoice number"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM invoices WHERE invoice_number = ?", (invoice_number,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        invoice = dict(row)
        invoice['items'] = json.loads(invoice['items'])
        return invoice
    return None


def list_invoices(search: Optional[str] = None, status: Optional[str] = None) -> List[Dict]:
    """List all invoices with optional search and status filter"""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM invoices WHERE 1=1"
    params = []
    
    if search:
        query += " AND (invoice_number LIKE ? OR notes LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])
    
    if status:
        query += " AND status = ?"
        params.append(status)
    
    query += " ORDER BY invoice_date DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    invoices = []
    for row in rows:
        invoice = dict(row)
        invoice['items'] = json.loads(invoice['items'])
        invoices.append(invoice)
    
    return invoices


def update_invoice(invoice_id: int, data: Dict[str, Any]):
    """Update invoice"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Serialize items if present
    if 'items' in data and isinstance(data['items'], list):
        data['items'] = json.dumps(data['items'])
    
    # Build update query dynamically
    fields = []
    values = []
    for key, value in data.items():
        if key != 'id':
            fields.append(f"{key} = ?")
            values.append(value)
    
    values.append(datetime.now().isoformat())
    fields.append("updated_at = ?")
    values.append(invoice_id)
    
    query = f"UPDATE invoices SET {', '.join(fields)} WHERE id = ?"
    cursor.execute(query, values)
    conn.commit()
    conn.close()


def delete_invoice(invoice_id: int):
    """Delete invoice"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM invoices WHERE id = ?", (invoice_id,))
    conn.commit()
    conn.close()


# ============================================================
# SETTINGS OPERATIONS
# ============================================================

def get_settings() -> Dict:
    """Get system settings"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM settings WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else {}


def update_settings(data: Dict[str, Any]):
    """Update system settings"""
    conn = get_connection()
    cursor = conn.cursor()
    
    fields = []
    values = []
    for key, value in data.items():
        if key != 'id':
            fields.append(f"{key} = ?")
            values.append(value)
    
    values.append(1)
    query = f"UPDATE settings SET {', '.join(fields)} WHERE id = ?"
    cursor.execute(query, values)
    conn.commit()
    conn.close()


# ============================================================
# STATISTICS OPERATIONS
# ============================================================

def get_dashboard_stats() -> Dict[str, Any]:
    """Get dashboard statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Total invoices
    cursor.execute("SELECT COUNT(*) as count FROM invoices")
    total_invoices = cursor.fetchone()['count']
    
    # Pending invoices
    cursor.execute("SELECT COUNT(*) as count FROM invoices WHERE status = 'Pending'")
    pending_invoices = cursor.fetchone()['count']
    
    # Paid invoices
    cursor.execute("SELECT COUNT(*) as count FROM invoices WHERE status = 'Paid'")
    paid_invoices = cursor.fetchone()['count']
    
    # Cancelled invoices
    cursor.execute("SELECT COUNT(*) as count FROM invoices WHERE status = 'Cancelled'")
    cancelled_invoices = cursor.fetchone()['count']
    
    # Total revenue (sum of paid invoices)
    cursor.execute("SELECT COALESCE(SUM(total), 0) as revenue FROM invoices WHERE status = 'Paid'")
    total_revenue = cursor.fetchone()['revenue']
    
    # Total clients
    cursor.execute("SELECT COUNT(*) as count FROM clients")
    total_clients = cursor.fetchone()['count']
    
    # Total products
    cursor.execute("SELECT COUNT(*) as count FROM products")
    total_products = cursor.fetchone()['count']
    
    conn.close()
    
    return {
        'total_invoices': total_invoices,
        'pending_invoices': pending_invoices,
        'paid_invoices': paid_invoices,
        'cancelled_invoices': cancelled_invoices,
        'total_revenue': total_revenue,
        'total_clients': total_clients,
        'total_products': total_products
    }
