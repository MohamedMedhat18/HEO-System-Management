# HEO System Management - Enhanced Merged Version
# Combines modular design with advanced features:
# - User authentication (admin/agent roles)
# - Employee management
# - Advanced PDF generation with Arabic support
# - Automated invoice status management
# - Enhanced database migrations

from __future__ import annotations

import os
import json
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from pathlib import Path

# Standard imports
import streamlit as st
import pandas as pd

# Optional imports with error handling
try:
    import bcrypt
except ImportError:
    bcrypt = None
    st.sidebar.warning("⚠️ bcrypt not installed. Install with: pip install bcrypt")

# Import our modular components
from heo import db, logic, pdf, ui
from heo.invoice_service import (
    InvoiceStatusManager,
    BusinessDayCalculator,
    InvoiceStatus,
    InvoiceFilter
)

# Initialize database
db.init_db()

# Enhanced database migrations for authentication and employees
def ensure_users_table():
    """Create users table for authentication"""
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','agent','accountant','viewer')),
        created_at TEXT DEFAULT (datetime('now')),
        last_login TEXT
    )""")
    
    # Add last_login column if missing
    cur.execute("PRAGMA table_info(users)")
    columns = {row["name"] for row in cur.fetchall()}
    if "last_login" not in columns:
        try:
            cur.execute("ALTER TABLE users ADD COLUMN last_login TEXT")
            print("✓ Added last_login column to users table")
        except Exception as e:
            print(f"✗ Could not add last_login column: {e}")
    
    conn.commit()
    conn.close()

def ensure_employees_table():
    """Create employees table"""
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT DEFAULT 'agent',
            email TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()

def ensure_invoice_agent_columns():
    """Add agent_id and pdf_path columns to invoices if missing"""
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(invoices)")
    existing = {row["name"] for row in cur.fetchall()}
    
    if "agent_id" not in existing:
        try:
            cur.execute("ALTER TABLE invoices ADD COLUMN agent_id INTEGER")
        except Exception:
            pass
    
    if "pdf_path" not in existing:
        try:
            cur.execute("ALTER TABLE invoices ADD COLUMN pdf_path TEXT")
        except Exception:
            pass
    
    conn.commit()
    conn.close()

# Run migrations
ensure_users_table()
ensure_employees_table()
ensure_invoice_agent_columns()

def ensure_enhanced_products_table():
    """Add new columns to products table for medical equipment management"""
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(products)")
    existing = {row["name"] for row in cur.fetchall()}
    
    new_columns = {
        "item_code": "TEXT",  # UNIQUE constraint can't be added via ALTER TABLE
        "category": "TEXT DEFAULT 'General'",
        "origin": "TEXT DEFAULT 'Local'",
        "manufacturer": "TEXT",
        "country_of_origin": "TEXT",
        "min_stock_level": "REAL NOT NULL DEFAULT 100",
        "qr_code": "TEXT",
        "last_restocked_at": "TEXT"
    }
    
    for col_name, col_def in new_columns.items():
        if col_name not in existing:
            try:
                cur.execute(f"ALTER TABLE products ADD COLUMN {col_name} {col_def}")
                print(f"✓ Added column: {col_name}")
            except Exception as e:
                print(f"✗ Could not add column {col_name}: {e}")
    
    # Create unique index on item_code if doesn't exist
    try:
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_products_item_code ON products(item_code)")
        print("✓ Created unique index on item_code")
    except Exception as e:
        print(f"✗ Could not create index: {e}")
    
    conn.commit()
    conn.close()

ensure_enhanced_products_table()

def ensure_purchase_system_tables():
    """Create tables for Purchase Orders, Suppliers, WhatsApp, Reports, and Velocity tracking"""
    conn = db.get_connection()
    cur = conn.cursor()
    
    # Check if tables exist
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing_tables = {row["name"] for row in cur.fetchall()}
    
    # Create purchase_orders table - نظام المشتريات من المنافسين
    if "purchase_orders" not in existing_tables:
        try:
            cur.execute('''CREATE TABLE purchase_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                purchase_date TEXT NOT NULL,
                seller_name TEXT NOT NULL,
                seller_phone TEXT,
                seller_address TEXT,
                product_name TEXT NOT NULL,
                quantity REAL NOT NULL,
                purchase_price REAL NOT NULL,
                selling_price REAL NOT NULL,
                profit_amount REAL,
                profit_margin REAL,
                client_name TEXT,
                notes TEXT,
                created_by TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )''')
            print("✓ Created purchase_orders table (Market Purchases)")
        except Exception as e:
            print(f"✗ Could not create purchase_orders table: {e}")
    
    # Create whatsapp_numbers table
    if "whatsapp_numbers" not in existing_tables:
        try:
            cur.execute('''CREATE TABLE whatsapp_numbers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone_number TEXT NOT NULL,
                name TEXT NOT NULL,
                notification_type TEXT DEFAULT 'ALL',
                is_active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )''')
            print("✓ Created whatsapp_numbers table")
        except Exception as e:
            print(f"✗ Could not create whatsapp_numbers table: {e}")
    
    # Create daily_stock_reports table
    if "daily_stock_reports" not in existing_tables:
        try:
            cur.execute('''CREATE TABLE daily_stock_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_date TEXT NOT NULL,
                shift_end_time TEXT DEFAULT '17:00',
                fast_moving_items INTEGER DEFAULT 0,
                slow_moving_items INTEGER DEFAULT 0,
                stagnant_items INTEGER DEFAULT 0,
                total_value REAL DEFAULT 0,
                report_json TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )''')
            print("✓ Created daily_stock_reports table")
        except Exception as e:
            print(f"✗ Could not create daily_stock_reports table: {e}")
    
    # Create product_velocity table
    if "product_velocity" not in existing_tables:
        try:
            cur.execute('''CREATE TABLE product_velocity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                period_start TEXT NOT NULL,
                period_end TEXT NOT NULL,
                quantity_sold INTEGER DEFAULT 0,
                velocity_category TEXT DEFAULT 'Unknown',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )''')
            print("✓ Created product_velocity table")
        except Exception as e:
            print(f"✗ Could not create product_velocity table: {e}")
    
    conn.commit()
    conn.close()

ensure_purchase_system_tables()

# Password hashing helpers
def hash_password(plain: str) -> str:
    if bcrypt is None:
        import hashlib
        return hashlib.sha256(plain.encode('utf-8')).hexdigest()
    return bcrypt.hashpw(plain.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain: str, hashed: str) -> bool:
    try:
        if bcrypt is None:
            import hashlib
            return hashlib.sha256(plain.encode('utf-8')).hexdigest() == hashed
        return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

def create_default_users():
    """Create default admin user if not exists"""
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", ("admin",))
    if cur.fetchone() is None:
        admin_pwd = os.environ.get('ADMIN_PASSWORD', 'admin123')
        cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                    ("admin", hash_password(admin_pwd), 'admin'))
        conn.commit()
    conn.close()

create_default_users()

# ============================================================================
# ROLES & PERMISSIONS SYSTEM
# ============================================================================

def get_user_role(username: str) -> str:
    """Get user role from database"""
    try:
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT role FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()
        return row['role'] if row else 'sales_agent'
    except:
        return 'sales_agent'

def check_permission(role: str, page: str, action: str = 'view') -> bool:
    """
    Check if role has permission for page/action
    
    Args:
        role: User role (admin, manager, sales_agent, purchase_agent, warehouse_manager)
        page: Page name (dashboard, quotations, invoices, purchase_orders, products, clients, users, reports)
        action: Action type (view, create, edit, delete, manage)
    
    Returns:
        bool: True if allowed, False otherwise
    """
    # Admin and Manager have full access
    if role in ['admin', 'manager']:
        return True
    
    # Sales Agent permissions
    if role == 'sales_agent':
        allowed_pages = {
            'dashboard': ['view'],  # Personal dashboard only
            'quotations': ['view', 'create', 'edit', 'delete'],  # Own quotations
            'invoices': ['view'],  # Own invoices only (created from approved quotations)
            'products': ['view'],  # View products without cost
            'clients': ['view'],  # Own clients only
        }
        return action in allowed_pages.get(page, [])
    
    # Purchase Agent permissions
    if role == 'purchase_agent':
        allowed_pages = {
            'dashboard': ['view'],  # Purchase dashboard only
            'purchase_orders': ['view', 'create', 'edit'],  # Own purchases
            'products': ['view'],  # View products with cost
        }
        return action in allowed_pages.get(page, [])
    
    # Warehouse Manager permissions
    if role == 'warehouse_manager':
        allowed_pages = {
            'dashboard': ['view'],  # Inventory dashboard only
            'products': ['view', 'edit', 'manage'],  # Full product management
            'purchase_orders': ['view'],  # View all purchases (read-only)
        }
        return action in allowed_pages.get(page, [])
    
    return False

def filter_query_by_role(base_query: str, role: str, username: str, table: str) -> tuple:
    """
    Modify SQL query to filter by user role
    
    Args:
        base_query: Original SQL query
        role: User role
        username: Current username
        table: Table being queried (invoices, quotations, purchase_orders, etc.)
    
    Returns:
        tuple: (modified_query, params)
    """
    # Admin and Manager see everything
    if role in ['admin', 'manager']:
        return (base_query, ())
    
    # Sales Agent - only own records
    if role == 'sales_agent' and table in ['invoices', 'quotations']:
        if 'WHERE' in base_query.upper():
            modified = base_query + " AND created_by = ?"
        else:
            modified = base_query + " WHERE created_by = ?"
        return (modified, (username,))
    
    # Purchase Agent - only own records
    if role == 'purchase_agent' and table == 'purchase_orders':
        if 'WHERE' in base_query.upper():
            modified = base_query + " AND created_by = ?"
        else:
            modified = base_query + " WHERE created_by = ?"
        return (modified, (username,))
    
    # Default: return original query
    return (base_query, ())

def get_role_display_name(role: str) -> str:
    """Get Arabic display name for role"""
    role_names = {
        'admin': '👑 Admin (مدير النظام)',
        'manager': '👔 Manager (مدير)',
        'sales_agent': '💼 Sales Agent (موظف مبيعات)',
        'purchase_agent': '📦 Purchase Agent (موظف مشتريات)',
        'warehouse_manager': '🏪 Warehouse Manager (مسؤول مخزن)'
    }
    return role_names.get(role, role)

def get_available_pages(role: str) -> List[str]:
    """Get list of pages available to role"""
    if role in ['admin', 'manager']:
        return ['Dashboard', 'Quotations', 'Commercial Invoices', 'Purchase Orders', 
                'Products', 'Clients', 'User Management', 'Sales Reports', 'Settings']
    
    if role == 'sales_agent':
        return ['My Dashboard', 'Quotations', 'My Invoices', 'Products', 'Clients']
    
    if role == 'purchase_agent':
        return ['My Dashboard', 'Purchase Orders', 'Products']
    
    if role == 'warehouse_manager':
        return ['Inventory Dashboard', 'Products', 'Stock History']
    
    return ['Dashboard']

# ============================================================================
# END ROLES & PERMISSIONS SYSTEM
# ============================================================================

# Auto-cancel pending invoices using business days logic
def auto_cancel_pending():
    """Run automatic invoice cancellation based on business days."""
    result = InvoiceStatusManager.auto_cancel_pending_invoices()
    if result.get("cancelled_count", 0) > 0:
        print(f"✓ Auto-cancelled {result['cancelled_count']} invoices")

auto_cancel_pending()

# Enhanced employee management functions
def load_employees() -> List[Dict[str, Any]]:
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, role, email FROM employees ORDER BY name")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def create_employee(name: str, role: str = 'agent', email: str = '') -> int:
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO employees (name, role, email) VALUES (?, ?, ?)",
                (name, role, email))
    emp_id = cur.lastrowid
    conn.commit()
    conn.close()
    return emp_id

def delete_employee(emp_id: int):
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id=?", (emp_id,))
    conn.commit()
    conn.close()

# Session state initialization
def _init_session_state() -> None:
    if "invoice_items" not in st.session_state:
        st.session_state.invoice_items = []
    if "user" not in st.session_state:
        st.session_state.user = None

def _reset_invoice_form() -> None:
    st.session_state.invoice_items = []

def has_permission(required_role: str = None) -> bool:
    """Check if current user has required permission."""
    if not st.session_state.user:
        return False
    
    user_role = st.session_state.user.get("role")
    
    # Admin has all permissions
    if user_role == "admin":
        return True
    
    # If no specific role required, any authenticated user has access
    if required_role is None:
        return True
    
    return user_role == required_role

def filter_invoices_by_role(invoices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter invoices based on user role."""
    user_role = st.session_state.user.get("role")
    user_id = st.session_state.user.get("id")
    
    # Admin, Manager, and Accountant see all invoices
    if user_role in ["admin", "manager", "accountant"]:
        return invoices
    
    # Agent and Sales Agent see only their own invoices (by agent_id)
    if user_role in ["agent", "sales_agent"]:
        return [inv for inv in invoices if inv.get("agent_id") == user_id]
    
    # Viewer sees all (read-only handled elsewhere)
    return invoices

# Main application
def main() -> None:
    _init_session_state()
    
    ui.apply_page_config()
    
    # Apply professional modern styling
    st.markdown("""
        <style>
        /* Import Professional Font */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* Global Professional Theme */
        :root {
            --primary-color: #1a237e;
            --primary-light: #3949ab;
            --accent-color: #42a5f5;
            --accent-light: #64b5f6;
            --success-color: #4caf50;
            --warning-color: #ff9800;
            --error-color: #f44336;
            --bg-light: #fafbfc;
            --bg-card: #ffffff;
            --text-primary: #1e293b;
            --text-secondary: #64748b;
            --border-color: #e2e8f0;
            --shadow-sm: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
            --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        }
        
        /* Base Typography */
        * {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }
        
        /* Main Container */
        .stApp {
            background: linear-gradient(135deg, #fafbfc 0%, #f1f5f9 100%);
        }
        
        /* Professional Headers */
        h1 {
            color: var(--primary-color) !important;
            font-weight: 700 !important;
            font-size: 2.5rem !important;
            letter-spacing: -0.025em !important;
            margin-bottom: 1.5rem !important;
            background: linear-gradient(135deg, #1a237e 0%, #3949ab 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        h2 {
            color: var(--primary-color) !important;
            font-weight: 600 !important;
            font-size: 1.875rem !important;
            margin-bottom: 1.25rem !important;
            border-bottom: 3px solid var(--accent-color);
            padding-bottom: 0.5rem;
        }
        
        h3 {
            color: var(--text-primary) !important;
            font-weight: 600 !important;
            font-size: 1.5rem !important;
            margin-bottom: 1rem !important;
        }
        
        /* Premium Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1a237e 0%, #283593 50%, #3949ab 100%);
            box-shadow: 4px 0 20px rgba(26, 35, 126, 0.15);
        }
        
        [data-testid="stSidebar"]::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 200px;
            background: radial-gradient(circle at top right, rgba(66, 165, 245, 0.2), transparent);
            pointer-events: none;
        }
        
        /* Sidebar text - but NOT form elements */
        [data-testid="stSidebar"] .element-container,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label:not(.stTextInput label):not(.stSelectbox label),
        [data-testid="stSidebar"] span:not(.stTextInput span):not(.stSelectbox span),
        [data-testid="stSidebar"] div:not(.stTextInput div):not(.stSelectbox div):not(.stForm div) {
            color: white;
        }
        
        /* Sidebar form labels - BRIGHT WHITE VISIBLE */
        [data-testid="stSidebar"] .stTextInput label,
        [data-testid="stSidebar"] .stSelectbox label,
        [data-testid="stSidebar"] .stNumberInput label,
        [data-testid="stSidebar"] .stTextArea label,
        [data-testid="stSidebar"] .stForm label {
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            margin-bottom: 0.5rem !important;
            text-shadow: 0 1px 2px rgba(0,0,0,0.2);
        }
        
        /* Sidebar input fields - dark text on white background */
        [data-testid="stSidebar"] .stTextInput input,
        [data-testid="stSidebar"] .stSelectbox select,
        [data-testid="stSidebar"] .stNumberInput input,
        [data-testid="stSidebar"] input[type="password"],
        [data-testid="stSidebar"] input[type="text"] {
            background-color: white !important;
            color: #183475 !important;
            border: 2px solid rgba(255, 255, 255, 0.5) !important;
            font-weight: 500 !important;
            font-size: 0.95rem !important;
            padding: 0.5rem 0.75rem !important;
            height: 38px !important;
        }
        
        /* Password visibility toggle button */
        [data-testid="stSidebar"] button[kind="icon"],
        [data-testid="stSidebar"] .stTextInput button {
            width: 32px !important;
            height: 32px !important;
            padding: 4px !important;
            background-color: #42A5F5 !important;
            border-radius: 6px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        
        [data-testid="stSidebar"] button[kind="icon"]:hover {
            background-color: #1976D2 !important;
        }
        
        [data-testid="stSidebar"] .stTextInput input::placeholder,
        [data-testid="stSidebar"] input::placeholder {
            color: #999 !important;
            opacity: 1 !important;
        }
        
        /* Sidebar form styling - brighter background */
        [data-testid="stSidebar"] .stForm {
            background: rgba(255, 255, 255, 0.15) !important;
            padding: 1.5rem !important;
            border-radius: 12px !important;
            border: 2px solid rgba(255, 255, 255, 0.3) !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2) !important;
        }
        
        /* ALL text inside forms - BRIGHT WHITE */
        [data-testid="stSidebar"] .stForm *,
        [data-testid="stSidebar"] .stForm label,
        [data-testid="stSidebar"] .stForm p,
        [data-testid="stSidebar"] .stForm span,
        [data-testid="stSidebar"] .stForm div:not(.stTextInput):not(.stNumberInput) {
            color: #FFFFFF !important;
        }
        
        /* Form submit button - extra visibility */
        [data-testid="stSidebar"] .stForm button {
            background: linear-gradient(135deg, #42A5F5 0%, #1E88E5 100%) !important;
            color: white !important;
            font-weight: 700 !important;
            font-size: 1.05rem !important;
            padding: 0.75rem 2rem !important;
            border-radius: 10px !important;
            box-shadow: 0 6px 16px rgba(66, 165, 245, 0.4) !important;
            text-transform: uppercase !important;
            letter-spacing: 0.5px !important;
        }
        
        [data-testid="stSidebar"] .stForm button:hover {
            background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%) !important;
            transform: translateY(-3px) !important;
            box-shadow: 0 8px 20px rgba(66, 165, 245, 0.5) !important;
        }
        
        /* Buttons - Enhanced visibility */
        .stButton button,
        [data-testid="stSidebar"] .stButton button,
        [data-testid="stSidebar"] button[kind="primary"],
        [data-testid="stSidebar"] button[type="submit"] {
            background-color: #42A5F5 !important;
            color: white !important;
            border-radius: 8px !important;
            border: none !important;
            padding: 0.6rem 1.5rem !important;
            font-weight: 600 !important;
            font-size: 1rem !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 8px rgba(66, 165, 245, 0.3) !important;
            cursor: pointer !important;
        }
        
        .stButton button:hover,
        [data-testid="stSidebar"] .stButton button:hover,
        [data-testid="stSidebar"] button:hover {
            background-color: #1976D2 !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 4px 8px rgba(24, 52, 117, 0.3);
            transform: translateY(-2px);
        }
        
        /* Premium Metric Cards */
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
            padding: 1.75rem;
            border-radius: 16px;
            box-shadow: var(--shadow-md);
            border: 1px solid var(--border-color);
            border-left: 5px solid var(--accent-color);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        [data-testid="stMetric"]:hover {
            transform: translateY(-4px);
            box-shadow: var(--shadow-lg);
            border-left-color: var(--primary-color);
        }
        
        [data-testid="stMetric"] label {
            color: var(--text-secondary) !important;
            font-size: 0.875rem !important;
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        [data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: var(--primary-color) !important;
            font-size: 2rem !important;
            font-weight: 700 !important;
        }
        
        /* Professional Input Fields */
        .stTextInput input, .stTextArea textarea, .stSelectbox select, .stNumberInput input {
            border-radius: 10px !important;
            border: 2px solid var(--border-color) !important;
            padding: 0.75rem 1rem !important;
            font-size: 0.95rem !important;
            transition: all 0.2s ease !important;
            background: white !important;
        }
        
        .stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox select:focus, .stNumberInput input:focus {
            border-color: var(--accent-color) !important;
            box-shadow: 0 0 0 3px rgba(66, 165, 245, 0.1) !important;
            outline: none !important;
        }
        
        /* Enhanced DataFrames */
        .stDataFrame {
            border-radius: 12px !important;
            overflow: hidden !important;
            box-shadow: var(--shadow-md) !important;
            border: 1px solid var(--border-color) !important;
        }
        
        .stDataFrame table {
            font-size: 0.9rem !important;
        }
        
        .stDataFrame thead tr th {
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-light) 100%) !important;
            color: white !important;
            font-weight: 600 !important;
            padding: 1rem 0.75rem !important;
            text-transform: uppercase;
            font-size: 0.85rem;
            letter-spacing: 0.5px;
        }
        
        .stDataFrame tbody tr:nth-child(even) {
            background-color: #f8f9fa !important;
        }
        
        .stDataFrame tbody tr:hover {
            background-color: var(--light-blue) !important;
            transition: background-color 0.2s ease;
        }
        
        /* Professional Alert Messages */
        .stSuccess {
            background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%) !important;
            color: #2e7d32 !important;
            border-radius: 12px !important;
            padding: 1rem 1.25rem !important;
            border-left: 5px solid var(--success-color) !important;
            box-shadow: var(--shadow-sm) !important;
            font-weight: 500 !important;
        }
        
        .stError {
            background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%) !important;
            color: #c62828 !important;
            border-radius: 12px !important;
            padding: 1rem 1.25rem !important;
            border-left: 5px solid var(--error-color) !important;
            box-shadow: var(--shadow-sm) !important;
            font-weight: 500 !important;
        }
        
        .stWarning {
            background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%) !important;
            color: #e65100 !important;
            border-radius: 12px !important;
            padding: 1rem 1.25rem !important;
            border-left: 5px solid var(--warning-color) !important;
            box-shadow: var(--shadow-sm) !important;
            font-weight: 500 !important;
        }
        
        .stInfo {
            background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%) !important;
            color: #1565c0 !important;
            border-radius: 12px !important;
            padding: 1rem 1.25rem !important;
            border-left: 5px solid var(--accent-color) !important;
            box-shadow: var(--shadow-sm) !important;
            font-weight: 500 !important;
        }
        
        /* Sidebar specific messages */
        [data-testid="stSidebar"] .stSuccess {
            background: rgba(232, 245, 233, 0.95) !important;
            color: #2e7d32 !important;
            border-left: 4px solid var(--success-color) !important;
        }
        
        [data-testid="stSidebar"] .stError {
            background: rgba(255, 235, 238, 0.95) !important;
            color: #c62828 !important;
            border-left: 4px solid var(--error-color) !important;
        }
        
        [data-testid="stSidebar"] .stSuccess *,
        [data-testid="stSidebar"] .stError * {
            color: inherit !important;
        }
        
        /* Premium Expander */
        .streamlit-expanderHeader {
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%) !important;
            border-radius: 10px !important;
            color: var(--primary-color) !important;
            font-weight: 600 !important;
            padding: 1rem 1.25rem !important;
            border: 1px solid var(--border-color) !important;
            transition: all 0.3s ease !important;
        }
        
        .streamlit-expanderHeader:hover {
            background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%) !important;
            border-color: var(--accent-color) !important;
        }
        
        /* Professional Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 2px solid var(--border-color);
            padding-bottom: 0;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: transparent !important;
            border-radius: 10px 10px 0 0 !important;
            padding: 0.875rem 1.75rem !important;
            color: var(--text-secondary) !important;
            font-weight: 600 !important;
            border: none !important;
            transition: all 0.3s ease !important;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background: rgba(66, 165, 245, 0.1) !important;
            color: var(--primary-color) !important;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-light) 100%) !important;
            color: white !important;
            box-shadow: var(--shadow-md) !important;
        }
        
        /* Premium Form styling */
        .stForm {
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%) !important;
            padding: 2rem !important;
            border-radius: 16px !important;
            box-shadow: var(--shadow-md) !important;
            border: 1px solid var(--border-color) !important;
        }
        
        /* Professional Section Dividers */
        hr {
            border: none !important;
            height: 2px !important;
            background: linear-gradient(90deg, transparent, var(--accent-color), transparent) !important;
            margin: 2.5rem 0 !important;
        }
        
        /* Download Button */
        .stDownloadButton button {
            background: linear-gradient(135deg, var(--success-color) 0%, #66bb6a 100%) !important;
            color: white !important;
            font-weight: 600 !important;
            border-radius: 10px !important;
            padding: 0.75rem 1.5rem !important;
            box-shadow: var(--shadow-md) !important;
            transition: all 0.3s ease !important;
        }
        
        .stDownloadButton button:hover {
            transform: translateY(-2px) !important;
            box-shadow: var(--shadow-lg) !important;
            background: linear-gradient(135deg, #388e3c 0%, #4caf50 100%) !important;
        }
        
        /* Professional Selectbox */
        .stSelectbox > div > div {
            border-radius: 10px !important;
            border: 2px solid var(--border-color) !important;
        }
        
        /* Checkbox styling */
        .stCheckbox {
            padding: 0.5rem 0 !important;
        }
        
        .stCheckbox label {
            font-weight: 500 !important;
            color: var(--text-primary) !important;
        }
        
        /* File uploader */
        [data-testid="stFileUploader"] {
            border-radius: 12px !important;
            border: 2px dashed var(--border-color) !important;
            padding: 1.5rem !important;
            background: #fafbfc !important;
            transition: all 0.3s ease !important;
        }
        
        [data-testid="stFileUploader"]:hover {
            border-color: var(--accent-color) !important;
            background: #f0f7ff !important;
        }
        
        /* Spinner */
        .stSpinner > div {
            border-top-color: var(--accent-color) !important;
        }
        
        /* Progress bar */
        .stProgress > div > div {
            background: linear-gradient(90deg, var(--primary-color), var(--accent-color)) !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    settings = logic.get_settings()
    
    # Authentication UI - Modern Professional Login
    if st.session_state.user is None:
        # Inject CSS using components for better control
        import streamlit.components.v1 as components
        import time
        
        components.html(f"""
        <style>
        /* === HIDE STREAMLIT UI === */
        #MainMenu, footer, header {{visibility: hidden !important;}}
        [data-testid="stSidebar"], [data-testid="stDecoration"] {{display: none !important;}}
        [data-testid="stToolbar"] {{display: none !important;}}
        
        /* Full Screen Background */
        .stApp {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            font-family: 'Inter', sans-serif !important;
        }}
        
        .main {{
            background: transparent !important;
            padding: 0 !important;
        }}
        
        .block-container,
        [data-testid="stAppViewContainer"] > section > div,
        .main .block-container {{
            max-width: 420px !important;
            margin: 0 auto !important;
            padding: 2rem 1rem !important;
            min-height: 100vh !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
        }}
        
        /* Login Card with Glass Effect */
        .login-card {{
            background: rgba(255, 255, 255, 0.12) !important;
            backdrop-filter: blur(20px) !important;
            -webkit-backdrop-filter: blur(20px) !important;
            border-radius: 24px !important;
            padding: 3rem 2.5rem !important;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3), 
                       0 0 0 1px rgba(255, 255, 255, 0.2) inset !important;
            animation: fadeInUp 0.6s ease-out !important;
        }}
        
        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        /* Logo */
        .login-logo {{
            width: 80px !important;
            height: 80px !important;
            background: white !important;
            border-radius: 20px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            margin: 0 auto 1.5rem !important;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2) !important;
        }}
        
        /* Title */
        .login-title {{
            color: white !important;
            font-size: 1.75rem !important;
            font-weight: 700 !important;
            text-align: center !important;
            margin: 0 0 0.5rem 0 !important;
            text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2) !important;
        }}
        
        .login-subtitle {{
            color: rgba(255, 255, 255, 0.9) !important;
            font-size: 0.9rem !important;
            text-align: center !important;
            margin: 0 0 2rem 0 !important;
        }}
        
        /* Input Fields */
        .stTextInput input,
        .stTextInput > div > div > input,
        input[type="text"],
        input[type="password"] {{
            background: rgba(255, 255, 255, 0.95) !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 0.9rem 1rem !important;
            font-size: 0.95rem !important;
            color: #2d3748 !important;
            font-weight: 500 !important;
            transition: all 0.3s ease !important;
        }}
        
        .stTextInput input:focus,
        .stTextInput > div > div > input:focus,
        input[type="text"]:focus,
        input[type="password"]:focus {{
            background: white !important;
            box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.3) !important;
            transform: translateY(-2px) !important;
            outline: none !important;
        }}
        
        .stTextInput input::placeholder,
        .stTextInput > div > div > input::placeholder {{
            color: #a0aec0 !important;
        }}
        
        .stTextInput label,
        .stTextInput > label,
        label {{
            color: white !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
            margin-bottom: 0.5rem !important;
            text-shadow: 0 1px 3px rgba(0, 0, 0, 0.2) !important;
        }}
        
        /* Login Button */
        .stButton button,
        .stButton > button,
        button[kind="primary"],
        button[type="submit"] {{
            width: 100% !important;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 0.9rem !important;
            font-size: 0.95rem !important;
            font-weight: 700 !important;
            letter-spacing: 0.5px !important;
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4) !important;
            transition: all 0.3s ease !important;
            margin-top: 1.5rem !important;
            cursor: pointer !important;
        }}
        
        .stButton button:hover,
        .stButton > button:hover,
        button[kind="primary"]:hover,
        button[type="submit"]:hover {{
            transform: translateY(-2px) !important;
            box-shadow: 0 12px 30px rgba(102, 126, 234, 0.5) !important;
        }}
        
        /* Alerts */
        .stAlert {{
            border-radius: 12px !important;
            margin-top: 1rem !important;
            border: none !important;
            backdrop-filter: blur(10px) !important;
        }}
        
        /* Footer */
        .login-footer {{
            text-align: center !important;
            margin-top: 2rem !important;
            padding-top: 1.5rem !important;
            border-top: 1px solid rgba(255, 255, 255, 0.2) !important;
            color: rgba(255, 255, 255, 0.8) !important;
            font-size: 0.8rem !important;
        }}
        </style>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        """, height=0)
        
        # Login Card Header
        st.markdown("""
            <div class="login-card">
                <div class="login-logo">
                    <svg width="40" height="40" viewBox="0 0 50 50" fill="none">
                        <path d="M25 5L45 15V35L25 45L5 35V15L25 5Z" fill="#667eea" opacity="0.15" stroke="#667eea" stroke-width="2"/>
                        <circle cx="25" cy="25" r="6" fill="#667eea"/>
                    </svg>
                </div>
                <h1 class="login-title">EL HEKMA ENGINEERING OFFICE</h1>
                <p class="login-subtitle">Medical Equipment Management System</p>
        """, unsafe_allow_html=True)
        
        # Login Form inside Card
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("👤 Username", placeholder="Enter your username")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                if not username or not password:
                    st.error("⚠️ Please fill in all fields")
                else:
                    conn = db.get_connection()
                    cur = conn.cursor()
                    cur.execute("SELECT id, username, password, role FROM users WHERE username = ?", (username,))
                    row = cur.fetchone()
                    
                    if row and verify_password(password, row["password"]):
                        # Check if last_login column exists before updating
                        cur.execute("PRAGMA table_info(users)")
                        columns = {col["name"] for col in cur.fetchall()}
                        if "last_login" in columns:
                            cur.execute("UPDATE users SET last_login = datetime('now') WHERE id = ?", (row["id"],))
                            conn.commit()
                        
                        st.session_state.user = {
                            "id": row["id"],
                            "username": row["username"],
                            "role": row["role"]
                        }
                        
                        # Log login activity
                        db.log_activity(row["id"], row["username"], "login", "User logged in successfully")
                        
                        conn.close()
                        st.success("✅ Login successful! Redirecting...")
                        st.rerun()
                    else:
                        conn.close()
                        st.error("❌ Invalid credentials. Please check your username and password.")
        
        # Professional Footer
        current_year = datetime.now().year
        st.markdown(f"""
                <div class="login-footer">
                    <p>🔒 Secure Enterprise System</p>
                    <p>© {current_year} EL HEKMA ENGINEERING OFFICE Co. • All Rights Reserved</p>
                    <p style="margin-top: 0.5rem; font-size: 0.75rem; opacity: 0.7;">Version 3.0 • Powered by Advanced Technology</p>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        st.stop()
    
    # User is logged in - Professional Sidebar Header
    st.sidebar.markdown("""
        <div style="text-align: center; padding: 1.5rem 0.5rem; margin-bottom: 1rem;">
            <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: linear-gradient(135deg, #ffffff 0%, #e3f2fd 100%); border-radius: 50%; display: flex; align-items: center; justify-content: center; box-shadow: 0 8px 20px rgba(0,0,0,0.15);">
                <svg width="30" height="30" viewBox="0 0 50 50" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M25 10L40 17.5V32.5L25 40L10 32.5V17.5L25 10Z" stroke="#1A237E" stroke-width="2.5" stroke-linejoin="round"/>
                    <circle cx="25" cy="25" r="3" fill="#42A5F5"/>
                </svg>
            </div>
            <h3 style="color: white; margin: 0; font-size: 1.3rem; font-weight: 700; letter-spacing: 0.5px; text-shadow: 0 2px 8px rgba(0,0,0,0.2);">HEO SYSTEM</h3>
            <p style="color: rgba(255,255,255,0.85); font-size: 0.8rem; margin: 0.5rem 0 0 0; font-weight: 500;">Invoice Management</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown(f"""
        <div style="background: rgba(255,255,255,0.12); padding: 1rem; border-radius: 12px; margin-bottom: 1.5rem; border: 1px solid rgba(255,255,255,0.2);">
            <div style="display: flex; align-items: center; gap: 0.75rem;">
                <div style="width: 40px; height: 40px; background: linear-gradient(135deg, #4caf50 0%, #66bb6a 100%); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.2rem;">
                    👤
                </div>
                <div style="flex: 1;">
                    <div style="color: white; font-weight: 700; font-size: 0.95rem;">{st.session_state.user['username']}</div>
                    <div style="color: rgba(255,255,255,0.8); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px;">{get_role_display_name(st.session_state.user['role'])}</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()
    
    st.sidebar.markdown("<hr style='margin: 1.5rem 0; border: none; border-top: 1px solid rgba(255,255,255,0.2);'>", unsafe_allow_html=True)
    
    ui.render_header(settings)
    page = ui.sidebar_menu()

    # Get user role
    user_role = st.session_state.user.get('role', 'agent')

    # Dashboard routing based on role
    if page == "Dashboard":
        page_dashboard(settings)
    elif page == "My Dashboard":
        page_my_dashboard(settings, user_role)
    elif page == "Inventory Dashboard":
        page_inventory_dashboard(settings)
    
    # Create Invoice - IMPORTANT for Sales!
    elif page == "Create Invoice":
        page_create_invoice(settings)
    
    # Invoices
    elif page == "Invoices":
        page_invoices(settings)
    elif page == "My Invoices":
        page_my_invoices(settings)
    
    # Products - Split into two pages
    elif page == "Products Inventory":
        page_products_inventory(settings)
    
    elif page == "Manage Products":
        page_manage_products(settings)
    
    # Products (Legacy route for backward compatibility)
    elif page == "Products":
        page_products_inventory(settings)
    
    # Clients
    elif page == "Clients":
        page_clients(settings)
    
    # Purchase Orders
    elif page == "Purchase Orders":
        page_purchase_orders(settings)
    
    # Stock Reports
    elif page == "Stock Reports":
        page_stock_reports(settings)
    
    # Sales Reports (Admin only)
    elif page == "Sales Reports":
        page_sales_reports(settings)
    
    # User Management
    elif page == "User Management":
        page_user_management(settings)
    
    # Manage Roles (NEW)
    elif page == "Manage Roles":
        page_manage_roles(settings)
    
    # Activity Logs
    elif page == "Activity Logs":
        page_activity_logs(settings)
    
    # Settings
    elif page == "Settings":
        page_settings(settings)


def page_dashboard(settings: Dict[str, Any]) -> None:
    # Modern Dashboard Styles and Header
    st.markdown("""
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
        <style>
        @keyframes slideInDown {
            from { opacity: 0; transform: translateY(-20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes scaleIn {
            from { opacity: 0; transform: scale(0.95); }
            to { opacity: 1; transform: scale(1); }
        }
        .dashboard-header {
            background: linear-gradient(135deg, #1a237e 0%, #283593 50%, #3949ab 100%);
            padding: 2.5rem 2rem;
            border-radius: 20px;
            margin-bottom: 2.5rem;
            box-shadow: 0 15px 40px rgba(26, 35, 126, 0.3);
            animation: slideInDown 0.6s ease-out;
            position: relative;
            overflow: hidden;
        }
        .dashboard-header::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -20%;
            width: 400px;
            height: 400px;
            background: radial-gradient(circle, rgba(66, 165, 245, 0.2), transparent 70%);
            animation: headerPulse 4s ease-in-out infinite;
        }
        @keyframes headerPulse {
            0%, 100% { transform: scale(1); opacity: 0.5; }
            50% { transform: scale(1.1); opacity: 0.8; }
        }
        .dashboard-header h1 {
            font-family: 'Inter', sans-serif !important;
            font-size: 2.25rem !important;
            font-weight: 800 !important;
            color: white !important;
            margin: 0 0 0.75rem 0 !important;
            letter-spacing: -0.5px;
            text-shadow: 0 3px 10px rgba(0,0,0,0.2);
            position: relative;
            z-index: 1;
        }
        .dashboard-header p {
            font-family: 'Inter', sans-serif;
            font-size: 1.05rem;
            color: rgba(255, 255, 255, 0.95);
            margin: 0;
            font-weight: 500;
            letter-spacing: 0.3px;
            position: relative;
            z-index: 1;
        }
        .dashboard-header-date {
            position: absolute;
            top: 2rem;
            right: 2rem;
            background: rgba(255,255,255,0.15);
            padding: 0.5rem 1rem;
            border-radius: 8px;
            color: white;
            font-size: 0.9rem;
            font-weight: 600;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
        }
        .stat-card {
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
            border-radius: 18px;
            padding: 2rem 1.75rem;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            animation: scaleIn 0.5s ease-out;
            border: 1px solid rgba(0, 0, 0, 0.06);
            position: relative;
            overflow: hidden;
        }
        .stat-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 5px;
            height: 100%;
            background: var(--card-color);
            transition: all 0.3s ease;
        }
        .stat-card::after {
            content: '';
            position: absolute;
            top: 50%;
            right: -50px;
            width: 150px;
            height: 150px;
            background: var(--card-color);
            opacity: 0.05;
            border-radius: 50%;
            transform: translateY(-50%);
            transition: all 0.4s ease;
        }
        .stat-card:hover {
            transform: translateY(-10px) scale(1.03);
            box-shadow: 0 16px 32px rgba(0, 0, 0, 0.18);
        }
        .stat-card:hover::before {
            width: 10px;
        }
        .stat-card:hover::after {
            right: -20px;
            opacity: 0.08;
        }
        .stat-card-icon {
            width: 56px;
            height: 56px;
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
            margin-bottom: 1.25rem;
            background: var(--card-color);
            color: white;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            position: relative;
            z-index: 1;
        }
        .stat-card-number {
            font-family: 'Inter', sans-serif;
            font-size: 2.75rem;
            font-weight: 800;
            color: #1a202c;
            margin: 0.5rem 0;
            line-height: 1;
            position: relative;
            z-index: 1;
        }
        .stat-card-label {
            font-family: 'Inter', sans-serif;
            font-size: 0.9rem;
            font-weight: 600;
            color: #718096;
            position: relative;
            z-index: 1;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .gradient-card {
            border-radius: 16px;
            padding: 1.5rem;
            color: white;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            animation: fadeInUp 0.6s ease-out;
            position: relative;
            overflow: hidden;
        }
        .gradient-card::after {
            content: '';
            position: absolute;
            top: -50%;
            right: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
            opacity: 0;
            transition: opacity 0.3s ease;
        }
        .gradient-card:hover {
            transform: translateY(-8px) scale(1.02);
            box-shadow: 0 16px 32px rgba(0, 0, 0, 0.25);
        }
        .gradient-card:hover::after {
            opacity: 1;
        }
        .gradient-card-number {
            font-family: 'Inter', sans-serif;
            font-size: 3rem;
            font-weight: 700;
            margin: 0.5rem 0;
            text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        .gradient-card-label {
            font-family: 'Inter', sans-serif;
            font-size: 1rem;
            font-weight: 500;
            opacity: 0.95;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .gradient-card-icon {
            font-size: 2.5rem;
            opacity: 0.2;
            position: absolute;
            right: 1rem;
            top: 1rem;
        }
        .invoice-table {
            background: white;
            border-radius: 20px;
            overflow: hidden;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
            animation: fadeInUp 0.8s ease-out;
            border: 1px solid rgba(0, 0, 0, 0.06);
        }
        .table-header {
            font-family: 'Inter', sans-serif;
            font-size: 1.4rem;
            font-weight: 700;
            color: #1a237e;
            padding: 2rem 1.75rem;
            border-bottom: 3px solid #e3f2fd;
            background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
            position: relative;
        }
        .table-header::after {
            content: '';
            position: absolute;
            bottom: -3px;
            left: 0;
            width: 80px;
            height: 3px;
            background: linear-gradient(90deg, #1a237e, #42a5f5);
        }
        .status-badge {
            display: inline-block;
            padding: 0.5rem 1rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 700;
            font-family: 'Inter', sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
            transition: all 0.3s ease;
        }
        .status-badge:hover {
            transform: scale(1.05);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }
        .status-pending { 
            background: linear-gradient(135deg, #E9D5FF 0%, #DDD6FE 100%); 
            color: #6B21A8;
            border: 1px solid #C4B5FD;
        }
        .status-paid { 
            background: linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%); 
            color: #065F46;
            border: 1px solid #6EE7B7;
        }
        .status-cancelled { 
            background: linear-gradient(135deg, #FED7D7 0%, #FCA5A5 100%); 
            color: #991B1B;
            border: 1px solid #F87171;
        }
        .modern-table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            font-family: 'Inter', sans-serif;
        }
        .modern-table thead {
            background: linear-gradient(135deg, #1a237e 0%, #283593 50%, #3949ab 100%);
            box-shadow: 0 4px 12px rgba(26, 35, 126, 0.2);
        }
        .modern-table th {
            padding: 1.5rem 1.75rem;
            text-align: left;
            font-weight: 700;
            font-size: 0.85rem;
            color: white !important;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            border: none;
            position: sticky;
            top: 0;
            z-index: 10;
            text-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }
        .modern-table th:first-child {
            border-top-left-radius: 0;
        }
        .modern-table th:last-child {
            border-top-right-radius: 0;
        }
        .modern-table td {
            padding: 1.25rem 1.5rem;
            border-bottom: 1px solid #e8ecef;
            font-size: 0.95rem;
            color: #2d3748;
            background: white;
        }
        .modern-table tbody tr {
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        }
        .modern-table tbody tr:hover {
            background: #f8faff !important;
            box-shadow: 0 4px 12px rgba(56, 128, 250, 0.1);
            transform: translateX(4px);
        }
        .modern-table tbody tr:hover td {
            background: #f8faff;
        }
        .modern-table tbody tr:last-child td:first-child {
            border-bottom-left-radius: 16px;
        }
        .modern-table tbody tr:last-child td:last-child {
            border-bottom-right-radius: 16px;
        }
        .invoice-number {
            font-weight: 700;
            color: #1a237e;
            font-size: 0.95rem;
            letter-spacing: 0.5px;
        }
        .modern-table td:nth-child(3) {
            font-weight: 600;
            color: #183475;
            font-size: 1.05rem;
        }
        
        /* Professional Section Headers */
        .section-header {
            font-family: 'Inter', sans-serif;
            font-size: 1.5rem;
            font-weight: 700;
            color: #1a237e;
            margin: 2.5rem 0 1.5rem 0;
            padding-bottom: 0.75rem;
            border-bottom: 3px solid #e3f2fd;
            position: relative;
            letter-spacing: -0.3px;
        }
        .section-header::after {
            content: '';
            position: absolute;
            bottom: -3px;
            left: 0;
            width: 60px;
            height: 3px;
            background: linear-gradient(90deg, #1a237e, #42a5f5);
        }
        .section-header-icon {
            display: inline-block;
            margin-right: 0.75rem;
            font-size: 1.4rem;
            vertical-align: middle;
        }
        </style>
    """, unsafe_allow_html=True)

    # Initialize filter state
    if "dashboard_type_filter" not in st.session_state:
        st.session_state.dashboard_type_filter = "All"
    if "dashboard_status_filter" not in st.session_state:
        st.session_state.dashboard_status_filter = "All"
    
    all_invoices = logic.list_invoices()
    
    # Filter invoices by role
    invoices = filter_invoices_by_role(all_invoices)

    # Calculate detailed metrics by invoice type
    quotation_count = sum(1 for inv in invoices if inv.get("invoice_type") == "Quotation Request")
    commercial_count = sum(1 for inv in invoices if inv.get("invoice_type") == "Commercial Invoice")
    proforma_count = sum(1 for inv in invoices if inv.get("invoice_type") == "Proforma Invoice")
    
    # Calculate status metrics
    pending_count = sum(1 for inv in invoices if inv.get("status") == "Pending")
    paid_count = sum(1 for inv in invoices if inv.get("status") == "Paid")
    cancelled_count = sum(1 for inv in invoices if inv.get("status") == "Cancelled")
    total_revenue = sum(inv.get("total", 0) for inv in invoices if inv.get("status") == "Paid")
    
    # Top row - Invoice Types (Clickable)
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Invoice Types Overview</h3>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button(f"📝\n\n**Quotation Requests**\n\n# {quotation_count}", key="dash_quotation", use_container_width=True):
            st.session_state.dashboard_type_filter = "Quotation Request"
            st.session_state.dashboard_status_filter = "All"
    
    with col2:
        if st.button(f"💼\n\n**Commercial Invoices**\n\n# {commercial_count}", key="dash_commercial", use_container_width=True):
            st.session_state.dashboard_type_filter = "Commercial Invoice"
            st.session_state.dashboard_status_filter = "All"
    
    with col3:
        if st.button(f"📄\n\n**Proforma Invoices**\n\n# {proforma_count}", key="dash_proforma", use_container_width=True):
            st.session_state.dashboard_type_filter = "Proforma Invoice"
            st.session_state.dashboard_status_filter = "All"

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Second row - Status Overview (Clickable)
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📈</span>Status Overview</h3>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button(f"⏳\n\n**Pending**\n\n# {pending_count}", key="dash_pending", use_container_width=True):
            st.session_state.dashboard_type_filter = "All"
            st.session_state.dashboard_status_filter = "Pending"
    
    with col2:
        if st.button(f"✓\n\n**Paid**\n\n# {paid_count}", key="dash_paid", use_container_width=True):
            st.session_state.dashboard_type_filter = "All"
            st.session_state.dashboard_status_filter = "Paid"
    
    with col3:
        if st.button(f"✗\n\n**Cancelled**\n\n# {cancelled_count}", key="dash_cancelled", use_container_width=True):
            st.session_state.dashboard_type_filter = "All"
            st.session_state.dashboard_status_filter = "Cancelled"
    
    with col4:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #005DFF 0%, #0047CC 100%); animation-delay: 0.7s;">
                <div class="gradient-card-icon">💰</div>
                <div class="gradient-card-label">Total Revenue</div>
                <div class="gradient-card-number">${total_revenue:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # If Agent role, show personal breakdown
    if st.session_state.user["role"] == "agent":
        st.markdown('<h3 class="section-header"><span class="section-header-icon">👤</span>Your Performance</h3>', unsafe_allow_html=True)
        
        # Calculate agent-specific metrics by type and status
        agent_quot_pending = sum(1 for inv in invoices if inv.get("invoice_type") == "Quotation Request" and inv.get("status") == "Pending")
        agent_quot_paid = sum(1 for inv in invoices if inv.get("invoice_type") == "Quotation Request" and inv.get("status") == "Paid")
        agent_quot_cancelled = sum(1 for inv in invoices if inv.get("invoice_type") == "Quotation Request" and inv.get("status") == "Cancelled")
        
        agent_comm_pending = sum(1 for inv in invoices if inv.get("invoice_type") == "Commercial Invoice" and inv.get("status") == "Pending")
        agent_comm_paid = sum(1 for inv in invoices if inv.get("invoice_type") == "Commercial Invoice" and inv.get("status") == "Paid")
        agent_comm_cancelled = sum(1 for inv in invoices if inv.get("invoice_type") == "Commercial Invoice" and inv.get("status") == "Cancelled")
        
        agent_prof_pending = sum(1 for inv in invoices if inv.get("invoice_type") == "Proforma Invoice" and inv.get("status") == "Pending")
        agent_prof_paid = sum(1 for inv in invoices if inv.get("invoice_type") == "Proforma Invoice" and inv.get("status") == "Paid")
        agent_prof_cancelled = sum(1 for inv in invoices if inv.get("invoice_type") == "Proforma Invoice" and inv.get("status") == "Cancelled")
        
        # Display in a table
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
                <div style="background: white; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                    <h4 style="color: #183475; margin-bottom: 1rem;">Quotation Requests</h4>
                    <p style="margin: 0.5rem 0;">⏳ Pending: <strong>{}</strong></p>
                    <p style="margin: 0.5rem 0;">✓ Paid: <strong>{}</strong></p>
                    <p style="margin: 0.5rem 0;">✗ Cancelled: <strong>{}</strong></p>
                </div>
            """.format(agent_quot_pending, agent_quot_paid, agent_quot_cancelled), unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown("""
                <div style="background: white; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                    <h4 style="color: #183475; margin-bottom: 1rem;">Commercial Invoices</h4>
                    <p style="margin: 0.5rem 0;">⏳ Pending: <strong>{}</strong></p>
                    <p style="margin: 0.5rem 0;">✓ Paid: <strong>{}</strong></p>
                    <p style="margin: 0.5rem 0;">✗ Cancelled: <strong>{}</strong></p>
                </div>
            """.format(agent_comm_pending, agent_comm_paid, agent_comm_cancelled), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div style="background: white; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                    <h4 style="color: #183475; margin-bottom: 1rem;">Proforma Invoices</h4>
                    <p style="margin: 0.5rem 0;">⏳ Pending: <strong>{}</strong></p>
                    <p style="margin: 0.5rem 0;">✓ Paid: <strong>{}</strong></p>
                    <p style="margin: 0.5rem 0;">✗ Cancelled: <strong>{}</strong></p>
                </div>
            """.format(agent_prof_pending, agent_prof_paid, agent_prof_cancelled), unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #183475 0%, #3880fa 100%); padding: 1.5rem; border-radius: 12px; color: white; text-align: center;">
                    <h4 style="color: white; margin-bottom: 0.5rem;">Your Total Revenue</h4>
                    <h2 style="color: white; margin: 0; font-size: 2.5rem;">${total_revenue:,.0f}</h2>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Visualizations Section
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Analytics & Insights</h3>', unsafe_allow_html=True)
    
    # Create two columns for charts
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        # Invoice Types Chart
        import plotly.graph_objects as go
        
        type_data = {
            'Quotation Request': quotation_count,
            'Commercial Invoice': commercial_count,
            'Proforma Invoice': proforma_count
        }
        
        fig_types = go.Figure(data=[go.Pie(
            labels=list(type_data.keys()),
            values=list(type_data.values()),
            hole=0.4,
            marker=dict(colors=['#667eea', '#11998e', '#f093fb']),
            textinfo='label+percent',
            textposition='outside'
        )])
        
        fig_types.update_layout(
            title="Invoice Types Distribution",
            showlegend=False,
            height=300,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        
        st.plotly_chart(fig_types, use_container_width=True)
    
    with col_chart2:
        # Status Chart
        status_data = {
            'Pending': pending_count,
            'Paid': paid_count,
            'Cancelled': cancelled_count
        }
        
        fig_status = go.Figure(data=[go.Bar(
            x=list(status_data.keys()),
            y=list(status_data.values()),
            marker=dict(color=['#6C63FF', '#00C17C', '#FF6A3D']),
            text=list(status_data.values()),
            textposition='outside'
        )])
        
        fig_status.update_layout(
            title="Invoice Status Overview",
            showlegend=False,
            height=300,
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis_title="Status",
            yaxis_title="Count"
        )
        
        st.plotly_chart(fig_status, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Filtered Invoices Section
    col_title, col_reset, col_export = st.columns([3, 1, 1])
    with col_title:
        filter_text = ""
        if st.session_state.dashboard_type_filter != "All":
            filter_text = f" - {st.session_state.dashboard_type_filter}"
        if st.session_state.dashboard_status_filter != "All":
            filter_text += f" ({st.session_state.dashboard_status_filter})"
        
        st.markdown(f"""
            <div style="margin-bottom: 1.5rem;">
                <h2 style="font-family: 'Inter', sans-serif; font-size: 1.5rem; font-weight: 600; color: #183475; margin: 0;">
                    Invoices {filter_text}
                </h2>
                <p style="font-family: 'Inter', sans-serif; font-size: 0.9rem; color: #718096; margin: 0.5rem 0 0 0;">
                    Click on any card above to filter invoices
                </p>
            </div>
        """, unsafe_allow_html=True)
    
    with col_reset:
        if st.button("🔄 Reset Filter", use_container_width=True):
            st.session_state.dashboard_type_filter = "All"
            st.session_state.dashboard_status_filter = "All"
            st.rerun()
    
    with col_export:
        pass  # Will add export button after filtering
    
    # Apply filters
    filtered_invoices = invoices.copy()
    
    if st.session_state.dashboard_type_filter != "All":
        filtered_invoices = [inv for inv in filtered_invoices if inv.get("invoice_type") == st.session_state.dashboard_type_filter]
    
    if st.session_state.dashboard_status_filter != "All":
        filtered_invoices = [inv for inv in filtered_invoices if inv.get("status") == st.session_state.dashboard_status_filter]
    
    # Show export button with filtered data
    with col_export:
        if filtered_invoices:
            import io
            csv_buffer = io.StringIO()
            csv_buffer.write("Invoice Number,Client,Created By,Total,Currency,Status,Type,Date\n")
            for inv in filtered_invoices:
                created_by = inv.get("created_by_username", "N/A")
                csv_buffer.write(f'"{inv.get("invoice_number","")}","{inv.get("client_name","")}","{created_by}",{inv.get("total",0)},"{inv.get("currency","")}","{inv.get("status","")}","{inv.get("invoice_type","")}","{inv.get("created_at","")}"\n')
            
            csv_data = csv_buffer.getvalue()
            st.download_button(
                label="📥 Export",
                data=csv_data,
                file_name=f"invoices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                key="export_dashboard_csv",
                use_container_width=True
            )
    
    if not filtered_invoices:
        st.info("📭 No invoices match your filter criteria. Try resetting the filter.")
        return

    # Display filtered invoices in modern table format
    display_invoices = sorted(filtered_invoices, key=lambda x: x.get("created_at", ""), reverse=True)[:20]
    
    # Build table rows with Created By information
    rows_html = ""
    for inv in display_invoices:
        status = inv.get("status", "Pending")
        status_class = f"status-{status.lower()}"
        
        # Get invoice type icon
        inv_type = inv.get('invoice_type', 'Commercial Invoice')
        type_icon = '📋' if inv_type == 'Quotation Request' else '📄' if inv_type == 'Commercial Invoice' else '📃'
        
        # Get created by username
        created_by = inv.get("created_by_username", "N/A")
        
        rows_html += f"""<tr>
<td><span class="invoice-number">{type_icon} {inv['invoice_number']}</span></td>
<td>{inv['client_name']}</td>
<td>{created_by}</td>
<td><strong>{inv['total']:.2f}</strong></td>
<td>{inv['currency']}</td>
<td><span class="status-badge {status_class}">{status}</span></td>
<td>{inv.get('invoice_type', 'N/A')}</td>
<td>{inv['created_at']}</td>
</tr>"""
    
    # Render complete table with Created By column
    st.markdown(f"""<div class="invoice-table">
<table class="modern-table">
<thead>
<tr>
<th>INVOICE #</th>
<th>CLIENT</th>
<th>CREATED BY</th>
<th>TOTAL</th>
<th>CURRENCY</th>
<th>STATUS</th>
<th>TYPE</th>
<th>DATE</th>
</tr>
</thead>
<tbody>
{rows_html}
</tbody>
</table>
</div>""", unsafe_allow_html=True)


def page_products_inventory(settings: Dict[str, Any]) -> None:
    """Products Inventory - View only page with statistics and product list"""
    st.markdown("# 📋 Products Inventory")
    st.markdown("---")
    
    # Check for low stock and show notifications
    low_stock = db.check_low_stock_and_notify()
    notifications = db.get_unread_notifications()
    
    if notifications:
        st.markdown('<h3 class="section-header"><span class="section-header-icon">🔔</span>Stock Alerts</h3>', unsafe_allow_html=True)
        for notif in notifications:
            col1, col2 = st.columns([4, 1])
            with col1:
                if notif["notification_type"] == "LOW_STOCK":
                    st.warning(notif["message"])
            with col2:
                if st.button("Mark Read", key=f"notif_{notif['id']}"):
                    db.mark_notification_as_read(notif["id"])
                    st.rerun()
        st.markdown("---")
    
    # Search and filters
    col_search, col_filter1, col_filter2 = st.columns([2, 1, 1])
    with col_search:
        search = st.text_input("🔍 Search products", placeholder="Search by name, code, or SKU")
    with col_filter1:
        category_filter = st.selectbox("Category", ["All", "Diagnostic Equipment", "Surgical Instruments", "Monitoring Devices", "Laboratory Equipment", "Consumables", "PPE", "Other"])
    with col_filter2:
        origin_filter = st.selectbox("Origin", ["All", "Local", "Imported"])
    
    products = logic.list_products(search=search if search else None)
    
    # Apply filters
    if category_filter != "All":
        products = [p for p in products if p.get("category") == category_filter]
    if origin_filter != "All":
        products = [p for p in products if p.get("origin") == origin_filter]

    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Inventory Summary</h3>', unsafe_allow_html=True)
    
    # Summary cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                <div class="gradient-card-icon">📦</div>
                <div class="gradient-card-label">Total Products</div>
                <div class="gradient-card-number">{len(products)}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        total_stock = sum(p.get("quantity_in_stock", 0) for p in products)
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);">
                <div class="gradient-card-icon">📈</div>
                <div class="gradient-card-label">Total Stock Units</div>
                <div class="gradient-card-number">{total_stock:.0f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        low_stock_count = sum(1 for p in products if p.get("quantity_in_stock", 0) < p.get("min_stock_level", 100))
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
                <div class="gradient-card-icon">⚠️</div>
                <div class="gradient-card-label">Low Stock Items</div>
                <div class="gradient-card-number">{low_stock_count}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        total_value = sum(p.get("quantity_in_stock", 0) * p.get("unit_price", 0) for p in products)
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #30cfd0 0%, #330867 100%);">
                <div class="gradient-card-icon">💰</div>
                <div class="gradient-card-label">Total Inventory Value</div>
                <div class="gradient-card-number">${total_value:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Products List
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📦</span>Products List</h3>', unsafe_allow_html=True)
    
    if products:
        # Check user role for price visibility
        user_role = st.session_state.user.get("role")
        show_prices = user_role not in ["sales_agent"]
        
        display_rows = []
        for p in products:
            stock_status = "🟢 Good" if p.get("quantity_in_stock", 0) >= p.get("min_stock_level", 100) else "🔴 Low"
            row = {
                "ID": p["id"],
                "Item Code": p.get("item_code") or "-",
                "Name": p["name"],
                "Category": p.get("category") or "-",
                "Origin": p.get("origin") or "-",
                "Manufacturer": p.get("manufacturer") or "-",
                "Unit": p.get("unit") or "pcs",
            }
            
            if show_prices:
                row["Unit Price"] = f"${p['unit_price']:.2f}"
            
            row.update({
                "Stock": f"{p.get('quantity_in_stock', 0):.0f}",
                "Min Level": f"{p.get('min_stock_level', 100):.0f}",
                "Status": stock_status,
                "Active": "✓" if p.get("is_active") else "✗",
            })
            
            display_rows.append(row)
        
        if not show_prices:
            st.info("ℹ️ Price information is hidden for your role.")
        
        st.dataframe(display_rows, use_container_width=True, hide_index=True)
    else:
        st.info("No products found.")
    
    # Quick Actions
    user_role = st.session_state.user.get("role")
    if user_role not in ["viewer", "sales_agent"]:
        st.markdown("---")
        st.info("💡 **Need to add or edit products?** Go to **Manage Products** page from the sidebar.")


def page_manage_products(settings: Dict[str, Any]) -> None:
    """Manage Products - Add, Edit, Delete products and manage barcodes"""
    st.markdown("# ➕ Manage Products")
    st.markdown("### Add, Edit, and Manage Your Inventory")
    st.markdown("---")
    
    # Check if viewer or sales_agent role (read-only)
    user_role = st.session_state.user.get("role")
    if user_role in ["viewer", "sales_agent"]:
        st.warning("⚠️ You don't have permission to manage products.")
        st.info("View products in the **Products Inventory** page.")
        return
    
    # Get products list
    products = logic.list_products()
    
    # Medical categories
    MEDICAL_CATEGORIES = [
        "Diagnostic Equipment",
        "Surgical Instruments", 
        "Monitoring Devices",
        "Laboratory Equipment",
        "Imaging Equipment",
        "Therapeutic Equipment",
        "Consumables",
        "PPE (Personal Protective Equipment)",
        "Patient Care Equipment",
        "Sterilization Equipment",
        "Emergency Equipment",
        "Dental Equipment",
        "Ophthalmology Equipment",
        "Other"
    ]
    
    # Countries list
    COUNTRIES = [
        "USA", "Germany", "Japan", "China", "South Korea", "Switzerland", 
        "Netherlands", "France", "UK", "Italy", "India", "Taiwan", 
        "Singapore", "Malaysia", "Egypt", "Turkey", "UAE", "Saudi Arabia", "Local"
    ]
    
    # Add / Edit Products Section
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📝</span>Add / Edit Product</h3>', unsafe_allow_html=True)
    col_new, col_edit = st.columns(2)
    
    with col_new:
        st.markdown("**➕ Add New Product**")
        with st.form("product_create"):
            col1, col2 = st.columns(2)
            with col1:
                item_code = st.text_input("Item Code *", help="Unique identifier")
                name = st.text_input("Product Name *")
                category = st.selectbox("Category *", MEDICAL_CATEGORIES)
                manufacturer = st.text_input("Manufacturer")
            
            with col2:
                sku = st.text_input("SKU / Model Number")
                origin = st.selectbox("Origin", ["Local", "Imported"])
                country_of_origin = st.selectbox("Country of Origin", COUNTRIES)
                unit = st.selectbox("Unit", ["pcs", "box", "pack", "set", "kit", "vial", "bottle", "roll", "pair"])
            
            desc = st.text_area("Description", height=60)
            
            col3, col4, col5 = st.columns(3)
            with col3:
                unit_price = st.number_input("Unit Price ($) *", min_value=0.0, value=0.0, step=0.01)
            with col4:
                qty = st.number_input("Initial Stock *", min_value=0.0, value=0.0, step=1.0)
            with col5:
                min_stock = st.number_input("Min Stock Level", min_value=0.0, value=100.0, step=10.0)
            
            is_active = st.checkbox("Active", value=True)
            submitted = st.form_submit_button("🎯 Create Product", use_container_width=True)
            
            if submitted:
                if not name or not item_code:
                    st.error("Product Name and Item Code are required.")
                else:
                    from datetime import datetime
                    
                    qr_data = db.generate_qr_code_data(0, item_code, name)
                    
                    product_data = {
                        "name": name,
                        "sku": sku,
                        "item_code": item_code,
                        "description": desc,
                        "category": category,
                        "origin": origin,
                        "manufacturer": manufacturer,
                        "country_of_origin": country_of_origin,
                        "unit": unit,
                        "unit_price": unit_price,
                        "quantity_in_stock": qty,
                        "min_stock_level": min_stock,
                        "qr_code": qr_data,
                        "is_active": is_active,
                        "last_restocked_at": datetime.now().isoformat() if qty > 0 else None
                    }
                    
                    try:
                        product_id = logic.create_product(product_data)
                        
                        if qty > 0:
                            db.add_stock_movement(
                                product_id=product_id,
                                movement_type="IN",
                                quantity=qty,
                                reference_type="INITIAL_STOCK",
                                notes=f"Initial stock entry",
                                created_by=st.session_state.user["id"]
                            )
                        
                        db.log_activity(
                            st.session_state.user["id"],
                            st.session_state.user["username"],
                            "create_product",
                            f"Created product: {name} (Code: {item_code})"
                        )
                        
                        st.success(f"✅ Product created successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
    
    with col_edit:
        st.markdown("**✏️ Edit / Restock Product**")
        if products:
            product_options = {f"{p.get('item_code', p['name'])} - {p['name']} (#{p['id']})": p["id"] for p in products}
            selected_label = st.selectbox("Select product", list(product_options.keys()))
            selected_id = product_options[selected_label]
            product = logic.get_product(selected_id)
            
            if product:
                with st.form("product_edit"):
                    col1, col2 = st.columns(2)
                    with col1:
                        item_code_e = st.text_input("Item Code", value=product.get("item_code") or "", disabled=True)
                        name_e = st.text_input("Name", value=product["name"])
                        category_e = st.selectbox("Category", MEDICAL_CATEGORIES, 
                                                 index=MEDICAL_CATEGORIES.index(product.get("category", "Other")) if product.get("category") in MEDICAL_CATEGORIES else 0)
                        manufacturer_e = st.text_input("Manufacturer", value=product.get("manufacturer") or "")
                    
                    with col2:
                        sku_e = st.text_input("SKU", value=product.get("sku") or "")
                        origin_e = st.selectbox("Origin", ["Local", "Imported"], 
                                               index=["Local", "Imported"].index(product.get("origin", "Local")))
                        country_e = st.selectbox("Country", COUNTRIES, 
                                                index=COUNTRIES.index(product.get("country_of_origin", "Local")) if product.get("country_of_origin") in COUNTRIES else 0)
                        
                        unit_options = ["pcs", "box", "pack", "set", "kit", "vial", "bottle", "roll", "pair"]
                        current_unit = product.get("unit")
                        unit_index = unit_options.index(current_unit) if current_unit and current_unit in unit_options else 0
                        unit_e = st.selectbox("Unit", unit_options, index=unit_index)
                    
                    desc_e = st.text_area("Description", value=product.get("description") or "", height=60)
                    
                    st.markdown("**📦 Stock Management**")
                    col3, col4, col5 = st.columns(3)
                    with col3:
                        unit_price_e = st.number_input("Unit Price ($)", min_value=0.0, value=float(product["unit_price"]), step=0.01)
                    with col4:
                        current_stock = float(product.get("quantity_in_stock", 0))
                        st.metric("Current Stock", f"{current_stock:.0f}")
                        stock_adjustment = st.number_input("Add/Remove Stock", value=0.0, step=1.0, help="+ to add, - to remove")
                    with col5:
                        min_stock_e = st.number_input("Min Stock Level", min_value=0.0, value=float(product.get("min_stock_level", 100)), step=10.0)
                    
                    if stock_adjustment != 0:
                        st.info(f"New stock: {current_stock + stock_adjustment:.0f} units")
                    
                    is_active_e = st.checkbox("Active", value=bool(product.get("is_active", 1)))
                    
                    col_save, col_del = st.columns(2)
                    with col_save:
                        save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True)
                    with col_del:
                        del_btn = st.form_submit_button("🗑️ Delete", use_container_width=True)
                    
                    if save_btn:
                        if not name_e:
                            st.error("Name is required.")
                        else:
                            from datetime import datetime
                            
                            new_quantity = current_stock + stock_adjustment
                            
                            update_data = {
                                "name": name_e,
                                "sku": sku_e,
                                "category": category_e,
                                "origin": origin_e,
                                "manufacturer": manufacturer_e,
                                "country_of_origin": country_e,
                                "unit": unit_e,
                                "unit_price": unit_price_e,
                                "quantity_in_stock": new_quantity,
                                "min_stock_level": min_stock_e,
                                "description": desc_e,
                                "is_active": is_active_e,
                            }
                            
                            if stock_adjustment > 0:
                                update_data["last_restocked_at"] = datetime.now().isoformat()
                            
                            logic.update_product(selected_id, update_data)
                            
                            if stock_adjustment != 0:
                                movement_type = "IN" if stock_adjustment > 0 else "OUT"
                                db.add_stock_movement(
                                    product_id=selected_id,
                                    movement_type=movement_type,
                                    quantity=abs(stock_adjustment),
                                    reference_type="MANUAL_ADJUSTMENT",
                                    notes=f"Manual adjustment by {st.session_state.user['username']}",
                                    created_by=st.session_state.user["id"]
                                )
                            
                            db.log_activity(
                                st.session_state.user["id"],
                                st.session_state.user["username"],
                                "edit_product",
                                f"Updated: {name_e} (Code: {item_code_e})" + (f" - Stock {stock_adjustment:+.0f}" if stock_adjustment != 0 else "")
                            )
                            
                            st.success("✅ Product updated!")
                            st.rerun()
                    
                    if del_btn:
                        db.log_activity(
                            st.session_state.user["id"],
                            st.session_state.user["username"],
                            "delete_product",
                            f"Deleted: {product['name']} (Code: {product.get('item_code')})"
                        )
                        
                        logic.delete_product(selected_id)
                        st.warning("🗑️ Product deleted.")
                        st.rerun()
        else:
            st.info("No products to edit.")
    
    # Barcode Section
    st.markdown("---")
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Barcode Generator</h3>', unsafe_allow_html=True)
    
    if products:
        selected_product_for_barcode = st.selectbox(
            "Select product to generate Barcode",
            options=[f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products],
            key="barcode_selector"
        )
        
        if selected_product_for_barcode:
            selected_idx = [f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products].index(selected_product_for_barcode)
            selected_prod = products[selected_idx]
            
            col_barcode1, col_barcode2 = st.columns([1, 2])
            
            with col_barcode1:
                try:
                    import barcode
                    from barcode.writer import ImageWriter
                    from io import BytesIO
                    
                    barcode_data = selected_prod.get("item_code") or f"PROD{selected_prod['id']:06d}"
                    barcode_data = ''.join(c for c in str(barcode_data) if c.isalnum())
                    
                    if len(barcode_data) < 8:
                        barcode_data = barcode_data.ljust(8, '0')
                    
                    CODE128 = barcode.get_barcode_class('code128')
                    barcode_obj = CODE128(barcode_data, writer=ImageWriter())
                    
                    buffer = BytesIO()
                    barcode_obj.write(buffer, options={
                        'module_width': 0.3,
                        'module_height': 10.0,
                        'quiet_zone': 3,
                        'font_size': 10,
                        'text_distance': 5,
                        'background': 'white',
                        'foreground': 'black',
                    })
                    buffer.seek(0)
                    
                    st.image(buffer, caption=f"Barcode for {selected_prod['name']}", use_container_width=True)
                    st.info(f"📱 **Barcode Value:** `{barcode_data}`")
                    
                    st.download_button(
                        "📥 Download Barcode",
                        data=buffer.getvalue(),
                        file_name=f"BARCODE_{barcode_data}.png",
                        mime="image/png",
                        use_container_width=True
                    )
                    
                except ImportError:
                    st.warning("⚠️ Barcode library not installed.")
                except Exception as e:
                    st.error(f"Error: {e}")
            
            with col_barcode2:
                st.markdown("**Product Information**")
                info_data = {
                    "Item Code": selected_prod.get("item_code", "N/A"),
                    "Name": selected_prod["name"],
                    "Category": selected_prod.get("category", "N/A"),
                    "Manufacturer": selected_prod.get("manufacturer", "N/A"),
                    "Origin": selected_prod.get("origin", "N/A"),
                    "Stock": f"{selected_prod.get('quantity_in_stock', 0):.0f} {selected_prod.get('unit', 'pcs')}",
                    "Unit Price": f"${selected_prod.get('unit_price', 0):.2f}",
                    "Min Level": f"{selected_prod.get('min_stock_level', 100):.0f}",
                }
                
                for key, value in info_data.items():
                    st.markdown(f"**{key}:** {value}")
    else:
        st.info("No products available to generate barcodes.")
    
    # Stock Movement History Section
    st.markdown("---")
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Stock Movement History</h3>', unsafe_allow_html=True)
    
    if products:
        selected_product_history = st.selectbox(
            "Select product to view history",
            options=["All Products"] + [f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products],
            key="history_selector"
        )
        
        conn = db.get_connection()
        cur = conn.cursor()
        
        if selected_product_history == "All Products":
            cur.execute("""
                SELECT sm.*, p.name as product_name, p.item_code, u.username
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                LEFT JOIN users u ON sm.created_by = u.id
                ORDER BY sm.created_at DESC
                LIMIT 100
            """)
        else:
            selected_idx = [f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products].index(selected_product_history)
            selected_prod_id = products[selected_idx]["id"]
            cur.execute("""
                SELECT sm.*, p.name as product_name, p.item_code, u.username
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                LEFT JOIN users u ON sm.created_by = u.id
                WHERE sm.product_id = ?
                ORDER BY sm.created_at DESC
            """, (selected_prod_id,))
        
        movements = [dict(row) for row in cur.fetchall()]
        conn.close()
        
        if movements:
            movement_rows = []
            for m in movements:
                movement_type_icon = "📥" if m["movement_type"] == "IN" else "📤" if m["movement_type"] == "OUT" else "🔄"
                movement_rows.append({
                    "Date": m["created_at"][:16],
                    "Product": f"{m.get('item_code', 'N/A')} - {m['product_name']}",
                    "Type": f"{movement_type_icon} {m['movement_type']}",
                    "Quantity": f"{m['quantity']:.0f}",
                    "Reference": f"{m.get('reference_type', 'N/A')}",
                    "User": m.get("username", "System"),
                    "Notes": m.get("notes", "")[:50]
                })
            
            st.dataframe(movement_rows, use_container_width=True, hide_index=True)
        else:
            st.info("No stock movements recorded yet.")
    else:
        st.info("No products available.")


def page_products(settings: Dict[str, Any]) -> None:
    st.markdown("# 🏥 Medical Equipment & Supplies Management")
    st.markdown("---")
    
    # Check for low stock and show notifications
    low_stock = db.check_low_stock_and_notify()
    notifications = db.get_unread_notifications()
    
    if notifications:
        st.markdown('<h3 class="section-header"><span class="section-header-icon">🔔</span>Stock Alerts</h3>', unsafe_allow_html=True)
        for notif in notifications:
            col1, col2 = st.columns([4, 1])
            with col1:
                if notif["notification_type"] == "LOW_STOCK":
                    st.warning(notif["message"])
            with col2:
                if st.button("Mark Read", key=f"notif_{notif['id']}"):
                    db.mark_notification_as_read(notif["id"])
                    st.rerun()
        st.markdown("---")
    
    # Search and filters
    col_search, col_filter1, col_filter2 = st.columns([2, 1, 1])
    with col_search:
        search = st.text_input("🔍 Search products", placeholder="Search by name, code, or SKU")
    with col_filter1:
        category_filter = st.selectbox("Category", ["All", "Diagnostic Equipment", "Surgical Instruments", "Monitoring Devices", "Laboratory Equipment", "Consumables", "PPE", "Other"])
    with col_filter2:
        origin_filter = st.selectbox("Origin", ["All", "Local", "Imported"])
    
    products = logic.list_products(search=search if search else None)
    
    # Apply filters
    if category_filter != "All":
        products = [p for p in products if p.get("category") == category_filter]
    if origin_filter != "All":
        products = [p for p in products if p.get("origin") == origin_filter]

    st.markdown('<h3 class="section-header"><span class="section-header-icon">📋</span>Products Inventory</h3>', unsafe_allow_html=True)
    
    # Summary cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Products", len(products))
    with col2:
        total_stock = sum(p.get("quantity_in_stock", 0) for p in products)
        st.metric("Total Stock Units", f"{total_stock:.0f}")
    with col3:
        low_stock_count = sum(1 for p in products if p.get("quantity_in_stock", 0) < p.get("min_stock_level", 100))
        st.metric("Low Stock Items", low_stock_count, delta=f"-{low_stock_count}" if low_stock_count > 0 else "0", delta_color="inverse")
    with col4:
        total_value = sum(p.get("quantity_in_stock", 0) * p.get("unit_price", 0) for p in products)
        st.metric("Total Inventory Value", f"${total_value:,.2f}")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if products:
        # Check user role for price visibility
        user_role = st.session_state.user.get("role")
        show_prices = user_role not in ["sales_agent"]  # Hide prices from sales agents
        
        display_rows = []
        for p in products:
            stock_status = "🟢 Good" if p.get("quantity_in_stock", 0) >= p.get("min_stock_level", 100) else "🔴 Low"
            row = {
                "ID": p["id"],
                "Item Code": p.get("item_code") or "-",
                "Name": p["name"],
                "Category": p.get("category") or "-",
                "Origin": p.get("origin") or "-",
                "Manufacturer": p.get("manufacturer") or "-",
                "Country": p.get("country_of_origin") or "-",
                "Unit": p.get("unit") or "pcs",
            }
            
            # Only show price if user has permission
            if show_prices:
                row["Unit Price"] = f"${p['unit_price']:.2f}"
            
            row.update({
                "Stock": f"{p.get('quantity_in_stock', 0):.0f}",
                "Min Level": f"{p.get('min_stock_level', 100):.0f}",
                "Status": stock_status,
                "Active": "✓" if p.get("is_active") else "✗",
            })
            
            display_rows.append(row)
        
        if not show_prices:
            st.info("ℹ️ Price information is hidden for your role. Contact admin for pricing details.")
        
        st.dataframe(display_rows, use_container_width=True, hide_index=True)
    else:
        st.info("No products found. Add your first medical product below.")

    # Check if viewer role (read-only)
    is_viewer = st.session_state.user["role"] == "viewer"
    
    if is_viewer:
        st.info("ℹ️ You have read-only access to products.")
        return
    
    st.markdown('<h3 class="section-header"><span class="section-header-icon">➕</span>Add / Edit Product</h3>', unsafe_allow_html=True)
    col_new, col_edit = st.columns(2)
    
    # Medical categories
    MEDICAL_CATEGORIES = [
        "Diagnostic Equipment",
        "Surgical Instruments", 
        "Monitoring Devices",
        "Laboratory Equipment",
        "Imaging Equipment",
        "Therapeutic Equipment",
        "Consumables",
        "PPE (Personal Protective Equipment)",
        "Patient Care Equipment",
        "Sterilization Equipment",
        "Emergency Equipment",
        "Dental Equipment",
        "Ophthalmology Equipment",
        "Other"
    ]
    
    # Countries list (major medical equipment exporters)
    COUNTRIES = [
        "USA", "Germany", "Japan", "China", "South Korea", "Switzerland", 
        "Netherlands", "France", "UK", "Italy", "India", "Taiwan", 
        "Singapore", "Malaysia", "Egypt", "Turkey", "UAE", "Saudi Arabia", "Local"
    ]

    with col_new:
        st.markdown("**Add New Medical Product**")
        with st.form("product_create"):
            col1, col2 = st.columns(2)
            with col1:
                item_code = st.text_input("Item Code *", help="Unique identifier for the product")
                name = st.text_input("Product Name *")
                category = st.selectbox("Category *", MEDICAL_CATEGORIES)
                manufacturer = st.text_input("Manufacturer")
            
            with col2:
                sku = st.text_input("SKU / Model Number")
                origin = st.selectbox("Origin", ["Local", "Imported"])
                country_of_origin = st.selectbox("Country of Origin", COUNTRIES)
                unit = st.selectbox("Unit", ["pcs", "box", "pack", "set", "kit", "vial", "bottle", "roll", "pair"])
            
            desc = st.text_area("Description", height=60, help="Detailed product description and specifications")
            
            col3, col4, col5 = st.columns(3)
            with col3:
                unit_price = st.number_input("Unit Price ($) *", min_value=0.0, value=0.0, step=0.01)
            with col4:
                qty = st.number_input("Initial Stock *", min_value=0.0, value=0.0, step=1.0)
            with col5:
                min_stock = st.number_input("Min Stock Level", min_value=0.0, value=100.0, step=10.0, help="Alert threshold")
            
            is_active = st.checkbox("Active", value=True)
            submitted = st.form_submit_button("🎯 Create Product", use_container_width=True)
            
            if submitted:
                if not name or not item_code:
                    st.error("Product Name and Item Code are required.")
                else:
                    # Generate QR code data
                    import json
                    from datetime import datetime
                    
                    qr_data = db.generate_qr_code_data(0, item_code, name)
                    
                    product_data = {
                        "name": name,
                        "sku": sku,
                        "item_code": item_code,
                        "description": desc,
                        "category": category,
                        "origin": origin,
                        "manufacturer": manufacturer,
                        "country_of_origin": country_of_origin,
                        "unit": unit,
                        "unit_price": unit_price,
                        "quantity_in_stock": qty,
                        "min_stock_level": min_stock,
                        "qr_code": qr_data,
                        "is_active": is_active,
                        "last_restocked_at": datetime.now().isoformat() if qty > 0 else None
                    }
                    
                    try:
                        product_id = logic.create_product(product_data)
                        
                        # Log stock movement if initial stock > 0
                        if qty > 0:
                            db.add_stock_movement(
                                product_id=product_id,
                                movement_type="IN",
                                quantity=qty,
                                reference_type="INITIAL_STOCK",
                                notes=f"Initial stock entry",
                                created_by=st.session_state.user["id"]
                            )
                        
                        # Log activity
                        db.log_activity(
                            st.session_state.user["id"],
                            st.session_state.user["username"],
                            "create_product",
                            f"Created medical product: {name} (Code: {item_code})"
                        )
                        
                        st.success(f"✅ Product created successfully! QR Code generated.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error creating product: {e}")

    with col_edit:
        st.markdown("**Edit / Restock Product**")
        if products:
            product_options = {f"{p.get('item_code', p['name'])} - {p['name']} (#{p['id']})": p["id"] for p in products}
            selected_label = st.selectbox("Select product", list(product_options.keys()))
            selected_id = product_options[selected_label]
            product = logic.get_product(selected_id)
            
            if product:
                with st.form("product_edit"):
                    col1, col2 = st.columns(2)
                    with col1:
                        item_code_e = st.text_input("Item Code", value=product.get("item_code") or "", disabled=True)
                        name_e = st.text_input("Name", value=product["name"])
                        category_e = st.selectbox("Category", MEDICAL_CATEGORIES, index=MEDICAL_CATEGORIES.index(product.get("category", "Other")) if product.get("category") in MEDICAL_CATEGORIES else 0)
                        manufacturer_e = st.text_input("Manufacturer", value=product.get("manufacturer") or "")
                    
                    with col2:
                        sku_e = st.text_input("SKU", value=product.get("sku") or "")
                        origin_e = st.selectbox("Origin", ["Local", "Imported"], index=["Local", "Imported"].index(product.get("origin", "Local")))
                        country_e = st.selectbox("Country", COUNTRIES, index=COUNTRIES.index(product.get("country_of_origin", "Local")) if product.get("country_of_origin") in COUNTRIES else 0)
                        
                        # Fix: Handle None or invalid unit values
                        unit_options = ["pcs", "box", "pack", "set", "kit", "vial", "bottle", "roll", "pair"]
                        current_unit = product.get("unit")
                        if current_unit and current_unit in unit_options:
                            unit_index = unit_options.index(current_unit)
                        else:
                            unit_index = 0  # Default to "pcs"
                        unit_e = st.selectbox("Unit", unit_options, index=unit_index)
                    
                    desc_e = st.text_area("Description", value=product.get("description") or "", height=60)
                    
                    st.markdown("**📦 Stock Management**")
                    col3, col4, col5 = st.columns(3)
                    with col3:
                        unit_price_e = st.number_input("Unit Price ($)", min_value=0.0, value=float(product["unit_price"]), step=0.01)
                    with col4:
                        current_stock = float(product.get("quantity_in_stock", 0))
                        st.metric("Current Stock", f"{current_stock:.0f}")
                        stock_adjustment = st.number_input("Add/Remove Stock", value=0.0, step=1.0, help="Positive to add, negative to remove")
                    with col5:
                        min_stock_e = st.number_input("Min Stock Level", min_value=0.0, value=float(product.get("min_stock_level", 100)), step=10.0)
                    
                    if stock_adjustment != 0:
                        st.info(f"New stock will be: {current_stock + stock_adjustment:.0f} units")
                    
                    is_active_e = st.checkbox("Active", value=bool(product.get("is_active", 1)))
                    
                    col_save, col_del = st.columns(2)
                    with col_save:
                        save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True)
                    with col_del:
                        del_btn = st.form_submit_button("🗑️ Delete", use_container_width=True)

                    if save_btn:
                        if not name_e:
                            st.error("Name is required.")
                        else:
                            from datetime import datetime
                            
                            new_quantity = current_stock + stock_adjustment
                            
                            update_data = {
                                "name": name_e,
                                "sku": sku_e,
                                "category": category_e,
                                "origin": origin_e,
                                "manufacturer": manufacturer_e,
                                "country_of_origin": country_e,
                                "unit": unit_e,
                                "unit_price": unit_price_e,
                                "quantity_in_stock": new_quantity,
                                "min_stock_level": min_stock_e,
                                "description": desc_e,
                                "is_active": is_active_e,
                            }
                            
                            # Update last_restocked_at if stock increased
                            if stock_adjustment > 0:
                                update_data["last_restocked_at"] = datetime.now().isoformat()
                            
                            logic.update_product(selected_id, update_data)
                            
                            # Log stock movement if there was adjustment
                            if stock_adjustment != 0:
                                movement_type = "IN" if stock_adjustment > 0 else "OUT"
                                db.add_stock_movement(
                                    product_id=selected_id,
                                    movement_type=movement_type,
                                    quantity=abs(stock_adjustment),
                                    reference_type="MANUAL_ADJUSTMENT",
                                    notes=f"Manual adjustment by {st.session_state.user['username']}",
                                    created_by=st.session_state.user["id"]
                                )
                            
                            # Log activity
                            db.log_activity(
                                st.session_state.user["id"],
                                st.session_state.user["username"],
                                "edit_product",
                                f"Updated product: {name_e} (Code: {item_code_e})" + (f" - Stock adjusted by {stock_adjustment:+.0f}" if stock_adjustment != 0 else "")
                            )
                            
                            st.success("✅ Product updated successfully!")
                            st.rerun()

                    if del_btn:
                        # Log activity before deletion
                        db.log_activity(
                            st.session_state.user["id"],
                            st.session_state.user["username"],
                            "delete_product",
                            f"Deleted product: {product['name']} (Code: {product.get('item_code')})"
                        )
                        
                        logic.delete_product(selected_id)
                        st.warning("🗑️ Product deleted.")
                        st.rerun()
        else:
            st.info("No products to edit.")
    
    # Barcode Generator Section
    st.markdown("---")
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Barcode Viewer</h3>', unsafe_allow_html=True)
    
    if products:
        selected_product_for_barcode = st.selectbox(
            "Select product to view Barcode",
            options=[f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products],
            key="barcode_selector"
        )
        
        if selected_product_for_barcode:
            # Find selected product
            selected_idx = [f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products].index(selected_product_for_barcode)
            selected_prod = products[selected_idx]
            
            col_barcode1, col_barcode2 = st.columns([1, 2])
            
            with col_barcode1:
                # Generate Barcode image
                try:
                    import barcode
                    from barcode.writer import ImageWriter
                    from io import BytesIO
                    
                    # Use item_code for barcode, or generate from ID
                    barcode_data = selected_prod.get("item_code") or f"PROD{selected_prod['id']:06d}"
                    
                    # Clean barcode data (remove spaces and special chars)
                    barcode_data = ''.join(c for c in str(barcode_data) if c.isalnum())
                    
                    # Ensure barcode has minimum length
                    if len(barcode_data) < 8:
                        barcode_data = barcode_data.ljust(8, '0')
                    
                    # Generate Code128 barcode (widely supported by scanners)
                    CODE128 = barcode.get_barcode_class('code128')
                    barcode_obj = CODE128(barcode_data, writer=ImageWriter())
                    
                    buffer = BytesIO()
                    barcode_obj.write(buffer, options={
                        'module_width': 0.3,
                        'module_height': 10.0,
                        'quiet_zone': 3,
                        'font_size': 10,
                        'text_distance': 5,
                        'background': 'white',
                        'foreground': 'black',
                    })
                    buffer.seek(0)
                    
                    st.image(buffer, caption=f"Barcode for {selected_prod['name']}", use_container_width=True)
                    
                    st.info(f"📱 **Barcode Value:** `{barcode_data}`")
                    
                    # Download Barcode
                    st.download_button(
                        "📥 Download Barcode",
                        data=buffer.getvalue(),
                        file_name=f"BARCODE_{barcode_data}.png",
                        mime="image/png",
                        use_container_width=True
                    )
                    
                except ImportError:
                    st.warning("⚠️ Barcode library not installed. Run: pip install python-barcode pillow")
                except Exception as e:
                    st.error(f"Error generating barcode: {e}")
            
            with col_barcode2:
                st.markdown("**Product Information**")
                info_data = {
                    "Item Code": selected_prod.get("item_code", "N/A"),
                    "Name": selected_prod["name"],
                    "Category": selected_prod.get("category", "N/A"),
                    "Manufacturer": selected_prod.get("manufacturer", "N/A"),
                    "Origin": selected_prod.get("origin", "N/A"),
                    "Country": selected_prod.get("country_of_origin", "N/A"),
                    "Current Stock": f"{selected_prod.get('quantity_in_stock', 0):.0f} {selected_prod.get('unit', 'pcs')}",
                    "Unit Price": f"${selected_prod.get('unit_price', 0):.2f}",
                    "Min Stock Level": f"{selected_prod.get('min_stock_level', 100):.0f}",
                }
                
                for key, value in info_data.items():
                    st.markdown(f"**{key}:** {value}")
    
    # Stock Movement History
    st.markdown("---")
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Stock Movement History</h3>', unsafe_allow_html=True)
    
    if products:
        selected_product_history = st.selectbox(
            "Select product to view history",
            options=["All Products"] + [f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products],
            key="history_selector"
        )
        
        conn = db.get_connection()
        cur = conn.cursor()
        
        if selected_product_history == "All Products":
            cur.execute("""
                SELECT sm.*, p.name as product_name, p.item_code, u.username
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                LEFT JOIN users u ON sm.created_by = u.id
                ORDER BY sm.created_at DESC
                LIMIT 100
            """)
        else:
            selected_idx = [f"{p.get('item_code', 'N/A')} - {p['name']}" for p in products].index(selected_product_history)
            selected_prod_id = products[selected_idx]["id"]
            cur.execute("""
                SELECT sm.*, p.name as product_name, p.item_code, u.username
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                LEFT JOIN users u ON sm.created_by = u.id
                WHERE sm.product_id = ?
                ORDER BY sm.created_at DESC
            """, (selected_prod_id,))
        
        movements = [dict(row) for row in cur.fetchall()]
        conn.close()
        
        if movements:
            movement_rows = []
            for m in movements:
                movement_type_icon = "📥" if m["movement_type"] == "IN" else "📤" if m["movement_type"] == "OUT" else "🔄"
                movement_rows.append({
                    "Date": m["created_at"][:16],
                    "Product": f"{m.get('item_code', 'N/A')} - {m['product_name']}",
                    "Type": f"{movement_type_icon} {m['movement_type']}",
                    "Quantity": f"{m['quantity']:.0f}",
                    "Reference": f"{m.get('reference_type', 'N/A')}",
                    "User": m.get("username", "System"),
                    "Notes": m.get("notes", "")[:50]
                })
            
            st.dataframe(movement_rows, use_container_width=True, hide_index=True)
        else:
            st.info("No stock movements recorded yet.")


def page_purchase_orders(settings: Dict[str, Any]) -> None:
    """Purchase Orders - Market Purchases Tracking System"""
    st.markdown("# 🛒 Purchase Orders - Market Purchases")
    st.caption("📝 Independent system for tracking product purchases from competitors/market")
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["➕ New Purchase", "📋 Purchase History", "📊 Weekly Report"])
    
    with tab1:
        st.markdown("### ➕ Register New Purchase")
        st.caption("Record product purchase from market/competitors - Purchase information only")
        
        with st.form("new_purchase_form"):
            # Purchase Date
            col1, col2 = st.columns(2)
            with col1:
                purchase_date = st.date_input("📅 Purchase Date *", value=datetime.now())
            with col2:
                purchase_time = datetime.now().strftime("%H:%M:%S")
                st.text_input("⏰ Time", value=purchase_time, disabled=True)
            
            st.markdown("---")
            st.markdown("#### 🏪 Seller / Competitor Information")
            
            col1, col2 = st.columns(2)
            with col1:
                seller_name = st.text_input("Seller Name / Shop *", placeholder="e.g. Ahmed Medical Store")
            with col2:
                seller_phone = st.text_input("📞 Phone Number", placeholder="01012345678")
            
            seller_address = st.text_area("📍 Address", placeholder="Full address details...")
            
            st.markdown("---")
            st.markdown("#### 📦 Product Details")
            
            col1, col2 = st.columns(2)
            with col1:
                product_name = st.text_input("Product Name *", placeholder="e.g. Digital Blood Pressure Monitor")
            with col2:
                quantity = st.number_input("Quantity *", min_value=1.0, value=1.0, step=1.0)
            
            st.markdown("---")
            st.markdown("#### 💵 Purchase Cost")
            
            col1, col2 = st.columns([2, 1])
            with col1:
                purchase_price = st.number_input("Purchase Price (per unit) *", min_value=0.01, value=100.0, step=1.0,
                                                help="Cost price you paid to the seller")
            with col2:
                total_cost = purchase_price * quantity
                st.metric("Total Cost", f"${total_cost:.2f}")
            
            st.info("ℹ️ Selling price and profit will be calculated when creating Commercial Invoice")
            
            st.markdown("---")
            st.markdown("#### 📝 Additional Information")
            
            notes = st.text_area("Notes (optional)", placeholder="Any additional notes about this purchase...")
            
            # Submit button
            submitted = st.form_submit_button("💾 Save Purchase", use_container_width=True)
            
            if submitted:
                # Validate required fields
                if not seller_name or not product_name or quantity <= 0 or purchase_price <= 0:
                    st.error("⚠️ Please fill all required fields (*)")
                else:
                    try:
                        conn = db.get_connection()
                        cur = conn.cursor()
                        
                        # Save purchase data (NO selling price, NO profit calculation)
                        cur.execute("""
                            INSERT INTO purchase_orders 
                            (purchase_date, seller_name, seller_phone, seller_address, 
                             product_name, quantity, purchase_price, notes, created_by)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            purchase_date.isoformat(),
                            seller_name,
                            seller_phone,
                            seller_address,
                            product_name,
                            quantity,
                            purchase_price,
                            notes,
                            st.session_state.user['username']
                        ))
                        
                        purchase_id = cur.lastrowid
                        
                        # Update or add product to inventory
                        # Check if product exists
                        cur.execute("SELECT id, quantity_in_stock FROM products WHERE name = ?", (product_name,))
                        existing_product = cur.fetchone()
                        
                        if existing_product:
                            # Update existing product quantity
                            new_quantity = existing_product['quantity_in_stock'] + quantity
                            cur.execute("""
                                UPDATE products 
                                SET quantity_in_stock = ?,
                                    unit_price = ?,
                                    updated_at = datetime('now'),
                                    last_restocked_at = datetime('now')
                                WHERE id = ?
                            """, (new_quantity, purchase_price, existing_product['id']))
                            st.info(f"📦 Updated product inventory: {product_name} (New qty: {new_quantity})")
                        else:
                            # Add new product to inventory
                            cur.execute("""
                                INSERT INTO products 
                                (name, unit_price, quantity_in_stock, category, created_at, last_restocked_at)
                                VALUES (?, ?, ?, 'Market Purchase', datetime('now'), datetime('now'))
                            """, (product_name, purchase_price, quantity))
                            st.success(f"✅ Added new product to inventory: {product_name}")
                        
                        conn.commit()
                        conn.close()
                        
                        st.success(f"✅ Purchase recorded successfully! Record #: {purchase_id}")
                        st.balloons()
                        
                        # Show summary
                        st.markdown("---")
                        st.markdown("### 📋 Purchase Summary")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**🏪 Seller:** {seller_name}")
                            st.write(f"**📦 Product:** {product_name}")
                            st.write(f"**📊 Quantity:** {quantity}")
                        with col2:
                            st.write(f"**💵 Purchase Cost:** ${purchase_price:.2f} per unit")
                            st.write(f"**💰 Total Cost:** ${total_cost:.2f}")
                            st.write(f"**📅 Date:** {purchase_date.strftime('%Y-%m-%d')}")
                        
                        st.info("💡 Product added to inventory. Profit will be calculated when creating Commercial Invoice.")
                        
                    except Exception as e:
                        st.error(f"❌ Error while saving: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
    
    with tab2:
        st.markdown("### 📋 Purchase History")
        st.caption("View all market purchase transactions")
        
        conn = db.get_connection()
        cur = conn.cursor()
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            date_from = st.date_input("From Date", value=datetime.now() - timedelta(days=30), key="hist_from")
        with col2:
            date_to = st.date_input("To Date", value=datetime.now(), key="hist_to")
        with col3:
            search_term = st.text_input("🔍 Search", placeholder="Product or Seller name", key="hist_search")
        
        # Fetch purchases
        query = """
            SELECT * FROM purchase_orders 
            WHERE DATE(purchase_date) BETWEEN ? AND ?
        """
        params = [date_from.isoformat(), date_to.isoformat()]
        
        if search_term:
            query += " AND (product_name LIKE ? OR seller_name LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])
        
        query += " ORDER BY created_at DESC"
        
        cur.execute(query, params)
        purchases = cur.fetchall()
        
        # Summary metrics
        if purchases:
            total_purchases = len(purchases)
            total_spent = sum(p['purchase_price'] * p['quantity'] for p in purchases)
            total_items = sum(p['quantity'] for p in purchases)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Purchases", total_purchases)
            with col2:
                st.metric("Total Cost", f"${total_spent:,.2f}")
            with col3:
                st.metric("Total Items", f"{total_items:.0f}")
        
            st.markdown("---")
            
            # Display purchase records
            for purchase in purchases:
                total_cost = purchase['purchase_price'] * purchase['quantity']
                
                with st.expander(f"📦 #{purchase['id']} - {purchase['product_name']} - Qty: {purchase['quantity']} - ${total_cost:.2f}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**📦 Product Information**")
                        st.write(f"**Name:** {purchase['product_name']}")
                        st.write(f"**Quantity:** {purchase['quantity']}")
                        st.write(f"**Unit Cost:** ${purchase['purchase_price']:.2f}")
                        st.write(f"**Total Cost:** ${total_cost:.2f}")
                    
                    with col2:
                        st.markdown("**🏪 Seller Information**")
                        st.write(f"**Name:** {purchase['seller_name']}")
                        if purchase['seller_phone']:
                            st.write(f"**📞 Phone:** {purchase['seller_phone']}")
                        if purchase['seller_address']:
                            st.write(f"**📍 Address:** {purchase['seller_address']}")
                    
                    st.markdown("---")
                    col_d1, col_d2 = st.columns(2)
                    with col_d1:
                        st.caption(f"📅 Purchase Date: {purchase['purchase_date']}")
                    with col_d2:
                        try:
                            created = datetime.fromisoformat(purchase['created_at'])
                            st.caption(f"⏰ Recorded: {created.strftime('%Y-%m-%d %H:%M:%S')}")
                        except:
                            pass
                    
                    if purchase['notes']:
                        st.info(f"📝 {purchase['notes']}")
        else:
            st.info("No purchases found for this period.")
        
        conn.close()
    
    with tab3:
        st.markdown("### 📊 Weekly Report")
        st.caption("Comprehensive report of all market purchases")
        
        conn = db.get_connection()
        cur = conn.cursor()
        
        # Date range selector
        col1, col2 = st.columns(2)
        with col1:
            weeks_ago = st.selectbox("Period", [1, 2, 3, 4], format_func=lambda x: f"Last {x} week(s)")
        with col2:
            if st.button("📊 Generate Report", use_container_width=True):
                st.success("Report generated!")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(weeks=weeks_ago)
        
        st.info(f"📅 Period: {start_date.strftime('%Y-%m-%d')} → {end_date.strftime('%Y-%m-%d')}")
        
        # Get purchases in range
        cur.execute("""
            SELECT * FROM purchase_orders
            WHERE DATE(purchase_date) BETWEEN ? AND ?
            ORDER BY purchase_date DESC
        """, (start_date.date().isoformat(), end_date.date().isoformat()))
        
        purchases = cur.fetchall()
        
        if purchases:
            total_purchases = len(purchases)
            total_spent = sum(p['purchase_price'] * p['quantity'] for p in purchases)
            total_items = sum(p['quantity'] for p in purchases)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Purchases", total_purchases)
            with col2:
                st.metric("Total Cost", f"${total_spent:,.2f}")
            with col3:
                st.metric("Total Items", f"{total_items:.0f}")
            
            st.markdown("---")
            
            # Display purchases
            for purchase in purchases:
                total_cost = purchase['purchase_price'] * purchase['quantity']
                
                with st.expander(f"📦 #{purchase['id']} - {purchase['product_name']} - Qty: {purchase['quantity']} - ${total_cost:.2f}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**📦 Product Information**")
                        st.write(f"**Name:** {purchase['product_name']}")
                        st.write(f"**Quantity:** {purchase['quantity']}")
                        st.write(f"**Unit Cost:** ${purchase['purchase_price']:.2f}")
                        st.write(f"**Total Cost:** ${total_cost:.2f}")
                    
                    with col2:
                        st.markdown("**🏪 Seller Information**")
                        st.write(f"**Name:** {purchase['seller_name']}")
                        if purchase['seller_phone']:
                            st.write(f"**📞 Phone:** {purchase['seller_phone']}")
                        if purchase['seller_address']:
                            st.write(f"**📍 Address:** {purchase['seller_address']}")
                    
                    st.markdown("---")
                    col_d1, col_d2 = st.columns(2)
                    with col_d1:
                        st.caption(f"📅 Purchase Date: {purchase['purchase_date']}")
                    with col_d2:
                        try:
                            created = datetime.fromisoformat(purchase['created_at'])
                            st.caption(f"⏰ Recorded: {created.strftime('%Y-%m-%d %H:%M:%S')}")
                        except:
                            pass
                    
                    if purchase['notes']:
                        st.info(f"📝 {purchase['notes']}")
        else:
            st.info("No purchases found for this period.")
        
        conn.close()
    
    with tab3:
        st.markdown("### 📊 Weekly Report")
        st.caption("Comprehensive report of all market purchases")
        
        conn = db.get_connection()
        cur = conn.cursor()
        
        # Get date range
        col1, col2 = st.columns(2)
        with col1:
            weeks_ago = st.selectbox("Period", [1, 2, 3, 4], format_func=lambda x: f"Last {x} week(s)", key="tab3_weeks_selector")
        with col2:
            if st.button("📊 Generate Report", use_container_width=True, key="tab3_generate_report"):
                st.success("Report generated!")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(weeks=weeks_ago)
        
        st.info(f"📅 Period: {start_date.strftime('%Y-%m-%d')} → {end_date.strftime('%Y-%m-%d')}")
        
        # Get purchases in range
        cur.execute("""
            SELECT * FROM purchase_orders
            WHERE DATE(purchase_date) BETWEEN ? AND ?
            ORDER BY purchase_date DESC
        """, (start_date.date().isoformat(), end_date.date().isoformat()))
        
        purchases = cur.fetchall()
        
        if purchases:
            # Summary statistics
            total_operations = len(purchases)
            total_spent = sum(p['purchase_price'] * p['quantity'] for p in purchases)
            total_items = sum(p['quantity'] for p in purchases)
            avg_cost_per_unit = total_spent / total_items if total_items > 0 else 0
            
            st.markdown("---")
            st.markdown("### 📈 Purchase Summary")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Operations", total_operations)
            with col2:
                st.metric("Total Cost", f"${total_spent:,.2f}")
            with col3:
                st.metric("Total Items", f"{total_items:.0f}")
            with col4:
                st.metric("Avg Cost/Unit", f"${avg_cost_per_unit:.2f}")
            
            st.markdown("---")
            
            # Top sellers and products
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🏆 Top Sellers (by volume)")
                sellers = {}
                for p in purchases:
                    seller = p['seller_name']
                    if seller not in sellers:
                        sellers[seller] = {'count': 0, 'total_cost': 0}
                    sellers[seller]['count'] += 1
                    sellers[seller]['total_cost'] += p['purchase_price'] * p['quantity']
                
                sorted_sellers = sorted(sellers.items(), key=lambda x: x[1]['total_cost'], reverse=True)
                for seller, data in sorted_sellers[:5]:
                    st.write(f"• **{seller}**: {data['count']} purchases - ${data['total_cost']:.2f}")
            
            with col2:
                st.markdown("### 📦 Most Purchased Products")
                products = {}
                for p in purchases:
                    prod = p['product_name']
                    if prod not in products:
                        products[prod] = {'count': 0, 'quantity': 0}
                    products[prod]['count'] += 1
                    products[prod]['quantity'] += p['quantity']
                
                sorted_products = sorted(products.items(), key=lambda x: x[1]['quantity'], reverse=True)
                for prod, data in sorted_products[:5]:
                    st.write(f"• **{prod}**: {data['quantity']:.0f} units ({data['count']} purchases)")
            
            st.markdown("---")
            st.info("💡 **Note:** Profit calculations will be done when creating Commercial Invoices for actual sales.")
        
        else:
            st.info("No purchases found for this period.")
        
        conn.close()



def page_stock_reports(settings: Dict[str, Any]) -> None:
    """Daily Stock Reports and Velocity Analysis"""
    st.markdown("# 📊 Stock Reports")
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["📈 Daily Reports", "🔄 Product Velocity", "⚙️ Report Settings"])
    
    with tab1:
        st.markdown("### 📅 Daily Stock Reports")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.info("📌 Reports are automatically generated daily at 5:00 PM")
        with col2:
            if st.button("🔄 Generate Report Now"):
                try:
                    report = db.generate_daily_stock_report()
                    db.save_daily_report(report, st.session_state.user["id"])
                    st.success("✅ Report generated successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error generating report: {str(e)}")
        
        # Fetch reports
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM daily_stock_reports ORDER BY report_date DESC LIMIT 30")
        reports = cur.fetchall()
        
        if reports:
            # Latest report summary
            latest = reports[0]
            st.markdown("### 📊 Latest Report Summary")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("🚀 Fast Moving", latest['fast_moving_items'])
            with col2:
                st.metric("🐢 Slow Moving", latest['slow_moving_items'])
            with col3:
                st.metric("⏸️ Stagnant", latest['stagnant_items'])
            with col4:
                st.metric("💰 Total Value", f"${latest['total_value']:,.2f}")
            
            st.markdown("---")
            
            # Report history
            st.markdown("### 📜 Report History")
            for report in reports:
                with st.expander(f"📅 {report['report_date']} - Shift ended at {report['shift_end_time']}"):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Fast Moving", report['fast_moving_items'])
                    with col2:
                        st.metric("Slow Moving", report['slow_moving_items'])
                    with col3:
                        st.metric("Stagnant", report['stagnant_items'])
                    
                    # Display detailed report
                    if report['report_json']:
                        try:
                            report_data = json.loads(report['report_json'])
                            
                            st.markdown("#### 🚀 Fast Moving Items (>=50 sold in 7 days)")
                            if report_data.get('fast_moving'):
                                fast_df = pd.DataFrame(report_data['fast_moving'])
                                st.dataframe(fast_df, use_container_width=True, hide_index=True)
                            else:
                                st.write("No fast moving items")
                            
                            st.markdown("#### 🐢 Slow Moving Items (10-49 sold in 7 days)")
                            if report_data.get('slow_moving'):
                                slow_df = pd.DataFrame(report_data['slow_moving'])
                                st.dataframe(slow_df, use_container_width=True, hide_index=True)
                            else:
                                st.write("No slow moving items")
                            
                            st.markdown("#### ⏸️ Stagnant Items (<10 sold in 7 days)")
                            if report_data.get('stagnant'):
                                stagnant_df = pd.DataFrame(report_data['stagnant'])
                                st.dataframe(stagnant_df, use_container_width=True, hide_index=True)
                            else:
                                st.write("No stagnant items")
                        except:
                            st.write("Report data unavailable")
        else:
            st.info("No reports generated yet. Reports are automatically created daily at 5 PM.")
        
        conn.close()
    
    with tab2:
        st.markdown("### 🔄 Product Velocity Analysis")
        
        # Date range filter
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("From Date", value=datetime.now() - timedelta(days=30))
        with col2:
            end_date = st.date_input("To Date", value=datetime.now())
        
        if st.button("📊 Analyze Velocity"):
            conn = db.get_connection()
            cur = conn.cursor()
            
            # Analyze product velocity for period
            cur.execute("""
                SELECT p.id, p.name, p.quantity_in_stock as stock, p.unit_price,
                       COUNT(sm.id) as movement_count,
                       SUM(CASE WHEN sm.movement_type='OUT' THEN sm.quantity ELSE 0 END) as total_sold
                FROM products p
                LEFT JOIN stock_movements sm ON p.id = sm.product_id 
                    AND sm.movement_type = 'OUT'
                    AND DATE(sm.created_at) BETWEEN ? AND ?
                GROUP BY p.id
                ORDER BY total_sold DESC
            """, (start_date.isoformat(), end_date.isoformat()))
            
            products = cur.fetchall()
            
            if products:
                # Categorize by velocity
                fast_moving = [p for p in products if p['total_sold'] >= 50]
                slow_moving = [p for p in products if 10 <= p['total_sold'] < 50]
                stagnant = [p for p in products if p['total_sold'] < 10]
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("🚀 Fast Moving", len(fast_moving))
                with col2:
                    st.metric("🐢 Slow Moving", len(slow_moving))
                with col3:
                    st.metric("⏸️ Stagnant", len(stagnant))
                
                st.markdown("---")
                
                # Display categorized products
                velocity_tab1, velocity_tab2, velocity_tab3 = st.tabs(["Fast Moving", "Slow Moving", "Stagnant"])
                
                with velocity_tab1:
                    if fast_moving:
                        fast_df = pd.DataFrame([
                            {
                                "Product": p['name'],
                                "Stock": p['stock'],
                                "Sold": p['total_sold'],
                                "Value": f"${p['unit_price'] * p['total_sold']:,.2f}"
                            }
                            for p in fast_moving
                        ])
                        st.dataframe(fast_df, use_container_width=True, hide_index=True)
                    else:
                        st.info("No fast moving products in this period")
                
                with velocity_tab2:
                    if slow_moving:
                        slow_df = pd.DataFrame([
                            {
                                "Product": p['name'],
                                "Stock": p['stock'],
                                "Sold": p['total_sold'],
                                "Value": f"${p['unit_price'] * p['total_sold']:,.2f}"
                            }
                            for p in slow_moving
                        ])
                        st.dataframe(slow_df, use_container_width=True, hide_index=True)
                    else:
                        st.info("No slow moving products in this period")
                
                with velocity_tab3:
                    if stagnant:
                        stagnant_df = pd.DataFrame([
                            {
                                "Product": p['name'],
                                "Stock": p['stock'],
                                "Sold": p['total_sold'],
                                "Value": f"${p['unit_price'] * p['total_sold']:,.2f}"
                            }
                            for p in stagnant
                        ])
                        st.dataframe(stagnant_df, use_container_width=True, hide_index=True)
                    else:
                        st.info("No stagnant products in this period")
            else:
                st.info("No product data available for this period")
            
            conn.close()
    
    with tab3:
        st.markdown("### ⚙️ WhatsApp Notification Settings")
        
        # Display current numbers
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM whatsapp_numbers ORDER BY created_at DESC")
        numbers = cur.fetchall()
        
        if numbers:
            st.markdown("#### 📱 Configured Numbers")
            for num in numbers:
                col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
                with col1:
                    st.write(f"📞 {num['phone_number']}")
                with col2:
                    st.write(f"👤 {num['name']}")
                with col3:
                    status = "🟢 Active" if num['is_active'] else "🔴 Inactive"
                    st.write(status)
                with col4:
                    if st.button("🗑️", key=f"del_{num['id']}"):
                        cur.execute("DELETE FROM whatsapp_numbers WHERE id=?", (num['id'],))
                        conn.commit()
                        st.rerun()
        else:
            st.info("No WhatsApp numbers configured yet")
        
        st.markdown("---")
        
        # Add new number
        st.markdown("#### ➕ Add WhatsApp Number")
        with st.form("add_whatsapp_number"):
            col1, col2 = st.columns(2)
            with col1:
                phone = st.text_input("Phone Number (without +2)", placeholder="01069146905")
            with col2:
                name = st.text_input("Name", placeholder="Manager Name")
            
            notification_type = st.selectbox("Notification Type", ["ALL", "LOW_STOCK", "PROFIT_MARGIN", "DAILY_REPORT"])
            
            submitted = st.form_submit_button("➕ Add Number")
            
            if submitted:
                if phone and name:
                    try:
                        cur.execute("""
                            INSERT INTO whatsapp_numbers (phone_number, name, notification_type)
                            VALUES (?, ?, ?)
                        """, (phone, name, notification_type))
                        conn.commit()
                        st.success(f"✅ Number added: {phone}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
                else:
                    st.error("Please fill in all fields")
        
        conn.close()


def page_clients(settings: Dict[str, Any]) -> None:
    st.markdown("# 👥 Clients Management")
    st.markdown("---")

    user_role = st.session_state.user.get("role")
    user_id = st.session_state.user.get("id")
    
    search = st.text_input("🔍 Search clients", placeholder="Search by name or phone")
    
    # Filter clients for sales_agent - show only clients they've invoiced
    if user_role in ["sales_agent", "agent"]:
        conn = db.get_connection()
        cur = conn.cursor()
        
        # Get client IDs from invoices created by this agent
        cur.execute("""
            SELECT DISTINCT client_id 
            FROM invoices 
            WHERE agent_id = ?
        """, (user_id,))
        
        client_ids = [row['client_id'] for row in cur.fetchall()]
        conn.close()
        
        if not client_ids:
            st.info("📋 You don't have any clients yet. Create your first invoice to see clients here.")
            clients = []
        else:
            all_clients = logic.list_clients(search=search if search else None)
            clients = [c for c in all_clients if c['id'] in client_ids]
    else:
        # Admin/Manager see all clients
        clients = logic.list_clients(search=search if search else None)

    st.markdown('<h3 class="section-header"><span class="section-header-icon">📋</span>Clients List</h3>', unsafe_allow_html=True)
    if clients:
        rows = [
            {
                "ID": c["id"],
                "Name": c["name"],
                "Phone": c.get("phone") or "",
                "Address": c.get("address") or "",
                "Created": c.get("created_at") or "",
            }
            for c in clients
        ]
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        if user_role in ["sales_agent", "agent"]:
            st.info("📋 No clients found. Clients will appear here after you create invoices.")
        else:
            st.info("No clients yet. Add your first client below.")

    # Check if viewer role (read-only)
    is_viewer = st.session_state.user["role"] == "viewer"
    
    if is_viewer:
        st.info("ℹ️ You have read-only access to clients.")
        return
    
    st.markdown("#### Add / Edit Client")
    col_new, col_edit = st.columns(2)

    with col_new:
        st.markdown("**Add New Client**")
        with st.form("client_create"):
            name = st.text_input("Name")
            phone = st.text_input("Phone")
            address = st.text_area("Address", height=60)
            submitted = st.form_submit_button("Create Client")
            
            if submitted:
                if not name:
                    st.error("Name is required.")
                else:
                    logic.create_client({
                        "name": name,
                        "phone": phone,
                        "address": address,
                    })
                    
                    # Log activity
                    db.log_activity(
                        st.session_state.user["id"],
                        st.session_state.user["username"],
                        "create_client",
                        f"Created client: {name} (Phone: {phone})"
                    )
                    
                    st.success("Client created successfully.")
                    st.rerun()

    with col_edit:
        st.markdown("**Edit Existing Client**")
        if clients:
            client_options = {f"{c['name']} (#{c['id']})": c["id"] for c in clients}
            selected_label = st.selectbox("Select client", list(client_options.keys()))
            selected_id = client_options[selected_label]
            client = logic.get_client(selected_id)
            
            if client:
                with st.form("client_edit"):
                    name_e = st.text_input("Name", value=client["name"])
                    phone_e = st.text_input("Phone", value=client.get("phone") or "")
                    address_e = st.text_area("Address", value=client.get("address") or "", height=60)
                    
                    col_save, col_del = st.columns(2)
                    with col_save:
                        save_btn = st.form_submit_button("Save Changes")
                    with col_del:
                        del_btn = st.form_submit_button("Delete Client")

                    if save_btn:
                        if not name_e:
                            st.error("Name is required.")
                        else:
                            logic.update_client(selected_id, {
                                "name": name_e,
                                "phone": phone_e,
                                "address": address_e,
                            })
                            
                            # Log activity
                            db.log_activity(
                                st.session_state.user["id"],
                                st.session_state.user["username"],
                                "edit_client",
                                f"Updated client: {name_e} (ID: {selected_id})"
                            )
                            
                            st.success("Client updated.")
                            st.rerun()
                    
                    if del_btn:
                        # Log activity before deletion
                        db.log_activity(
                            st.session_state.user["id"],
                            st.session_state.user["username"],
                            "delete_client",
                            f"Deleted client: {client['name']} (ID: {selected_id})"
                        )
                        
                        logic.delete_client(selected_id)
                        st.warning("Client deleted.")
                        st.rerun()
        else:
            st.info("No clients to edit.")


def page_create_invoice(settings: Dict[str, Any]) -> None:
    st.markdown("# 📝 Create Invoice / Quotation")
    st.markdown("---")
    
    # Permission check - Admin, Manager, Sales Agent, and legacy Agent can create invoices
    user_role = st.session_state.user["role"]
    if user_role not in ["admin", "manager", "sales_agent", "agent", "accountant"]:
        st.warning("⚠️ You don't have permission to create invoices. Contact your administrator.")
        return

    # Invoice Type Selection
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📄</span>Document Type</h3>', unsafe_allow_html=True)
    invoice_type = st.selectbox(
        "Select Invoice Type",
        ["Quotation Request", "Commercial Invoice", "Proforma Invoice"],
        help="Select the type of document to generate"
    )
    st.markdown("<br>", unsafe_allow_html=True)

    clients = logic.list_clients()
    products = logic.list_products()
    employees = load_employees()

    st.markdown('<h3 class="section-header"><span class="section-header-icon">👥</span>Client Details</h3>', unsafe_allow_html=True)
    col_sel, col_new = st.columns(2)

    selected_client: Optional[Dict[str, Any]] = None
    with col_sel:
        client_options = {f"{c['name']} (#{c['id']})": c["id"] for c in clients}
        client_id = None
        if client_options:
            label = st.selectbox("Select existing client", ["-- None --"] + list(client_options.keys()))
            if label != "-- None --":
                client_id = client_options[label]
                selected_client = logic.get_client(client_id)

    with col_new:
        st.markdown("**Or create quick client**")
        with st.expander("New client"):
            quick_name = st.text_input("Client name")
            quick_phone = st.text_input("Client phone")
            quick_address = st.text_area("Client address", height=60)
            if st.button("Save quick client"):
                if not quick_name:
                    st.error("Client name is required.")
                else:
                    new_id = logic.create_client({
                        "name": quick_name,
                        "phone": quick_phone,
                        "address": quick_address,
                    })
                    st.success(f"Client created with ID {new_id}. Please select it from the dropdown.")
                    st.rerun()

    if selected_client:
        client_name_default = selected_client["name"]
        client_phone_default = selected_client.get("phone") or ""
        client_address_default = selected_client.get("address") or ""
    else:
        client_name_default = ""
        client_phone_default = ""
        client_address_default = ""

    client_name = st.text_input("Client Name", value=client_name_default)
    client_phone = st.text_input("Client Phone", value=client_phone_default)
    client_address = st.text_area("Client Address", value=client_address_default, height=60)

    st.markdown('<h3 class="section-header"><span class="section-header-icon">🛒</span>Items</h3>', unsafe_allow_html=True)
    col_item_form, col_items_table = st.columns([1, 2])

    with col_item_form:
        st.markdown("**Add Item**")
        product_map = {p["name"]: p for p in products}
        selected_product_name = st.selectbox("Product (optional)", ["-- Free text --"] + list(product_map.keys()))
        desc_default = "" if selected_product_name == "-- Free text --" else selected_product_name

        description = st.text_input("Description", value=desc_default)
        quantity = st.number_input("Quantity", min_value=0.0, value=1.0, step=1.0)
        
        # Get unit and price defaults from selected product
        if selected_product_name != "-- Free text --":
            unit_default = product_map[selected_product_name].get("unit", "pcs")
            unit_price_default = float(product_map[selected_product_name]["unit_price"])
        else:
            unit_default = "pcs"
            unit_price_default = 0.0
        
        unit = st.text_input("Unit", value=unit_default)
        unit_price = st.number_input("Unit Price", min_value=0.0, value=unit_price_default, step=0.1)

        if st.button("Add Item"):
            if not description:
                st.error("Description is required.")
            elif quantity <= 0:
                st.error("Quantity must be greater than 0.")
            else:
                st.session_state.invoice_items.append({
                    "description": description,
                    "unit": unit,
                    "quantity": quantity,
                    "unit_price": unit_price,
                })
                st.success("Item added.")
                st.rerun()

    with col_items_table:
        st.markdown("**Current Items**")
        if not st.session_state.invoice_items:
            st.info("No items yet.")
        else:
            rows = []
            subtotal = 0.0
            for i, it in enumerate(st.session_state.invoice_items, start=1):
                line_total = it["quantity"] * it["unit_price"]
                subtotal += line_total
                rows.append({
                    "#": i,
                    "Description": it["description"],
                    "Unit": it.get("unit", "pcs"),
                    "Qty": it["quantity"],
                    "Unit Price": f"{it['unit_price']:.2f}",
                    "Total": f"{line_total:.2f}",
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)
            
            remove_idx = st.number_input("Remove item # (index)", min_value=0, max_value=len(rows), value=0, step=1)
            if st.button("Remove Item"):
                if remove_idx > 0:
                    st.session_state.invoice_items.pop(remove_idx - 1)
                    st.success("Item removed.")
                    st.rerun()

    st.markdown('<h3 class="section-header"><span class="section-header-icon">💰</span>Summary & Totals</h3>', unsafe_allow_html=True)
    subtotal = sum(it["quantity"] * it["unit_price"] for it in st.session_state.invoice_items)
    
    col_sub, col_disc, col_tax = st.columns(3)
    with col_sub:
        st.metric("Subtotal", f"{subtotal:.2f}")
    with col_disc:
        discount = st.number_input("Discount", min_value=0.0, value=0.0, step=1.0)
    with col_tax:
        tax = st.number_input("Tax", min_value=0.0, value=0.0, step=1.0)

    total = subtotal - discount + tax
    st.metric("Total", f"{total:.2f}")

    col_curr, col_lang = st.columns(2)
    with col_curr:
        currency = st.text_input("Currency", value=settings.get("default_currency", "USD"))
        exchange_rate = st.number_input("Exchange rate", min_value=0.0, value=1.0, step=0.01)
    with col_lang:
        language = st.selectbox("Language", ["English", "Arabic"], 
                               index=0 if settings.get("default_language") == "English" else 1)

    notes = st.text_area("Notes", height=80)
    
    # Agent assignment - auto-assign current user
    # For admin, allow selecting different agent, for others use current user
    agent_id = st.session_state.user["id"]  # Default to current user
    # Signature Style Selection (available to all users)
    signature_styles = {
        "standard": "📝 Standard (Signature Line)",
        "modern": "🎯 Modern (Image Box)",
        "formal": "🏛️ Formal (Professional Box)",
        "compact": "📌 Compact (Minimal)",
        "executive": "👔 Executive (Premium)",
    }

    st.markdown('<h3 class="section-header"><span class="section-header-icon">✍️</span>Signature Style</h3>', unsafe_allow_html=True)
    # Use distinct keys to avoid widget duplication
    if st.session_state.user["role"] == "admin":
        signature_style = st.selectbox(
            "Choose signature style:",
            list(signature_styles.keys()),
            format_func=lambda x: signature_styles[x],
            help="Select how the signature area will appear on the PDF",
            key="sig_style_admin",
        )
    else:
        signature_style = st.selectbox(
            "Choose signature style:",
            list(signature_styles.keys()),
            format_func=lambda x: signature_styles[x],
            help="Select how the signature area will appear on the PDF",
            key="sig_style_non_admin",
        )

    # Employee signature dropdown (loads from assets/signatures/{employee}.png)
    sig_folder = Path("assets/signatures")
    employees = []
    try:
        if sig_folder.exists():
            for p in sorted(sig_folder.iterdir()):
                if p.suffix.lower() in (".png", ".jpg", ".jpeg"):
                    employees.append(p.stem)
    except Exception:
        employees = []

    if employees:
        selected_employee = st.selectbox("Select employee for signature", ["(none)"] + employees, index=0, key="sig_employee")
        if selected_employee and selected_employee != "(none)":
            selected_sig_path = str(sig_folder / f"{selected_employee}.png")
        else:
            selected_sig_path = None
        # Preview the selected signature image
        if selected_sig_path:
            try:
                st.image(selected_sig_path, caption=f"Selected: {selected_employee}", width=180)
            except Exception:
                st.info("Selected signature image cannot be displayed (check file).")
    else:
        selected_employee = None
        selected_sig_path = None

    if st.session_state.user["role"] == "admin":
        st.markdown('<h3 class="section-header"><span class="section-header-icon">👤</span>Agent Assignment</h3>', unsafe_allow_html=True)
        # Get all users (not employees) for assignment
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, username, role FROM users WHERE role IN ('admin', 'agent') ORDER BY username")
        all_users = [dict(row) for row in cur.fetchall()]
        conn.close()
        
        user_options = {f"{u['username']} ({u['role']})": u["id"] for u in all_users}
        current_user_label = f"{st.session_state.user['username']} ({st.session_state.user['role']})"
        selected_agent_label = st.selectbox("Assigned Agent", list(user_options.keys()), 
                                           index=list(user_options.keys()).index(current_user_label) if current_user_label in user_options.keys() else 0)
        agent_id = user_options.get(selected_agent_label)
    else:
        # For non-admin users, show who will be assigned (read-only info)
        st.info(f"ℹ️ Invoice will be created by: {st.session_state.user['username']}")

    col_save, col_save_pdf = st.columns(2)
    
    with col_save:
        if st.button("Save Invoice"):
            if not client_name:
                st.error("Client name is required.")
            elif not st.session_state.invoice_items:
                st.error("At least one item is required.")
            else:
                # Check stock availability first
                stock_issues = []
                for item in st.session_state.invoice_items:
                    if "product_id" in item and item["product_id"]:
                        product = logic.get_product(item["product_id"])
                        if product:
                            current_stock = product.get("quantity_in_stock", 0)
                            required_qty = item.get("qty", 0)
                            if current_stock < required_qty:
                                stock_issues.append(f"⚠️ {product['name']}: Need {required_qty}, only {current_stock:.0f} available")
                
                if stock_issues:
                    st.error("**Insufficient stock for the following items:**")
                    for issue in stock_issues:
                        st.error(issue)
                else:
                    inv = logic.create_invoice(
                        client_id=selected_client["id"] if selected_client else None,
                        client_name=client_name,
                        client_phone=client_phone,
                        client_address=client_address,
                        items=st.session_state.invoice_items,
                        subtotal=subtotal,
                        discount=discount,
                        tax=tax,
                        total=total,
                        currency=currency,
                        exchange_rate=exchange_rate,
                        language=language,
                        notes=notes,
                            invoice_type=invoice_type,
                            signature_style=signature_style,
                    )
                    
                    # Update agent_id to current user
                    conn = db.get_connection()
                    cur = conn.cursor()
                    cur.execute("UPDATE invoices SET agent_id=? WHERE id=?", (agent_id, inv["id"]))
                    conn.commit()
                    conn.close()
                    
                    # Deduct stock for each item and log movements
                    for item in st.session_state.invoice_items:
                        if "product_id" in item and item["product_id"]:
                            product = logic.get_product(item["product_id"])
                            if product:
                                new_stock = product["quantity_in_stock"] - item["qty"]
                                logic.update_product(item["product_id"], {
                                    "quantity_in_stock": new_stock
                                })
                                
                                # Log stock movement
                                db.add_stock_movement(
                                    product_id=item["product_id"],
                                    movement_type="OUT",
                                    quantity=item["qty"],
                                    reference_type="INVOICE",
                                    reference_id=inv["id"],
                                    notes=f"Sold via invoice {inv['invoice_number']}",
                                    created_by=st.session_state.user["id"]
                                )
                    
                    # Check for low stock after deduction
                    db.check_low_stock_and_notify()
                    
                    # Log activity
                    db.log_activity(
                        st.session_state.user["id"],
                        st.session_state.user["username"],
                        "create_invoice",
                        f"Created invoice: {inv['invoice_number']} for {client_name} - Stock deducted"
                    )
                    
                    st.success(f"✅ Invoice saved with number {inv['invoice_number']}. Stock updated automatically.")
                    _reset_invoice_form()
                    st.rerun()

    with col_save_pdf:
        if st.button("Save & Generate PDF"):
            if not client_name:
                st.error("Client name is required.")
            elif not st.session_state.invoice_items:
                st.error("At least one item is required.")
            else:
                # Check stock availability first
                stock_issues = []
                for item in st.session_state.invoice_items:
                    if "product_id" in item and item["product_id"]:
                        product = logic.get_product(item["product_id"])
                        if product:
                            current_stock = product.get("quantity_in_stock", 0)
                            required_qty = item.get("qty", 0)
                            if current_stock < required_qty:
                                stock_issues.append(f"⚠️ {product['name']}: Need {required_qty}, only {current_stock:.0f} available")
                
                if stock_issues:
                    st.error("**Insufficient stock for the following items:**")
                    for issue in stock_issues:
                        st.error(issue)
                else:
                    inv = logic.create_invoice(
                        client_id=selected_client["id"] if selected_client else None,
                        client_name=client_name,
                        client_phone=client_phone,
                        client_address=client_address,
                        items=st.session_state.invoice_items,
                        subtotal=subtotal,
                        discount=discount,
                        tax=tax,
                        total=total,
                        currency=currency,
                        exchange_rate=exchange_rate,
                        language=language,
                        notes=notes,
                            invoice_type=invoice_type,
                            signature_style=signature_style,
                    )
                    
                    # Update agent_id to current user
                    conn = db.get_connection()
                    cur = conn.cursor()
                    cur.execute("UPDATE invoices SET agent_id=? WHERE id=?", (agent_id, inv["id"]))
                    conn.commit()
                    conn.close()
                    
                    # Deduct stock for each item and log movements
                    for item in st.session_state.invoice_items:
                        if "product_id" in item and item["product_id"]:
                            product = logic.get_product(item["product_id"])
                            if product:
                                new_stock = product["quantity_in_stock"] - item["qty"]
                                logic.update_product(item["product_id"], {
                                    "quantity_in_stock": new_stock
                                })
                                
                                # Log stock movement
                                db.add_stock_movement(
                                    product_id=item["product_id"],
                                    movement_type="OUT",
                                    quantity=item["qty"],
                                    reference_type="INVOICE",
                                    reference_id=inv["id"],
                                    notes=f"Sold via invoice {inv['invoice_number']}",
                                    created_by=st.session_state.user["id"]
                                )
                    
                    # Check for low stock after deduction
                    db.check_low_stock_and_notify()
                    
                    # Log activity
                    db.log_activity(
                        st.session_state.user["id"],
                        st.session_state.user["username"],
                        "create_invoice",
                        f"Created invoice with PDF: {inv['invoice_number']} for {client_name} - Stock deducted"
                    )
                    
                    st.success(f"✅ Invoice saved with number {inv['invoice_number']}. Stock updated automatically.")

                    items = st.session_state.invoice_items.copy()
                    
                    # Enhance invoice dict with created_by info for PDF signature
                    inv_for_pdf = inv.copy()
                    inv_for_pdf['created_by'] = agent_id
                    inv_for_pdf['created_by_name'] = st.session_state.user['username']
                    # include selected signature style if present in session or invoice
                    try:
                        inv_for_pdf['signature_style'] = signature_style
                    except NameError:
                        inv_for_pdf['signature_style'] = inv.get('signature_style', 'standard')
                    # include selected employee signature path from dropdown if available
                    try:
                        if selected_sig_path:
                            inv_for_pdf['signature_path'] = selected_sig_path
                    except NameError:
                        pass
                    
                    pdf_bytes = pdf.build_invoice_pdf(inv_for_pdf, items, settings)
                    st.download_button(
                        "📥 Download Invoice PDF",
                        data=pdf_bytes,
                        file_name=f"{inv['invoice_number']}.pdf",
                        mime="application/pdf",
                    )
                    _reset_invoice_form()


def page_invoices(settings: Dict[str, Any]) -> None:
    st.markdown("# 📄 Invoices Management")
    st.markdown("---")

    # Statistics Cards
    all_invoices = logic.list_invoices()
    # Filter invoices by role
    filtered_invoices = filter_invoices_by_role(all_invoices)
    
    pending_count = sum(1 for inv in filtered_invoices if inv.get("status") == "Pending")
    paid_count = sum(1 for inv in filtered_invoices if inv.get("status") == "Paid")
    cancelled_count = sum(1 for inv in filtered_invoices if inv.get("status") == "Cancelled")
    total_value = sum(inv.get("total", 0) for inv in filtered_invoices if inv.get("status") == "Paid")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <h3 style="margin: 0; font-size: 32px;">{pending_count}</h3>
            <p style="margin: 5px 0 0 0; opacity: 0.9;">Pending</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                    padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <h3 style="margin: 0; font-size: 32px;">{paid_count}</h3>
            <p style="margin: 5px 0 0 0; opacity: 0.9;">Paid</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #ee0979 0%, #ff6a00 100%); 
                    padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <h3 style="margin: 0; font-size: 32px;">{cancelled_count}</h3>
            <p style="margin: 5px 0 0 0; opacity: 0.9;">Cancelled</p>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #183475 0%, #3880fa 100%); 
                    padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <h3 style="margin: 0; font-size: 28px;">${total_value:,.0f}</h3>
            <p style="margin: 5px 0 0 0; opacity: 0.9;">Total Revenue</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Filters, Search and Export
    col_search, col_type, col_status, col_sort, col_export = st.columns([3, 2, 2, 2, 1])
    with col_search:
        search = st.text_input("🔍 Search", placeholder="Invoice # or client name", label_visibility="collapsed")
    with col_type:
        type_filter = st.selectbox("Type", ["All", "Quotation Request", "Commercial Invoice", "Proforma Invoice"])
    with col_status:
        status_filter = st.selectbox("Status", ["All", "Pending", "Paid", "Cancelled"])
    with col_sort:
        sort_by = st.selectbox("Sort by", ["Date (Newest)", "Date (Oldest)", "Total (High)", "Total (Low)"])
    with col_export:
        st.write("")
        if st.button("📤", help="Export to Excel", use_container_width=True):
            st.session_state.show_export = True

    # Export Dialog
    if st.session_state.get("show_export"):
        with st.expander("📊 Export Invoices", expanded=True):
            import pandas as pd
            import io
            from datetime import datetime
            
            col_format, col_download = st.columns([1, 1])
            with col_format:
                export_format = st.radio("Format", ["Excel", "CSV"], horizontal=True)
            
            # Get all filtered invoices for export
            all_invoices = logic.list_invoices(search=search if search else None)
            all_invoices = filter_invoices_by_role(all_invoices)
            if type_filter != "All":
                all_invoices = [inv for inv in all_invoices if inv.get("invoice_type") == type_filter]
            if status_filter != "All":
                all_invoices = [inv for inv in all_invoices if inv.get("status") == status_filter]
            
            with col_download:
                if all_invoices:
                    df = pd.DataFrame(all_invoices)
                    
                    # Select and reorder columns for better readability
                    export_columns = ['invoice_number', 'invoice_type', 'client_name', 'created_by_username', 
                                    'status', 'total', 'currency', 'created_at', 'notes']
                    # Keep only columns that exist
                    export_columns = [col for col in export_columns if col in df.columns]
                    df_export = df[export_columns]
                    
                    # Rename columns for better display
                    df_export = df_export.rename(columns={
                        'invoice_number': 'Invoice Number',
                        'invoice_type': 'Type',
                        'client_name': 'Client',
                        'created_by_username': 'Created By',
                        'status': 'Status',
                        'total': 'Total',
                        'currency': 'Currency',
                        'created_at': 'Date',
                        'notes': 'Notes'
                    })
                    
                    if export_format == "Excel":
                        output = io.BytesIO()
                        with pd.ExcelWriter(output, engine='openpyxl') as writer:
                            df_export.to_excel(writer, index=False, sheet_name='Invoices')
                        output.seek(0)
                        
                        st.download_button(
                            "⬇️ Download Excel",
                            output,
                            file_name=f"invoices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    else:
                        csv_data = df_export.to_csv(index=False)
                        st.download_button(
                            "⬇️ Download CSV",
                            csv_data,
                            file_name=f"invoices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    
                    st.caption(f"📊 {len(all_invoices)} invoices ready for export")
                else:
                    st.warning("No invoices to export")
            
            if st.button("❌ Close"):
                del st.session_state.show_export
                st.rerun()
    
    # Apply filters with role-based filtering
    invoices = logic.list_invoices(search=search if search else None)
    invoices = filter_invoices_by_role(invoices)
    
    # Type filter
    if type_filter != "All":
        invoices = [inv for inv in invoices if inv.get("invoice_type") == type_filter]
    
    # Status filter
    if status_filter != "All":
        invoices = [inv for inv in invoices if inv.get("status") == status_filter]
    
    # Sorting
    if sort_by == "Date (Newest)":
        invoices.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    elif sort_by == "Date (Oldest)":
        invoices.sort(key=lambda x: x.get("created_at", ""))
    elif sort_by == "Total (High)":
        invoices.sort(key=lambda x: x.get("total", 0), reverse=True)
    elif sort_by == "Total (Low)":
        invoices.sort(key=lambda x: x.get("total", 0))

    if not invoices:
        st.info("No invoices match your filters.")
        return

    # Pagination
    items_per_page = 10
    total_pages = (len(invoices) - 1) // items_per_page + 1
    
    if "invoice_page" not in st.session_state:
        st.session_state.invoice_page = 1
    
    col_prev, col_page, col_next = st.columns([1, 3, 1])
    with col_prev:
        if st.button("⬅️ Previous") and st.session_state.invoice_page > 1:
            st.session_state.invoice_page -= 1
            st.rerun()
    with col_page:
        st.markdown(f"<p style='text-align: center; padding: 10px;'>Page {st.session_state.invoice_page} of {total_pages}</p>", unsafe_allow_html=True)
    with col_next:
        if st.button("Next ➡️") and st.session_state.invoice_page < total_pages:
            st.session_state.invoice_page += 1
            st.rerun()

    # Paginate
    start_idx = (st.session_state.invoice_page - 1) * items_per_page
    end_idx = start_idx + items_per_page
    paginated_invoices = invoices[start_idx:end_idx]

    # Display invoice cards
    for inv in paginated_invoices:
        # Get status color and auto-cancel info
        status_colors = {
            "Pending": "#667eea",
            "Paid": "#38ef7d",
            "Cancelled": "#ff6a00"
        }
        status_color = status_colors.get(inv.get("status", "Pending"), "#667eea")
        
        # Calculate days until auto-cancel for Pending invoices
        days_info = ""
        if inv.get("status") == "Pending" and not inv.get("status_locked"):
            # pass the invoice record (dict) to the manager method
            days = InvoiceStatusManager.get_days_until_auto_cancel(inv)
            if days is not None:
                if days > 0:
                    days_info = f" • 🕐 Auto-cancel in {days} business days"
                else:
                    days_info = f" • ⚠️ Eligible for auto-cancel"

        # Get invoice type with icon
        inv_type = inv.get('invoice_type', 'Commercial Invoice')
        type_icon = '📋' if inv_type == 'Quotation Request' else '📄' if inv_type == 'Commercial Invoice' else '📃'
        type_color = '#ff9800' if inv_type == 'Quotation Request' else '#183475'
        
        # Show "Created By" for Admin and Manager only
        current_role = st.session_state.user.get('role', '')
        created_by_info = ""
        if current_role in ['admin', 'manager']:
            created_by = inv.get('created_by_username', 'Unknown')
            created_by_info = f'<p style="margin: 5px 0; color: #999; font-size: 14px;">✍️ Created by: <strong>{created_by}</strong></p>'
        
        with st.container():
            st.markdown(f"""
            <div style="border: 1px solid #e0e0e0; border-radius: 10px; padding: 20px; margin-bottom: 15px; 
                        background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h3 style="margin: 0; color: {type_color};">{type_icon} {inv['invoice_number']}</h3>
                        <p style="margin: 5px 0; color: #666;">👤 {inv['client_name']}</p>
                        <p style="margin: 5px 0; color: #999; font-size: 14px;">📅 {inv['created_at']}</p>
                        {created_by_info}
                        <span style="background: {type_color}; color: white; padding: 4px 12px; 
                                     border-radius: 12px; font-size: 12px; display: inline-block; margin-top: 5px;">
                            {inv_type}
                        </span>
                    </div>
                    <div style="text-align: right;">
                        <div style="background: {status_color}; color: white; padding: 8px 16px; 
                                    border-radius: 20px; display: inline-block; margin-bottom: 10px;">
                            {inv.get('status', 'Pending')}
                        </div>
                        <h3 style="margin: 0; color: #183475;">{inv['total']:.2f} {inv['currency']}</h3>
                        <p style="margin: 5px 0; color: #999; font-size: 12px;">{days_info}</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Action buttons - Different for Quotation Request vs Commercial Invoice
            is_quotation = inv.get('invoice_type') == 'Quotation Request'
            
            if is_quotation:
                # For Quotation Request: View Details + View Items + Convert + PDF
                col_view, col_items, col_convert, col_pdf = st.columns([2, 2, 3, 2])
            else:
                # For Commercial Invoice: View Details + View Items + PDF + Paid + Cancel
                col_view, col_items, col_pdf, col_paid, col_cancel = st.columns([2, 2, 2, 2, 2])
            
            # View Details button (for all invoices)
            with col_view:
                if st.button("👁️ View Details", key=f"view_{inv['id']}"):
                    st.session_state.selected_invoice_id = inv["id"]
            
            # View Items button (for all invoices)
            with col_items:
                if st.button("📦 View Items", key=f"items_{inv['id']}"):
                    st.session_state.show_items_for = inv["id"]
            
            if is_quotation:
                
                # Convert to Commercial Invoice button
                with col_convert:
                    if st.button("🔄 Convert to Commercial Invoice", key=f"convert_{inv['id']}", type="primary"):
                        try:
                            # Update invoice type AND status to Paid
                            conn = db.get_connection()
                            cur = conn.cursor()
                            cur.execute("""
                                UPDATE invoices 
                                SET invoice_type = 'Commercial Invoice',
                                    status = 'Paid'
                                WHERE id = ?
                            """, (inv['id'],))
                            conn.commit()
                            conn.close()
                            
                            # Log activity
                            db.log_activity(
                                st.session_state.user["id"],
                                st.session_state.user["username"],
                                "convert_quotation",
                                f"Converted Quotation {inv['invoice_number']} to Commercial Invoice (Paid)"
                            )
                            
                            st.success(f"✅ Successfully converted {inv['invoice_number']} to Commercial Invoice and marked as Paid!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error converting: {str(e)}")
                
                # PDF Download for Quotation
                with col_pdf:
                    items = logic.invoice_items_from_row(inv)
                    pdf_bytes = pdf.build_invoice_pdf(inv, items, settings)
                    st.download_button(
                        "📥 PDF",
                        data=pdf_bytes,
                        file_name=f"{inv['invoice_number']}.pdf",
                        mime="application/pdf",
                        key=f"pdf_{inv['id']}"
                    )
            else:
                # Standard buttons for Commercial Invoice
                with col_pdf:
                    items = logic.invoice_items_from_row(inv)
                    # Add created_by info for signature lookup
                    inv_for_pdf = inv.copy()
                    if 'agent_id' in inv and inv['agent_id']:
                        inv_for_pdf['created_by'] = inv['agent_id']
                    inv_for_pdf['signature_style'] = inv.get('signature_style', 'standard')
                    pdf_bytes = pdf.build_invoice_pdf(inv_for_pdf, items, settings)
                    st.download_button(
                        "📥 Download PDF",
                        data=pdf_bytes,
                        file_name=f"{inv['invoice_number']}.pdf",
                        mime="application/pdf",
                        key=f"pdf_{inv['id']}"
                    )
                with col_paid:
                    if inv.get("status") == "Pending":
                        # Admin and Accountant can mark as paid
                        if st.session_state.user["role"] in ["admin", "accountant"]:
                            if st.button("✅ Mark as Paid", key=f"paid_{inv['id']}"):
                                result = InvoiceStatusManager.update_status(
                                    inv["id"], 
                                    InvoiceStatus.PAID, 
                                    source="manual", 
                                    lock_status=True
                                )
                                if result["success"]:
                                    # Log activity
                                    db.log_activity(
                                        st.session_state.user["id"],
                                        st.session_state.user["username"],
                                        "mark_paid",
                                        f"Marked invoice as paid: {inv['invoice_number']}"
                                    )
                                    st.success(result["message"])
                                    st.rerun()
                                else:
                                    st.error(result["message"])
                        else:
                            st.caption("🔒 Permission Required")
                with col_cancel:
                    if inv.get("status") == "Pending":
                        # Only Admin can cancel
                        if st.session_state.user["role"] == "admin":
                            if st.button("❌ Cancel", key=f"cancel_{inv['id']}"):
                                result = InvoiceStatusManager.update_status(
                                    inv["id"], 
                                    InvoiceStatus.CANCELLED, 
                                    source="manual", 
                                    lock_status=True
                                )
                                if result["success"]:
                                    # Log activity
                                    db.log_activity(
                                        st.session_state.user["id"],
                                        st.session_state.user["username"],
                                        "cancel_invoice",
                                        f"Cancelled invoice: {inv['invoice_number']}"
                                    )
                                    st.success(result["message"])
                                    st.rerun()
                                else:
                                    st.error(result["message"])
                        else:
                            st.caption("🔒 Admin Only")
            
            # Show items popup with Edit capability (for Quotation) or View only (for Commercial Invoice)
            if "show_items_for" in st.session_state and st.session_state.show_items_for == inv["id"]:
                st.markdown("---")
                st.markdown(f"### 📦 Items in {inv['invoice_number']}")
                
                items = logic.invoice_items_from_row(inv)
                if items:
                    if is_quotation:
                        # Editable items list for Quotation Request
                        if f"editing_items_{inv['id']}" not in st.session_state:
                            # Add unique ID to each item
                            import time
                            for idx, item in enumerate(items):
                                if 'temp_id' not in item:
                                    item['temp_id'] = f"{inv['id']}_{idx}_{int(time.time() * 1000000)}"
                            st.session_state[f"editing_items_{inv['id']}"] = items.copy()
                        
                        edited_items = st.session_state[f"editing_items_{inv['id']}"]
                        
                        # Check if delete was requested from previous run
                        delete_key = f"delete_item_{inv['id']}"
                        if delete_key in st.session_state:
                            temp_id_to_delete = st.session_state[delete_key]
                            # Find and remove item by temp_id
                            edited_items = [item for item in edited_items if item.get('temp_id') != temp_id_to_delete]
                            st.session_state[f"editing_items_{inv['id']}"] = edited_items
                            del st.session_state[delete_key]
                            st.rerun()
                        
                        # Display items using temp_id as unique identifier
                        for i, item in enumerate(edited_items):
                            # Ensure item has temp_id
                            if 'temp_id' not in item:
                                import time
                                item['temp_id'] = f"{inv['id']}_{i}_{int(time.time() * 1000000)}"
                            
                            item_id = item['temp_id']
                            col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 0.5])
                            with col1:
                                edited_items[i]['description'] = st.text_input("Description", value=item['description'], key=f"desc_{item_id}", label_visibility="collapsed")
                            with col2:
                                edited_items[i]['quantity'] = st.number_input("Qty", value=float(item['quantity']), min_value=0.1, step=1.0, key=f"qty_{item_id}", label_visibility="collapsed")
                            with col3:
                                edited_items[i]['unit_price'] = st.number_input("Price", value=float(item['unit_price']), min_value=0.0, step=1.0, key=f"price_{item_id}", label_visibility="collapsed")
                            with col4:
                                st.write(f"${edited_items[i]['quantity'] * edited_items[i]['unit_price']:.2f}")
                            with col5:
                                # Store temp_id to delete (not index!)
                                if st.button("🗑️", key=f"del_{item_id}"):
                                    st.session_state[f"delete_item_{inv['id']}"] = item_id
                                    st.rerun()
                        
                        # Add new item button
                        if st.button("➕ Add Item", key=f"add_item_{inv['id']}"):
                            edited_items.append({
                                'description': 'New Item',
                                'quantity': 1.0,
                                'unit_price': 0.0,
                                'unit': 'pcs'
                            })
                            st.rerun()
                        
                        # Calculate new totals
                        new_subtotal = sum(item['quantity'] * item['unit_price'] for item in edited_items)
                        discount_percent = (inv['discount'] / inv['subtotal'] * 100) if inv['subtotal'] > 0 else 0
                        tax_percent = (inv['tax'] / (inv['subtotal'] - inv['discount']) * 100) if (inv['subtotal'] - inv['discount']) > 0 else 0
                        
                        new_discount = new_subtotal * (discount_percent / 100)
                        new_tax = (new_subtotal - new_discount) * (tax_percent / 100)
                        new_total = new_subtotal - new_discount + new_tax
                        
                        st.markdown("---")
                        col_sub, col_disc, col_tax, col_total = st.columns(4)
                        with col_sub:
                            st.metric("Subtotal", f"${new_subtotal:.2f}")
                        with col_disc:
                            st.metric("Discount", f"${new_discount:.2f}")
                        with col_tax:
                            st.metric("Tax", f"${new_tax:.2f}")
                        with col_total:
                            st.metric("**Total**", f"**${new_total:.2f}**")
                        
                        # Save and Close buttons
                        col_save, col_close = st.columns(2)
                        with col_save:
                            if st.button("💾 Save Changes", key=f"save_items_{inv['id']}", type="primary"):
                                try:
                                    import json
                                    conn = db.get_connection()
                                    cur = conn.cursor()
                                    cur.execute("""
                                        UPDATE invoices 
                                        SET items_json = ?,
                                            subtotal = ?,
                                            discount = ?,
                                            tax = ?,
                                            total = ?
                                        WHERE id = ?
                                    """, (json.dumps(edited_items), new_subtotal, new_discount, new_tax, new_total, inv['id']))
                                    conn.commit()
                                    conn.close()
                                    
                                    db.log_activity(
                                        st.session_state.user["id"],
                                        st.session_state.user["username"],
                                        "edit_quotation",
                                        f"Updated items in Quotation {inv['invoice_number']}"
                                    )
                                    
                                    # Clear editing state
                                    del st.session_state[f"editing_items_{inv['id']}"]
                                    del st.session_state.show_items_for
                                    
                                    st.success("✅ Items updated successfully!")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"❌ Error saving: {str(e)}")
                        
                        with col_close:
                            if st.button("❌ Close", key=f"close_items_{inv['id']}"):
                                if f"editing_items_{inv['id']}" in st.session_state:
                                    del st.session_state[f"editing_items_{inv['id']}"]
                                del st.session_state.show_items_for
                                st.rerun()
                    else:
                        # Read-only view for Commercial Invoice
                        for i, item in enumerate(items, 1):
                            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                            with col1:
                                st.write(f"**{i}. {item['description']}**")
                            with col2:
                                st.write(f"Qty: {item['quantity']}")
                            with col3:
                                st.write(f"${item['unit_price']:.2f}")
                            with col4:
                                st.write(f"${item['quantity'] * item['unit_price']:.2f}")
                        
                        st.markdown("---")
                        col_sub, col_disc, col_tax, col_total = st.columns(4)
                        with col_sub:
                            st.metric("Subtotal", f"${inv['subtotal']:.2f}")
                        with col_disc:
                            st.metric("Discount", f"${inv['discount']:.2f}")
                        with col_tax:
                            st.metric("Tax", f"${inv['tax']:.2f}")
                        with col_total:
                            st.metric("**Total**", f"**${inv['total']:.2f}**")
                        
                        if st.button("❌ Close", key=f"close_items_{inv['id']}"):
                            del st.session_state.show_items_for
                            st.rerun()
                else:
                    st.info("No items found")
                
                st.markdown("---")

    # Invoice detail view
    if "selected_invoice_id" in st.session_state:
        st.markdown("---")
        st.markdown('<h3 class="section-header"><span class="section-header-icon">📋</span>Invoice Details</h3>', unsafe_allow_html=True)
        invoice = logic.get_invoice(st.session_state.selected_invoice_id)
        
        if invoice:
            st.markdown(f"**Invoice #{invoice['invoice_number']} – {invoice['client_name']}**")
            st.write(f"Date: {invoice['created_at']} – Status: {invoice['status']}")

            items = logic.invoice_items_from_row(invoice)
            if items:
                table_rows = [
                    {
                        "#": i,
                        "Description": it["description"],
                        "Unit": it.get("unit", "pcs"),
                        "Qty": it["quantity"],
                        "Unit Price": f"{it['unit_price']:.2f}",
                        "Total": f"{it['quantity'] * it['unit_price']:.2f}",
                    }
                    for i, it in enumerate(items, start=1)
                ]
                st.dataframe(table_rows, use_container_width=True, hide_index=True)

            col_totals1, col_totals2 = st.columns(2)
            with col_totals1:
                st.metric("Subtotal", f"{invoice['subtotal']:.2f}")
                st.metric("Discount", f"{invoice['discount']:.2f}")
            with col_totals2:
                st.metric("Tax", f"{invoice['tax']:.2f}")
                st.metric("Total", f"{invoice['total']:.2f}")

            st.markdown("**Notes**")
            st.write(invoice.get("notes") or "")
            
            if st.button("Close Details"):
                del st.session_state.selected_invoice_id
                st.rerun()


def page_user_management(settings: Dict[str, Any]) -> None:
    st.markdown("# 👥 User Management")
    st.markdown("---")
    
    # Check if admin or manager
    user_role = st.session_state.user["role"]
    if user_role not in ["admin", "manager"]:
        st.warning("⚠️ User Management is only accessible to Administrators and Managers.")
        return
    
    # Show role permissions guide
    with st.expander("ℹ️ Role Permissions Guide"):
        st.markdown("""
        ### 👑 Admin
        - Full system access
        - Manage all users and permissions
        - View all data and reports
        - System configuration
        
        ### 👔 Manager
        - Manage users (except Admin)
        - View all data and reports
        - Cannot modify system settings
        
        ### 💼 Sales Agent
        - Create and manage own quotations
        - Convert approved quotations to invoices
        - View own sales performance
        - **Cannot see:** Purchase costs, other agents' sales
        
        ### 📦 Purchase Agent
        - Create and manage purchase orders
        - View and update products
        - Track purchase costs
        - **Cannot see:** Sales data, profit margins
        
        ### 🏪 Warehouse Manager
        - Manage product inventory
        - Update stock levels
        - View purchase orders (read-only)
        - Generate stock reports
        """)
    
    st.markdown("---")
    
    # Add new user form
    st.markdown('<h3 class="section-header"><span class="section-header-icon">➕</span>Add New User</h3>', unsafe_allow_html=True)
    with st.form("add_user_form"):
        col1, col2 = st.columns(2)
        with col1:
            new_username = st.text_input("Username *", placeholder="Enter username")
            new_full_name = st.text_input("Full Name", placeholder="Enter full name (optional)")
        with col2:
            new_password = st.text_input("Password *", type="password", placeholder="Enter password")
            new_role = st.selectbox("Role *", [
                "admin",
                "manager", 
                "sales_agent",
                "purchase_agent",
                "warehouse_manager",
                "agent",  # Legacy
                "accountant",  # Legacy
                "viewer"  # Legacy
            ], format_func=lambda x: get_role_display_name(x) if x in ['admin', 'manager', 'sales_agent', 'purchase_agent', 'warehouse_manager'] else x.title())
        
        add_user_btn = st.form_submit_button("➕ Add User", use_container_width=True)
        
        if add_user_btn:
            if not new_username or not new_password:
                st.error("Username and password are required.")
            else:
                conn = db.get_connection()
                cur = conn.cursor()
                try:
                    # Check if username already exists
                    cur.execute("SELECT id FROM users WHERE username = ?", (new_username,))
                    if cur.fetchone():
                        st.error(f"Username '{new_username}' already exists.")
                    else:
                        # Check if role column exists
                        cur.execute("PRAGMA table_info(users)")
                        columns = {row["name"] for row in cur.fetchall()}
                        
                        # Create user
                        if "full_name" in columns:
                            cur.execute(
                                "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                                (new_username, hash_password(new_password), new_role, new_full_name or None)
                            )
                        else:
                            cur.execute(
                                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                                (new_username, hash_password(new_password), new_role)
                            )
                        conn.commit()
                        
                        # Log activity
                        db.log_activity(
                            st.session_state.user["id"],
                            st.session_state.user["username"],
                            "create_user",
                            f"Created user: {new_username} (Role: {new_role})"
                        )
                        
                        st.success(f"✅ User '{new_username}' created successfully!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error creating user: {str(e)}")
                finally:
                    conn.close()
    
    st.markdown("---")
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📋</span>Existing Users</h3>', unsafe_allow_html=True)
    
    # Load and display users
    conn = db.get_connection()
    cur = conn.cursor()
    
    # Check if full_name or signature_path column exists
    cur.execute("PRAGMA table_info(users)")
    columns = {row["name"] for row in cur.fetchall()}
    has_full_name = "full_name" in columns
    has_signature = "signature_path" in columns
    
    # Build select list dynamically to include optional columns
    select_cols = ["id", "username", "role", "created_at", "last_login"]
    if has_full_name:
        select_cols.insert(2, "full_name")
    if has_signature:
        select_cols.append("signature_path")

    cur.execute(f"SELECT {', '.join(select_cols)} FROM users ORDER BY created_at DESC")
    users = [dict(row) for row in cur.fetchall()]
    conn.close()
    
    if users:
        # Display as table
        for user in users:
            with st.container():
                cols = st.columns([2, 2, 2, 2, 2, 2])
                
                # Username & Full Name
                name_display = user.get('full_name') or user['username']
                cols[0].write(f"**{name_display}**")
                if user.get('full_name'):
                    cols[0].caption(f"@{user['username']}")
                # Signature thumbnail if available
                sig_path = user.get('signature_path')
                try:
                    if sig_path:
                        from pathlib import Path
                        if Path(sig_path).exists():
                            cols[0].image(sig_path, width=64)
                except Exception:
                    pass
                
                # Role with icon
                role_display = get_role_display_name(user['role'])
                cols[1].write(role_display)
                
                # Created date
                created_date = user['created_at'][:10] if user.get('created_at') else 'N/A'
                cols[2].write(f"📅 {created_date}")
                
                # Last login
                last_login = user.get('last_login')
                if last_login:
                    cols[3].write(f"🕐 {last_login[:10]}")
                else:
                    cols[3].write("🕐 Never")
                
                # Edit role button
                if user['username'] != 'admin' or user_role == 'admin':
                    if cols[4].button("✏️ Edit", key=f"edit_user_{user['id']}"):
                        st.session_state[f'editing_user_{user["id"]}'] = True
                        st.rerun()
                
                # Delete button
                if user['username'] != 'admin':
                    if cols[5].button("🗑️ Delete", key=f"del_user_{user['id']}"):
                        conn = db.get_connection()
                        cur = conn.cursor()
                        cur.execute("DELETE FROM users WHERE id = ?", (user['id'],))
                        conn.commit()
                        conn.close()
                        
                        # Log activity
                        db.log_activity(
                            st.session_state.user["id"],
                            st.session_state.user["username"],
                            "delete_user",
                            f"Deleted user: {user['username']}"
                        )
                        
                        st.success(f"User '{user['username']}' deleted.")
                        st.rerun()
                else:
                    cols[5].write("🔒 Protected")
                
                # Edit form (shown below if editing)
                if st.session_state.get(f'editing_user_{user["id"]}', False):
                    with st.form(f"edit_form_{user['id']}"):
                        st.markdown(f"### Editing: {user['username']}")
                        edit_col1, edit_col2 = st.columns(2)
                        
                        with edit_col1:
                            new_role_edit = st.selectbox(
                                "New Role",
                                ["admin", "manager", "sales_agent", "purchase_agent", "warehouse_manager", "agent", "accountant", "viewer"],
                                index=["admin", "manager", "sales_agent", "purchase_agent", "warehouse_manager", "agent", "accountant", "viewer"].index(user['role']) if user['role'] in ["admin", "manager", "sales_agent", "purchase_agent", "warehouse_manager", "agent", "accountant", "viewer"] else 0,
                                format_func=lambda x: get_role_display_name(x) if x in ['admin', 'manager', 'sales_agent', 'purchase_agent', 'warehouse_manager'] else x.title(),
                                key=f"role_select_{user['id']}"
                            )
                        
                        with edit_col2:
                            new_full_name_edit = st.text_input(
                                "Full Name",
                                value=user.get('full_name') or '',
                                key=f"fullname_input_{user['id']}"
                            )
                            signature_file = st.file_uploader("Upload Signature (PNG/JPG)", type=["png", "jpg", "jpeg"], key=f"sig_upload_{user['id']}")
                        
                        col_save, col_cancel = st.columns(2)
                        save_btn = col_save.form_submit_button("💾 Save Changes", use_container_width=True)
                        cancel_btn = col_cancel.form_submit_button("❌ Cancel", use_container_width=True)
                        
                        if save_btn:
                            conn = db.get_connection()
                            cur = conn.cursor()
                            
                            # Update role and full_name
                            if has_full_name:
                                cur.execute(
                                    "UPDATE users SET role = ?, full_name = ? WHERE id = ?",
                                    (new_role_edit, new_full_name_edit or None, user['id'])
                                )
                            else:
                                cur.execute(
                                    "UPDATE users SET role = ? WHERE id = ?",
                                    (new_role_edit, user['id'])
                                )

                            # Handle signature upload if provided
                            if signature_file is not None:
                                import os
                                os.makedirs("assets/signatures", exist_ok=True)
                                try:
                                    ext = signature_file.type.split('/')[-1] if signature_file.type else 'png'
                                    safe_name = f"user_{user['id']}_{user['username']}.{ext}"
                                    saved_path = os.path.join("assets", "signatures", safe_name)
                                    with open(saved_path, "wb") as f:
                                        f.write(signature_file.getvalue())

                                    # Ensure signature_path column exists then update
                                    try:
                                        cur.execute("PRAGMA table_info(users)")
                                        cols = {r["name"] for r in cur.fetchall()}
                                        if "signature_path" in cols:
                                            cur.execute("UPDATE users SET signature_path = ? WHERE id = ?", (saved_path, user['id']))
                                    except Exception:
                                        pass
                                except Exception as e:
                                    st.error(f"Failed to save signature: {e}")

                            conn.commit()
                            conn.close()
                            
                            # Log activity
                            db.log_activity(
                                st.session_state.user["id"],
                                st.session_state.user["username"],
                                "edit_user",
                                f"Updated user {user['username']}: Role changed to {new_role_edit}"
                            )
                            
                            st.session_state[f'editing_user_{user["id"]}'] = False
                            st.success("✅ User updated successfully!")
                            st.rerun()
                        
                        if cancel_btn:
                            st.session_state[f'editing_user_{user["id"]}'] = False
                            st.rerun()
                
                st.markdown("---")
    else:
        st.info("No users found.")


def page_activity_logs(settings: Dict[str, Any]) -> None:
    st.markdown("# 📊 Activity Logs")
    st.markdown("---")
    
    # Check if admin
    if st.session_state.user["role"] != "admin":
        st.warning("⚠️ Activity Logs are only accessible to administrators.")
        return
    
    # Filters
    st.markdown('<h3 class="section-header"><span class="section-header-icon">🔍</span>Filters</h3>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Get all users for filter
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT username FROM activity_logs ORDER BY username")
        usernames = ["All"] + [row["username"] for row in cur.fetchall()]
        conn.close()
        selected_user = st.selectbox("User", usernames)
    
    with col2:
        action_types = [
            "All", "login", "create_invoice", "edit_invoice", "delete_invoice",
            "mark_paid", "create_client", "create_product", "create_user", "delete_user"
        ]
        selected_action = st.selectbox("Action Type", action_types)
    
    with col3:
        date_filter = st.date_input("Date", value=None)
    
    # Build query
    conn = db.get_connection()
    cur = conn.cursor()
    
    query = "SELECT * FROM activity_logs WHERE 1=1"
    params = []
    
    if selected_user != "All":
        query += " AND username = ?"
        params.append(selected_user)
    
    if selected_action != "All":
        query += " AND action = ?"
        params.append(selected_action)
    
    if date_filter:
        query += " AND DATE(created_at) = ?"
        params.append(str(date_filter))
    
    query += " ORDER BY created_at DESC LIMIT 500"
    
    cur.execute(query, params)
    logs = [dict(row) for row in cur.fetchall()]
    conn.close()
    
    st.markdown("---")
    st.markdown(f"### 📝 Activity Records ({len(logs)} entries)")
    
    if logs:
        for log in logs:
            with st.container():
                cols = st.columns([2, 2, 2, 4])
                cols[0].write(f"**{log['created_at'][:19]}**")
                cols[1].write(f"👤 {log['username']}")
                cols[2].write(f"🔹 {log['action']}")
                cols[3].write(log['details'] if log['details'] else '')
                st.markdown("---")
    else:
        st.info("No activity logs found for the selected filters.")


def page_settings(settings: Dict[str, Any]) -> None:
    st.markdown("# ⚙️ System Settings")
    st.markdown("---")
    
    # Check if admin
    if st.session_state.user["role"] != "admin":
        st.warning("⚠️ Settings are only accessible to administrators.")
        return

    # Company Settings
    st.markdown('<h3 class="section-header"><span class="section-header-icon">🏢</span>Company Settings</h3>', unsafe_allow_html=True)
    with st.form("settings_form"):
        # Basic Information
        col1, col2 = st.columns(2)
        with col1:
            company_name = st.text_input("Company Name", value=settings.get("company_name", ""))
            company_phone = st.text_input("📞 Phone", value=settings.get("company_phone", ""))
            company_email = st.text_input("📧 Email", value=settings.get("company_email", ""))
        with col2:
            company_tax_id = st.text_input("Tax ID", value=settings.get("company_tax_id", ""))
            company_cr_number = st.text_input("CR Number", value=settings.get("company_cr_number", ""))
            company_website = st.text_input("🌐 Website", value=settings.get("company_website", ""))
        
        company_address = st.text_area("📍 Company Address", value=settings.get("company_address", ""), height=60)
        default_currency = st.text_input("Default Currency", value=settings.get("default_currency", "USD"))
        default_language = st.selectbox(
            "Default Language",
            ["English", "Arabic"],
            index=0 if settings.get("default_language") == "English" else 1,
        )

        logo_file = st.file_uploader("Logo (PNG recommended)", type=["png", "jpg", "jpeg"])
        
        submitted = st.form_submit_button("Save Settings")
        
        if submitted:
            logo_path = settings.get("logo_path") or "assets/logo.png"
            
            # Handle logo upload if provided
            if logo_file is not None:
                import os
                import tempfile
                os.makedirs("assets", exist_ok=True)
                
                try:
                    # Use a temporary file first to avoid permission issues
                    saved_path = "assets/logo.png"
                    logo_bytes = logo_file.getvalue()
                    
                    # Write the file
                    with open(saved_path, "wb") as f:
                        f.write(logo_bytes)
                    logo_path = saved_path
                    st.success("Logo uploaded successfully!")
                except PermissionError:
                    st.error("Permission denied: Cannot write to assets/logo.png. Please check file permissions.")
                    logo_path = settings.get("logo_path") or "assets/logo.png"
                except Exception as e:
                    st.error(f"Error uploading logo: {str(e)}")
                    logo_path = settings.get("logo_path") or "assets/logo.png"
            else:
                logo_path = settings.get("logo_path") or "assets/logo.png"
            
            # Update settings
            logic.update_settings({
                "company_name": company_name,
                "company_address": company_address,
                "company_phone": company_phone,
                "company_email": company_email,
                "company_website": company_website,
                "company_tax_id": company_tax_id,
                "company_cr_number": company_cr_number,
                "logo_path": logo_path,
                "default_currency": default_currency,
                "default_language": default_language,
            })
            st.success("Settings saved successfully!")
            st.rerun()

    st.markdown("#### Preview")
    st.write("Current logo & header preview:")
    from pathlib import Path
    if Path(settings.get("logo_path") or "assets/logo.png").exists():
        st.image(settings.get("logo_path") or "assets/logo.png", width=150, caption="Company Logo")
    st.write(f"**{settings.get('company_name', '')}**")
    st.write(settings.get("company_address", ""))
    
    # Employee Management
    st.markdown('<h3 class="section-header"><span class="section-header-icon">👥</span>Employee Management</h3>', unsafe_allow_html=True)
    
    with st.form("add_employee_form"):
        emp_name = st.text_input("Employee Name")
        emp_role = st.selectbox("Role", options=["agent", "admin"])
        emp_email = st.text_input("Email")
        add_emp = st.form_submit_button("Add Employee")
        
        if add_emp and emp_name:
            create_employee(emp_name, emp_role, emp_email)
            st.success(f"Employee '{emp_name}' added successfully.")
            st.rerun()

    st.markdown("#### Existing Employees")
    employees = load_employees()
    if employees:
        for e in employees:
            cols = st.columns([4, 2, 2, 2])
            cols[0].write(e["name"])
            cols[1].write(e.get("role", ""))
            cols[2].write(e.get("email", ""))
            if cols[3].button("Delete", key=f"del_emp_{e['id']}"):
                delete_employee(e['id'])
                st.success("Employee deleted.")
                st.rerun()
    else:
        st.info("No employees yet.")


# ============================================================================
# NEW PAGES FOR ROLE-BASED ACCESS
# ============================================================================

def page_manage_roles(settings: Dict[str, Any]) -> None:
    """Manage Roles - View and configure role permissions"""
    st.markdown("# 🔐 Manage Roles & Permissions")
    st.markdown("---")
    
    user_role = st.session_state.user.get('role')
    
    # Only Admin and Manager can access
    if user_role not in ['admin', 'manager']:
        st.error("🚫 Access Denied: Only Admin and Manager can manage roles.")
        return
    
    st.markdown("### 📋 Role Definitions & Permissions")
    
    # Define role capabilities
    role_permissions = {
        'admin': {
            'name_ar': '👑 Admin (مدير النظام)',
            'name_en': 'Administrator',
            'description': 'Full system access with all permissions',
            'description_ar': 'وصول كامل للنظام مع جميع الصلاحيات',
            'pages': ['Dashboard', 'Create Invoice', 'Invoices', 'Quotations', 'Purchase Orders', 
                     'Products', 'Clients', 'Sales Reports', 'User Management', 'Manage Roles',
                     'Activity Logs', 'Stock Reports', 'Settings'],
            'capabilities': [
                '✅ View all data across the system',
                '✅ Create, edit, delete all records',
                '✅ Manage users and assign roles',
                '✅ View all financial reports',
                '✅ Configure system settings',
                '✅ Access activity logs'
            ]
        },
        'manager': {
            'name_ar': '👔 Manager (مدير)',
            'name_en': 'Manager',
            'description': 'Management access to oversee operations',
            'description_ar': 'وصول إداري للإشراف على العمليات',
            'pages': ['Dashboard', 'Create Invoice', 'Invoices', 'Quotations', 'Purchase Orders',
                     'Products', 'Clients', 'Sales Reports', 'User Management', 'Stock Reports', 'Settings'],
            'capabilities': [
                '✅ View all sales and purchase data',
                '✅ Create and manage invoices',
                '✅ View sales team performance',
                '✅ Manage products and inventory',
                '✅ Manage users (except Admin)',
                '❌ Cannot access Activity Logs'
            ]
        },
        'sales_agent': {
            'name_ar': '💼 Sales Agent (موظف مبيعات)',
            'name_en': 'Sales Agent',
            'description': 'Sales operations and client management',
            'description_ar': 'عمليات المبيعات وإدارة العملاء',
            'pages': ['My Dashboard', 'Create Invoice', 'My Invoices', 'Quotations', 'Products', 'Clients'],
            'capabilities': [
                '✅ Create quotations and invoices',
                '✅ View own invoices only',
                '✅ View own quotations only',
                '✅ View own clients only',
                '✅ View products (no purchase prices)',
                '❌ Cannot view other agents data',
                '❌ Cannot access financial reports',
                '❌ Cannot manage users'
            ]
        },
        'purchase_agent': {
            'name_ar': '📦 Purchase Agent (موظف مشتريات)',
            'name_en': 'Purchase Agent',
            'description': 'Purchase operations and supplier management',
            'description_ar': 'عمليات الشراء وإدارة الموردين',
            'pages': ['My Dashboard', 'Purchase Orders', 'Products'],
            'capabilities': [
                '✅ Create purchase orders',
                '✅ View own purchase orders only',
                '✅ View products with purchase prices',
                '✅ Update stock levels',
                '❌ Cannot view sales data',
                '❌ Cannot create invoices',
                '❌ Cannot manage users'
            ]
        },
        'warehouse_manager': {
            'name_ar': '🏪 Warehouse Manager (مسؤول مخزن)',
            'name_en': 'Warehouse Manager',
            'description': 'Inventory management and stock control',
            'description_ar': 'إدارة المخزون ومراقبة المخزون',
            'pages': ['Inventory Dashboard', 'Products', 'Stock Reports', 'Purchase Orders (View Only)'],
            'capabilities': [
                '✅ View all products and stock levels',
                '✅ Update stock quantities',
                '✅ View stock movement history',
                '✅ View purchase orders (read-only)',
                '✅ Receive notifications for low stock',
                '❌ Cannot create invoices or orders',
                '❌ Cannot manage users'
            ]
        }
    }
    
    # Display roles in tabs
    tabs = st.tabs([role_permissions[r]['name_en'] for r in ['admin', 'manager', 'sales_agent', 'purchase_agent', 'warehouse_manager']])
    
    for idx, role_key in enumerate(['admin', 'manager', 'sales_agent', 'purchase_agent', 'warehouse_manager']):
        with tabs[idx]:
            role_info = role_permissions[role_key]
            
            st.markdown(f"## {role_info['name_ar']}")
            st.markdown(f"**{role_info['description']}**")
            st.markdown(f"*{role_info['description_ar']}*")
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 📄 Accessible Pages")
                for page in role_info['pages']:
                    st.markdown(f"- {page}")
            
            with col2:
                st.markdown("### ⚡ Capabilities")
                for cap in role_info['capabilities']:
                    st.markdown(cap)
    
    st.markdown("---")
    
    # Current Users by Role
    st.markdown("### 👥 Users by Role")
    
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT role, COUNT(*) as count 
        FROM users 
        WHERE role IS NOT NULL
        GROUP BY role
    """)
    role_counts = {row['role']: row['count'] for row in cur.fetchall()}
    conn.close()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        count = role_counts.get('admin', 0)
        st.metric("👑 Admin", count)
    with col2:
        count = role_counts.get('manager', 0)
        st.metric("👔 Manager", count)
    with col3:
        count = role_counts.get('sales_agent', 0)
        st.metric("💼 Sales", count)
    with col4:
        count = role_counts.get('purchase_agent', 0)
        st.metric("📦 Purchase", count)
    with col5:
        count = role_counts.get('warehouse_manager', 0)
        st.metric("🏪 Warehouse", count)
    
    st.markdown("---")
    
    st.info("💡 **Tip:** To assign roles to users, go to **User Management** page.")


def page_my_dashboard(settings: Dict[str, Any], role: str) -> None:
    """Personal dashboard for Sales Agent or Purchase Agent"""
    username = st.session_state.user['username']
    
    if role == 'sales_agent':
        st.markdown("# 💼 My Sales Dashboard")
        st.markdown(f"### Welcome, {username}!")
        st.markdown("---")
        
        # Get personal stats
        conn = db.get_connection()
        cur = conn.cursor()
        
        # My Quotations
        cur.execute("SELECT COUNT(*) as count FROM quotations WHERE created_by = ?", (username,))
        my_quotations = cur.fetchone()['count']
        
        # My Invoices (filter by agent_id)
        user_id = st.session_state.user["id"]
        cur.execute("SELECT COUNT(*) as count, COALESCE(SUM(total), 0) as revenue FROM invoices WHERE agent_id = ?", (user_id,))
        invoice_stats = cur.fetchone()
        my_invoices = invoice_stats['count']
        my_revenue = invoice_stats['revenue']
        
        conn.close()
        
        # Clickable Metrics Cards
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"📋 My Quotations\n\n{my_quotations}", key="dash_quotations", use_container_width=True):
                st.session_state.selected_page = "Quotations"
                st.rerun()
        with col2:
            if st.button(f"📄 My Invoices\n\n{my_invoices}", key="dash_invoices", use_container_width=True):
                st.session_state.selected_page = "My Invoices"
                st.rerun()
        with col3:
            st.metric("My Revenue", f"${my_revenue:,.2f}")
        
        st.info("💡 Tip: Create quotations and convert them to invoices to track your sales performance!")
    
    elif role == 'purchase_agent':
        st.markdown("# 📦 My Purchase Dashboard")
        st.markdown(f"### Welcome, {username}!")
        st.markdown("---")
        
        # Get personal stats
        conn = db.get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT 
                COUNT(*) as count,
                COALESCE(SUM(purchase_price * quantity), 0) as total_cost,
                COALESCE(SUM(quantity), 0) as total_items
            FROM purchase_orders 
            WHERE created_by = ?
        """, (username,))
        stats = cur.fetchone()
        conn.close()
        
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("My Purchases", stats['count'])
        with col2:
            st.metric("Total Cost", f"${stats['total_cost']:,.2f}")
        with col3:
            st.metric("Items Purchased", int(stats['total_items']))
        
        st.info("💡 Tip: Record all your purchases to keep track of inventory costs!")


def page_inventory_dashboard(settings: Dict[str, Any]) -> None:
    """Inventory dashboard for Warehouse Manager - Simplified view focused on stock management"""
    st.markdown("# 🏪 Warehouse Management System")
    st.markdown("### Welcome, Warehouse Manager!")
    st.markdown("---")
    
    conn = db.get_connection()
    cur = conn.cursor()
    
    # Total products
    cur.execute("SELECT COUNT(*) as count FROM products WHERE is_active = 1")
    total_products = cur.fetchone()['count']
    
    # Low stock (need attention)
    cur.execute("SELECT COUNT(*) as count FROM products WHERE quantity_in_stock <= 10 AND quantity_in_stock > 0 AND is_active = 1")
    low_stock = cur.fetchone()['count']
    
    # Out of stock (urgent)
    cur.execute("SELECT COUNT(*) as count FROM products WHERE quantity_in_stock = 0 AND is_active = 1")
    out_of_stock = cur.fetchone()['count']
    
    # Total inventory value
    cur.execute("SELECT COALESCE(SUM(unit_price * quantity_in_stock), 0) as value FROM products WHERE is_active = 1")
    total_value = cur.fetchone()['value']
    
    # Stock Metrics Cards
    st.markdown('<h3 class="section-header"><span class="section-header-icon">📊</span>Stock Overview</h3>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                <div class="gradient-card-icon">📦</div>
                <div class="gradient-card-label">Total Products</div>
                <div class="gradient-card-number">{total_products}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                <div class="gradient-card-icon">⚠️</div>
                <div class="gradient-card-label">Low Stock</div>
                <div class="gradient-card-number">{low_stock}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
                <div class="gradient-card-icon">🚨</div>
                <div class="gradient-card-label">Out of Stock</div>
                <div class="gradient-card-number">{out_of_stock}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #30cfd0 0%, #330867 100%);">
                <div class="gradient-card-icon">💰</div>
                <div class="gradient-card-label">Inventory Value</div>
                <div class="gradient-card-number">${total_value:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Alerts Section
    if out_of_stock > 0 or low_stock > 0:
        st.markdown('<h3 class="section-header"><span class="section-header-icon">🔔</span>Stock Alerts</h3>', unsafe_allow_html=True)
        
        if out_of_stock > 0:
            st.error(f"🚨 **URGENT:** {out_of_stock} products are out of stock! Please reorder immediately.")
            
            # Show out of stock products
            cur.execute("""
                SELECT item_code, name, quantity_in_stock, unit_price 
                FROM products 
                WHERE quantity_in_stock = 0 AND is_active = 1
                ORDER BY name
                LIMIT 5
            """)
            out_products = [dict(row) for row in cur.fetchall()]
            
            for prod in out_products:
                st.warning(f"📦 **{prod['name']}** (Code: {prod['item_code']}) - Stock: {prod['quantity_in_stock']}")
        
        if low_stock > 0:
            st.warning(f"⚠️ {low_stock} products are running low on stock. Consider reordering soon.")
            
            # Show low stock products
            cur.execute("""
                SELECT item_code, name, quantity_in_stock, unit_price 
                FROM products 
                WHERE quantity_in_stock <= 10 AND quantity_in_stock > 0 AND is_active = 1
                ORDER BY quantity_in_stock ASC
                LIMIT 5
            """)
            low_products = [dict(row) for row in cur.fetchall()]
            
            for prod in low_products:
                st.info(f"📦 **{prod['name']}** (Code: {prod['item_code']}) - Stock: {prod['quantity_in_stock']} units")
    else:
        st.success("✅ All products are well stocked!")
    
    conn.close()
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    st.info("💡 **Quick Actions:** Go to **Products** page to add/update items, or **Stock Reports** to view detailed analytics.")


def page_quotations(settings: Dict[str, Any]) -> None:
    """Quotations management page with create form"""
    st.markdown("# 📋 Quotations Management")
    st.markdown("---")
    
    user_role = st.session_state.user['role']
    username = st.session_state.user['username']
    user_id = st.session_state.user.get('id')
    
    # Create New Quotation Form
    if user_role in ['admin', 'manager', 'sales_agent']:
        with st.expander("➕ Create New Quotation", expanded=False):
            st.markdown("### 📝 New Quotation Request")
            
            # Client Selection
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, name, phone FROM clients ORDER BY name")
            clients = [dict(row) for row in cur.fetchall()]
            conn.close()
            
            if not clients:
                st.warning("⚠️ No active clients found. Please add clients first.")
            else:
                client_options = {f"{c['name']} ({c['phone']})": c['id'] for c in clients}
                selected_client = st.selectbox("Select Client", options=list(client_options.keys()))
                client_id = client_options[selected_client]
                
                # Items
                st.markdown("#### 📦 Items")
                if 'quotation_items' not in st.session_state:
                    st.session_state.quotation_items = []
                
                # Add item form
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                with col1:
                    item_name = st.text_input("Item Description", key="q_item_name")
                with col2:
                    item_qty = st.number_input("Qty", min_value=1, value=1, key="q_item_qty")
                with col3:
                    item_price = st.number_input("Price", min_value=0.0, value=0.0, key="q_item_price")
                with col4:
                    if st.button("➕ Add", key="q_add_item"):
                        if item_name:
                            st.session_state.quotation_items.append({
                                "description": item_name,
                                "quantity": item_qty,
                                "unit_price": item_price,
                                "total": item_qty * item_price
                            })
                            st.rerun()
                
                # Show items
                if st.session_state.quotation_items:
                    st.markdown("**Items Added:**")
                    for idx, item in enumerate(st.session_state.quotation_items):
                        col_a, col_b = st.columns([4, 1])
                        with col_a:
                            st.write(f"{idx+1}. {item['description']} - {item['quantity']} x ${item['unit_price']:.2f} = ${item['total']:.2f}")
                        with col_b:
                            if st.button("🗑️", key=f"q_remove_{idx}"):
                                st.session_state.quotation_items.pop(idx)
                                st.rerun()
                    
                    subtotal = sum(item['total'] for item in st.session_state.quotation_items)
                    
                    # Additional fields
                    col_x, col_y, col_z = st.columns(3)
                    with col_x:
                        discount = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, value=0.0, key="q_discount")
                    with col_y:
                        tax = st.number_input("Tax (%)", min_value=0.0, value=0.0, key="q_tax")
                    with col_z:
                        valid_days = st.number_input("Valid for (days)", min_value=1, value=30, key="q_valid_days")
                    
                    discount_amount = subtotal * (discount / 100)
                    after_discount = subtotal - discount_amount
                    tax_amount = after_discount * (tax / 100)
                    total = after_discount + tax_amount
                    
                    st.markdown(f"### Total: ${total:,.2f}")
                    
                    notes = st.text_area("Notes (Optional)", key="q_notes")
                    
                    if st.button("✅ Create Quotation", type="primary", key="q_create"):
                        try:
                            import json
                            from datetime import datetime, timedelta
                            
                            conn = db.get_connection()
                            cur = conn.cursor()
                            
                            # Get next quotation number
                            cur.execute("SELECT MAX(CAST(SUBSTR(quotation_number, 3) AS INTEGER)) FROM quotations WHERE quotation_number LIKE 'QT%'")
                            last_num = cur.fetchone()[0]
                            next_num = (last_num or 0) + 1
                            quotation_number = f"QT{next_num:05d}"
                            
                            # Get client details
                            cur.execute("SELECT name, phone, address FROM clients WHERE id = ?", (client_id,))
                            client = dict(cur.fetchone())
                            
                            valid_until = (datetime.now() + timedelta(days=valid_days)).strftime("%Y-%m-%d")
                            
                            cur.execute("""
                                INSERT INTO quotations (
                                    quotation_number, client_id, client_name, client_phone, client_address,
                                    items_json, subtotal, discount, tax, total, currency, status,
                                    valid_until, notes, created_by, created_at
                                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                quotation_number, client_id, client['name'], client['phone'], client.get('address', ''),
                                json.dumps(st.session_state.quotation_items), subtotal, discount, tax, total,
                                "USD", "DRAFT", valid_until, notes, username, datetime.now().isoformat()
                            ))
                            
                            conn.commit()
                            conn.close()
                            
                            st.success(f"✅ Quotation {quotation_number} created successfully!")
                            st.session_state.quotation_items = []
                            st.rerun()
                            
                        except Exception as e:
                            st.error(f"❌ Error creating quotation: {str(e)}")
                else:
                    st.info("💡 Add items to create quotation")
    
    st.markdown("---")
    
    # Explanation for users
    with st.expander("ℹ️ ما هي الـ Quotations؟ (What are Quotations?)"):
        st.markdown("""
        ### 📝 الـ Quotation هي:
        - **عرض سعر** للعميل قبل البيع الفعلي
        - يتم إرساله للعميل للموافقة عليه
        - بعد الموافقة، يتحول تلقائياً إلى **Commercial Invoice**
        
        ### 🔄 سير العمل (Workflow):
        1. **Sales Agent** يعمل Quotation للعميل
        2. يرسلها للعميل → Status: **PENDING**
        3. العميل يوافق → Status: **APPROVED**
        4. تتحول تلقائياً إلى **Commercial Invoice** ✅
        5. المخزون يتم خصمه تلقائياً
        
        ### 💡 الفائدة:
        - تتبع عروض الأسعار المرسلة
        - معرفة نسبة التحويل (Conversion Rate)
        - إدارة احترافية للمبيعات
        - Admin يشوف أداء كل Sales Agent
        
        ---
        
        **حالياً:** الصفحة تحت التطوير 🚧
        
        **البديل المؤقت:** استخدم **Create Invoice** مباشرة واختر نوع "Quotation Request"
        """)
    
    st.markdown("---")
    
    # Show existing quotations from database
    st.markdown("### 📊 Existing Quotations")
    
    conn = db.get_connection()
    cur = conn.cursor()
    
    # Filter by role
    if user_role in ['admin', 'manager']:
        cur.execute("SELECT * FROM quotations ORDER BY created_at DESC")
    else:
        cur.execute("SELECT * FROM quotations WHERE created_by = ? ORDER BY created_at DESC", (username,))
    
    quotations = [dict(row) for row in cur.fetchall()]
    conn.close()
    
    if quotations:
        st.success(f"📋 Found {len(quotations)} quotations")
        
        for quote in quotations:
            status = quote.get('status', 'DRAFT')
            status_emoji = {
                'DRAFT': '🟡',
                'PENDING': '🟠',
                'APPROVED': '✅',
                'REJECTED': '❌',
                'EXPIRED': '⏰'
            }.get(status, '❓')
            
            with st.expander(f"{status_emoji} Quotation #{quote['quotation_number']} - {quote['client_name']} - ${quote['total']:.2f}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Client:** {quote['client_name']}")
                    st.write(f"**Status:** {status}")
                    st.write(f"**Created by:** {quote.get('created_by', 'N/A')}")
                
                with col2:
                    st.write(f"**Total:** ${quote['total']:.2f}")
                    st.write(f"**Currency:** {quote.get('currency', 'USD')}")
                    st.write(f"**Created:** {quote['created_at'][:10] if quote.get('created_at') else 'N/A'}")
                
                with col3:
                    valid_until = quote.get('valid_until')
                    if valid_until:
                        st.write(f"**Valid until:** {valid_until}")
                    
                    converted_id = quote.get('converted_invoice_id')
                    if converted_id:
                        st.success(f"✅ Converted to Invoice #{converted_id}")
                
                if quote.get('notes'):
                    st.info(f"📝 {quote['notes']}")
    else:
        st.info("""
        💡 **لا توجد Quotations حالياً**
        
        لإنشاء quotation جديدة، استخدم صفحة **Create Invoice** واختر نوع "Quotation Request"
        
        في المستقبل، سيتم إضافة نظام إدارة كامل للـ Quotations هنا.
        """)
    
    st.markdown("---")
    st.caption("🚧 Quotations management system - Under development")


def page_my_invoices(settings: Dict[str, Any]) -> None:
    """Show only invoices created by current sales agent"""
    username = st.session_state.user['username']
    user_id = st.session_state.user.get('id')
    user_role = st.session_state.user.get('role')
    
    st.markdown("# 💼 My Invoices")
    st.markdown(f"### Invoices created by {username}")
    st.markdown("---")
    
    # Filters
    col_type, col_status = st.columns(2)
    with col_type:
        type_filter = st.selectbox("Type", ["All", "Quotation Request", "Commercial Invoice", "Proforma Invoice"], key="my_inv_type")
    with col_status:
        status_filter = st.selectbox("Status", ["All", "Pending", "Paid", "Cancelled"], key="my_inv_status")
    
    conn = db.get_connection()
    cur = conn.cursor()
    
    # Filter by agent_id for sales_agent and agent roles
    if user_role in ['sales_agent', 'agent']:
        cur.execute("""
            SELECT * FROM invoices 
            WHERE agent_id = ?
            ORDER BY created_at DESC
        """, (user_id,))
    else:
        # Admin/Manager see all
        cur.execute("""
            SELECT * FROM invoices 
            ORDER BY created_at DESC
        """)
    
    invoices = [dict(row) for row in cur.fetchall()]
    conn.close()
    
    # Apply filters
    if type_filter != "All":
        invoices = [inv for inv in invoices if inv.get("invoice_type") == type_filter]
    if status_filter != "All":
        invoices = [inv for inv in invoices if inv.get("status") == status_filter]
    
    if invoices:
        st.success(f"📊 Found {len(invoices)} invoices")
        st.markdown("---")
        
        for inv in invoices:
            # Get invoice type with styling
            inv_type = inv.get('invoice_type', 'Commercial Invoice')
            type_icon = '📋' if inv_type == 'Quotation Request' else '📄' if inv_type == 'Commercial Invoice' else '📃'
            type_color = '#ff9800' if inv_type == 'Quotation Request' else '#183475'
            is_quotation = inv_type == 'Quotation Request'
            
            # Status color
            status_colors = {"Pending": "#667eea", "Paid": "#38ef7d", "Cancelled": "#ff6a00"}
            status_color = status_colors.get(inv.get("status", "Pending"), "#667eea")
            
            with st.container():
                st.markdown(f"""
                <div style="border: 1px solid #e0e0e0; border-radius: 10px; padding: 20px; margin-bottom: 15px; 
                            background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h3 style="margin: 0; color: {type_color};">{type_icon} {inv['invoice_number']}</h3>
                            <p style="margin: 5px 0; color: #666;">👤 {inv['client_name']}</p>
                            <p style="margin: 5px 0; color: #999; font-size: 14px;">📅 {inv['created_at']}</p>
                            <span style="background: {type_color}; color: white; padding: 4px 12px; 
                                         border-radius: 12px; font-size: 12px; display: inline-block; margin-top: 5px;">
                                {inv_type}
                            </span>
                        </div>
                        <div style="text-align: right;">
                            <div style="background: {status_color}; color: white; padding: 8px 16px; 
                                        border-radius: 20px; display: inline-block; margin-bottom: 10px;">
                                {inv.get('status', 'Pending')}
                            </div>
                            <h3 style="margin: 0; color: #183475;">{inv['total']:.2f} {inv['currency']}</h3>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Action buttons
                if is_quotation:
                    col_items, col_convert, col_pdf = st.columns([2, 3, 2])
                else:
                    col_view, col_items, col_pdf = st.columns([2, 2, 2])
                
                # View Items button for all invoices
                if is_quotation:
                    with col_items:
                        if st.button("📦 View Items", key=f"my_items_{inv['id']}"):
                            st.session_state.my_show_items_for = inv["id"]
                    
                    with col_convert:
                        if st.button("🔄 Convert to Commercial Invoice", key=f"my_convert_{inv['id']}", type="primary"):
                            try:
                                conn = db.get_connection()
                                cur = conn.cursor()
                                cur.execute("""
                                    UPDATE invoices 
                                    SET invoice_type = 'Commercial Invoice',
                                        status = 'Paid'
                                    WHERE id = ?
                                """, (inv['id'],))
                                conn.commit()
                                conn.close()
                                
                                db.log_activity(
                                    st.session_state.user["id"],
                                    st.session_state.user["username"],
                                    "convert_quotation",
                                    f"Converted Quotation {inv['invoice_number']} to Commercial Invoice (Paid)"
                                )
                                
                                st.success(f"✅ Successfully converted {inv['invoice_number']} to Commercial Invoice and marked as Paid!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Error converting: {str(e)}")
                    
                    with col_pdf:
                        items = logic.invoice_items_from_row(inv)
                        pdf_bytes = pdf.build_invoice_pdf(inv, items, settings)
                        st.download_button(
                            "📥 PDF",
                            data=pdf_bytes,
                            file_name=f"{inv['invoice_number']}.pdf",
                            mime="application/pdf",
                            key=f"my_pdf_{inv['id']}"
                        )
                else:
                    with col_view:
                        if st.button("👁️ View Details", key=f"my_view_{inv['id']}"):
                            st.session_state.my_selected_invoice_id = inv["id"]
                    
                    with col_items:
                        if st.button("📦 View Items", key=f"my_items_{inv['id']}"):
                            st.session_state.my_show_items_for = inv["id"]
                    
                    with col_pdf:
                        items = logic.invoice_items_from_row(inv)
                        # Add created_by info for signature lookup
                        inv_for_pdf = inv.copy()
                        if 'agent_id' in inv and inv['agent_id']:
                            inv_for_pdf['created_by'] = inv['agent_id']
                        inv_for_pdf['signature_style'] = inv.get('signature_style', 'standard')
                        pdf_bytes = pdf.build_invoice_pdf(inv_for_pdf, items, settings)
                        st.download_button(
                            "📥 Download PDF",
                            data=pdf_bytes,
                            file_name=f"{inv['invoice_number']}.pdf",
                            mime="application/pdf",
                            key=f"my_pdf_{inv['id']}"
                        )
                
                # Show items with Edit capability (for Quotation) or View only (for Commercial Invoice)
                if "my_show_items_for" in st.session_state and st.session_state.my_show_items_for == inv["id"]:
                    st.markdown("---")
                    st.markdown(f"### 📦 Items in {inv['invoice_number']}")
                    
                    items = logic.invoice_items_from_row(inv)
                    if items:
                        if is_quotation:
                            # Editable items list for Quotation Request
                            if f"my_editing_items_{inv['id']}" not in st.session_state:
                                # Add unique ID to each item
                                import time
                                for idx, item in enumerate(items):
                                    if 'temp_id' not in item:
                                        item['temp_id'] = f"{inv['id']}_{idx}_{int(time.time() * 1000000)}"
                                st.session_state[f"my_editing_items_{inv['id']}"] = items.copy()
                            
                            edited_items = st.session_state[f"my_editing_items_{inv['id']}"]
                            
                            # Check if delete was requested from previous run
                            delete_key = f"my_delete_item_{inv['id']}"
                            if delete_key in st.session_state:
                                temp_id_to_delete = st.session_state[delete_key]
                                # Find and remove item by temp_id
                                edited_items = [item for item in edited_items if item.get('temp_id') != temp_id_to_delete]
                                st.session_state[f"my_editing_items_{inv['id']}"] = edited_items
                                del st.session_state[delete_key]
                                st.rerun()
                            
                            # Display items using temp_id as unique identifier
                            for i, item in enumerate(edited_items):
                                # Ensure item has temp_id
                                if 'temp_id' not in item:
                                    import time
                                    item['temp_id'] = f"{inv['id']}_{i}_{int(time.time() * 1000000)}"
                                
                                item_id = item['temp_id']
                                col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 0.5])
                                with col1:
                                    edited_items[i]['description'] = st.text_input("Description", value=item['description'], key=f"my_desc_{item_id}", label_visibility="collapsed")
                                with col2:
                                    edited_items[i]['quantity'] = st.number_input("Qty", value=float(item['quantity']), min_value=0.1, step=1.0, key=f"my_qty_{item_id}", label_visibility="collapsed")
                                with col3:
                                    edited_items[i]['unit_price'] = st.number_input("Price", value=float(item['unit_price']), min_value=0.0, step=1.0, key=f"my_price_{item_id}", label_visibility="collapsed")
                                with col4:
                                    st.write(f"${edited_items[i]['quantity'] * edited_items[i]['unit_price']:.2f}")
                                with col5:
                                    # Store temp_id to delete (not index!)
                                    if st.button("🗑️", key=f"my_del_{item_id}"):
                                        st.session_state[f"my_delete_item_{inv['id']}"] = item_id
                                        st.rerun()
                            
                            # Add new item button
                            if st.button("➕ Add Item", key=f"my_add_item_{inv['id']}"):
                                edited_items.append({
                                    'description': 'New Item',
                                    'quantity': 1.0,
                                    'unit_price': 0.0,
                                    'unit': 'pcs'
                                })
                                st.rerun()
                            
                            # Calculate new totals
                            new_subtotal = sum(item['quantity'] * item['unit_price'] for item in edited_items)
                            discount_percent = (inv['discount'] / inv['subtotal'] * 100) if inv['subtotal'] > 0 else 0
                            tax_percent = (inv['tax'] / (inv['subtotal'] - inv['discount']) * 100) if (inv['subtotal'] - inv['discount']) > 0 else 0
                            
                            new_discount = new_subtotal * (discount_percent / 100)
                            new_tax = (new_subtotal - new_discount) * (tax_percent / 100)
                            new_total = new_subtotal - new_discount + new_tax
                            
                            st.markdown("---")
                            col_sub, col_disc, col_tax, col_total = st.columns(4)
                            with col_sub:
                                st.metric("Subtotal", f"${new_subtotal:.2f}")
                            with col_disc:
                                st.metric("Discount", f"${new_discount:.2f}")
                            with col_tax:
                                st.metric("Tax", f"${new_tax:.2f}")
                            with col_total:
                                st.metric("**Total**", f"**${new_total:.2f}**")
                            
                            # Save and Close buttons
                            col_save, col_close = st.columns(2)
                            with col_save:
                                if st.button("💾 Save Changes", key=f"my_save_items_{inv['id']}", type="primary"):
                                    try:
                                        import json
                                        conn = db.get_connection()
                                        cur = conn.cursor()
                                        cur.execute("""
                                            UPDATE invoices 
                                            SET items_json = ?,
                                                subtotal = ?,
                                                discount = ?,
                                                tax = ?,
                                                total = ?
                                            WHERE id = ?
                                        """, (json.dumps(edited_items), new_subtotal, new_discount, new_tax, new_total, inv['id']))
                                        conn.commit()
                                        conn.close()
                                        
                                        db.log_activity(
                                            st.session_state.user["id"],
                                            st.session_state.user["username"],
                                            "edit_quotation",
                                            f"Updated items in Quotation {inv['invoice_number']}"
                                        )
                                        
                                        # Clear editing state
                                        del st.session_state[f"my_editing_items_{inv['id']}"]
                                        del st.session_state.my_show_items_for
                                        
                                        st.success("✅ Items updated successfully!")
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"❌ Error saving: {str(e)}")
                            
                            with col_close:
                                if st.button("❌ Close", key=f"my_close_items_{inv['id']}"):
                                    if f"my_editing_items_{inv['id']}" in st.session_state:
                                        del st.session_state[f"my_editing_items_{inv['id']}"]
                                    del st.session_state.my_show_items_for
                                    st.rerun()
                        else:
                            # Read-only view for Commercial Invoice
                            for i, item in enumerate(items, 1):
                                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                                with col1:
                                    st.write(f"**{i}. {item['description']}**")
                                with col2:
                                    st.write(f"Qty: {item['quantity']}")
                                with col3:
                                    st.write(f"${item['unit_price']:.2f}")
                                with col4:
                                    st.write(f"${item['quantity'] * item['unit_price']:.2f}")
                            
                            st.markdown("---")
                            col_sub, col_disc, col_tax, col_total = st.columns(4)
                            with col_sub:
                                st.metric("Subtotal", f"${inv['subtotal']:.2f}")
                            with col_disc:
                                st.metric("Discount", f"${inv['discount']:.2f}")
                            with col_tax:
                                st.metric("Tax", f"${inv['tax']:.2f}")
                            with col_total:
                                st.metric("**Total**", f"**${inv['total']:.2f}**")
                            
                            if st.button("❌ Close", key=f"my_close_items_{inv['id']}"):
                                del st.session_state.my_show_items_for
                                st.rerun()
                    else:
                        st.info("No items found")
                    
                    st.markdown("---")
    else:
        st.info("No invoices match your filters.")


def page_sales_reports(settings: Dict[str, Any]) -> None:
    """Sales team performance reports for Admin/Manager"""
    st.markdown("# 📊 Sales Team Performance")
    st.markdown("---")
    
    # Check permission
    if not check_permission(st.session_state.user['role'], 'reports', 'view'):
        st.error("⛔ Access Denied: You don't have permission to view sales reports.")
        return
    
    conn = db.get_connection()
    cur = conn.cursor()
    
    # Get all sales agents
    cur.execute("SELECT username, full_name FROM users WHERE role = 'sales_agent'")
    agents = [dict(row) for row in cur.fetchall()]
    
    if not agents:
        st.warning("No sales agents found in the system.")
        return
    
    st.markdown("### Sales Agents Performance")
    
    # For each agent, show stats
    for agent in agents:
        username = agent['username']
        name = agent.get('full_name') or username
        
        # Get agent stats
        # TODO: Add created_by field to invoices table
        # For now, show all invoices as we can't filter by agent
        cur.execute("SELECT COUNT(*) as count, COALESCE(SUM(total), 0) as revenue FROM invoices")
        stats = cur.fetchone()
        st.caption("⚠️ Note: Showing all invoices (user tracking not yet implemented)")
        
        with st.expander(f"👤 {name} ({username})"):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Invoices", stats['count'])
            with col2:
                st.metric("Total Revenue", f"${stats['revenue']:,.2f}")
    
    conn.close()


if __name__ == "__main__":
    main()
