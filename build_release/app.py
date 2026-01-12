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

# Standard imports
import streamlit as st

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
        role TEXT NOT NULL CHECK(role IN ('admin','agent')),
        created_at TEXT DEFAULT (datetime('now'))
    )""")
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

# Main application
def main() -> None:
    _init_session_state()
    
    ui.apply_page_config()
    
    # Apply professional styling
    st.markdown("""
        <style>
        /* Professional Blue Theme */
        :root {
            --primary-color: #183475;
            --accent-color: #3880fa;
            --light-blue: #e5eeff;
            --bg-light: #f8fafc;
        }
        
        /* Main container styling */
        .stApp {
            background-color: #f8fafc;
        }
        
        /* Headers styling */
        h1, h2, h3 {
            color: #183475 !important;
            font-weight: 600;
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #183475 0%, #2a4a8f 100%);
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
        
        /* Sidebar form labels - keep visible */
        [data-testid="stSidebar"] .stTextInput label,
        [data-testid="stSidebar"] .stSelectbox label,
        [data-testid="stSidebar"] .stNumberInput label,
        [data-testid="stSidebar"] .stTextArea label {
            color: white !important;
            font-weight: 500;
            margin-bottom: 0.5rem;
        }
        
        /* Sidebar input fields - dark text on white background */
        [data-testid="stSidebar"] .stTextInput input,
        [data-testid="stSidebar"] .stSelectbox select,
        [data-testid="stSidebar"] .stNumberInput input {
            background-color: white;
            color: #183475 !important;
            border: 1px solid rgba(255, 255, 255, 0.3);
        }
        
        [data-testid="stSidebar"] .stTextInput input::placeholder {
            color: #999 !important;
        }
        
        /* Sidebar form styling */
        [data-testid="stSidebar"] .stForm {
            background: rgba(255, 255, 255, 0.1);
            padding: 1rem;
            border-radius: 8px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        /* Buttons */
        .stButton button {
            background-color: #3880fa;
            color: white;
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1.5rem;
            font-weight: 500;
            transition: all 0.3s ease;
            box-shadow: 0 2px 4px rgba(56, 128, 250, 0.2);
        }
        
        .stButton button:hover {
            background-color: #183475;
            box-shadow: 0 4px 8px rgba(24, 52, 117, 0.3);
            transform: translateY(-2px);
        }
        
        /* Cards styling */
        [data-testid="stMetric"] {
            background: white;
            padding: 1.5rem;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            border-left: 4px solid #3880fa;
        }
        
        /* Input fields */
        .stTextInput input, .stTextArea textarea, .stSelectbox select, .stNumberInput input {
            border-radius: 8px;
            border: 1px solid #c2d1e3;
            padding: 0.5rem 0.75rem;
        }
        
        .stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox select:focus {
            border-color: #3880fa;
            box-shadow: 0 0 0 2px rgba(56, 128, 250, 0.1);
        }
        
        /* DataFrames */
        .stDataFrame {
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        
        /* Success/Error messages */
        .stSuccess {
            background-color: #d1f4e0;
            color: #0d5e34 !important;
            border-radius: 8px;
            padding: 1rem;
        }
        
        .stError {
            background-color: #fce8e8;
            color: #c53030 !important;
            border-radius: 8px;
            padding: 1rem;
        }
        
        /* Sidebar specific messages */
        [data-testid="stSidebar"] .stSuccess {
            background-color: rgba(209, 244, 224, 0.9);
            color: #0d5e34 !important;
        }
        
        [data-testid="stSidebar"] .stError {
            background-color: rgba(252, 232, 232, 0.9);
            color: #c53030 !important;
        }
        
        [data-testid="stSidebar"] .stSuccess *,
        [data-testid="stSidebar"] .stError * {
            color: inherit !important;
        }
        
        /* Expander */
        .streamlit-expanderHeader {
            background-color: #f3f7fd;
            border-radius: 8px;
            color: #183475;
            font-weight: 500;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }
        
        .stTabs [data-baseweb="tab"] {
            background-color: white;
            border-radius: 8px 8px 0 0;
            padding: 0.75rem 1.5rem;
            color: #183475;
        }
        
        .stTabs [aria-selected="true"] {
            background-color: #3880fa;
            color: white;
        }
        
        /* Form styling */
        .stForm {
            background: white;
            padding: 1.5rem;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        
        /* Section dividers */
        hr {
            border: none;
            border-top: 2px solid #e5eeff;
            margin: 2rem 0;
        }
        </style>
    """, unsafe_allow_html=True)
    
    settings = logic.get_settings()
    
    # Authentication UI
    st.sidebar.title("HEO System Management")
    
    if st.session_state.user is None:
        # Login form
        st.sidebar.subheader("Login")
        with st.sidebar.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                conn = db.get_connection()
                cur = conn.cursor()
                cur.execute("SELECT id, username, password, role FROM users WHERE username = ?", (username,))
                row = cur.fetchone()
                conn.close()
                
                if row and verify_password(password, row["password"]):
                    st.session_state.user = {
                        "id": row["id"],
                        "username": row["username"],
                        "role": row["role"]
                    }
                    st.rerun()
                else:
                    st.sidebar.error("Invalid username or password")
        
        st.info("👈 Please login to continue")
        st.stop()
    
    # User is logged in
    st.sidebar.success(f"Welcome, {st.session_state.user['username']} ({st.session_state.user['role']})")
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()
    
    ui.render_header(settings)
    page = ui.sidebar_menu()

    # Dashboard
    if page == "Dashboard":
        page_dashboard(settings)
    
    # Products
    elif page == "Products":
        page_products(settings)
    
    # Clients
    elif page == "Clients":
        page_clients(settings)
    
    # Create Invoice
    elif page == "Create Invoice":
        page_create_invoice(settings)
    
    # Invoices
    elif page == "Invoices":
        page_invoices(settings)
    
    # Settings (admin only)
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
            background: linear-gradient(135deg, #183475 0%, #3880fa 100%);
            padding: 2rem;
            border-radius: 16px;
            margin-bottom: 2rem;
            box-shadow: 0 10px 30px rgba(24, 52, 117, 0.2);
            animation: slideInDown 0.6s ease-out;
        }
        .dashboard-header h1 {
            font-family: 'Inter', sans-serif !important;
            font-size: 2rem !important;
            font-weight: 700 !important;
            color: white !important;
            margin: 0 0 0.5rem 0 !important;
            letter-spacing: -0.5px;
        }
        .dashboard-header p {
            font-family: 'Inter', sans-serif;
            font-size: 1rem;
            color: rgba(255, 255, 255, 0.9);
            margin: 0;
            font-weight: 400;
        }
        .stat-card {
            background: white;
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            animation: scaleIn 0.5s ease-out;
            border: 1px solid rgba(0, 0, 0, 0.05);
            position: relative;
            overflow: hidden;
        }
        .stat-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--card-color);
            transition: width 0.3s ease;
        }
        .stat-card:hover {
            transform: translateY(-8px) scale(1.02);
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
        }
        .stat-card:hover::before {
            width: 8px;
        }
        .stat-card-icon {
            width: 48px;
            height: 48px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            margin-bottom: 1rem;
            background: var(--card-color);
            color: white;
        }
        .stat-card-number {
            font-family: 'Inter', sans-serif;
            font-size: 2.5rem;
            font-weight: 700;
            color: #1a202c;
            margin: 0.5rem 0;
            line-height: 1;
        }
        .stat-card-label {
            font-family: 'Inter', sans-serif;
            font-size: 0.875rem;
            font-weight: 500;
            color: #718096;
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
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            animation: fadeInUp 0.8s ease-out;
            border: 1px solid rgba(0, 0, 0, 0.05);
        }
        .table-header {
            font-family: 'Inter', sans-serif;
            font-size: 1.25rem;
            font-weight: 600;
            color: #1a202c;
            padding: 1.5rem;
            border-bottom: 2px solid #e2e8f0;
            background: linear-gradient(to right, #f7fafc, #ffffff);
        }
        .status-badge {
            display: inline-block;
            padding: 0.375rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            font-family: 'Inter', sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .status-pending { background: #E9D5FF; color: #6B21A8; }
        .status-paid { background: #D1FAE5; color: #065F46; }
        .status-cancelled { background: #FED7D7; color: #991B1B; }
        .modern-table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            font-family: 'Inter', sans-serif;
        }
        .modern-table thead {
            background: linear-gradient(135deg, #183475 0%, #3880fa 100%);
        }
        .modern-table th {
            padding: 1.25rem 1.5rem;
            text-align: left;
            font-weight: 600;
            font-size: 0.8rem;
            color: white !important;
            text-transform: uppercase;
            letter-spacing: 1px;
            border: none;
            position: sticky;
            top: 0;
            z-index: 10;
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
            font-weight: 600;
            color: #183475;
            font-size: 0.9rem;
            letter-spacing: 0.3px;
        }
        .modern-table td:nth-child(3) {
            font-weight: 600;
            color: #183475;
            font-size: 1.05rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Dashboard Header
    st.markdown("""
        <div class="dashboard-header">
            <h1>EL HEKMA ENGINEERING OFFICE Co.</h1>
            <p>Invoice & Quotation Management Dashboard</p>
        </div>
    """, unsafe_allow_html=True)

    products = logic.list_products()
    clients = logic.list_clients()
    invoices = logic.list_invoices()

    # Calculate metrics
    pending_count = sum(1 for inv in invoices if inv.get("status") == "Pending")
    paid_count = sum(1 for inv in invoices if inv.get("status") == "Paid")
    cancelled_count = sum(1 for inv in invoices if inv.get("status") == "Cancelled")
    total_revenue = sum(inv.get("total", 0) for inv in invoices if inv.get("status") == "Paid")
    
    # Main Statistics Cards (Gradient Cards)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #6C63FF 0%, #5A52D5 100%); animation-delay: 0.1s;">
                <div class="gradient-card-icon">⏳</div>
                <div class="gradient-card-label">Pending</div>
                <div class="gradient-card-number">{pending_count}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #00C17C 0%, #00A066 100%); animation-delay: 0.2s;">
                <div class="gradient-card-icon">✓</div>
                <div class="gradient-card-label">Paid</div>
                <div class="gradient-card-number">{paid_count}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #FF6A3D 0%, #E05A2F 100%); animation-delay: 0.3s;">
                <div class="gradient-card-icon">✗</div>
                <div class="gradient-card-label">Cancelled</div>
                <div class="gradient-card-number">{cancelled_count}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="gradient-card" style="background: linear-gradient(135deg, #005DFF 0%, #0047CC 100%); animation-delay: 0.4s;">
                <div class="gradient-card-icon">💰</div>
                <div class="gradient-card-label">Total Revenue</div>
                <div class="gradient-card-number">${total_revenue:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Additional Statistics Cards
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
            <div class="stat-card" style="--card-color: #183475; animation-delay: 0.5s;">
                <div class="stat-card-icon" style="background: linear-gradient(135deg, #183475, #3880fa);">📄</div>
                <div class="stat-card-label">Total Invoices</div>
                <div class="stat-card-number">{len(invoices)}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="stat-card" style="--card-color: #00C17C; animation-delay: 0.6s;">
                <div class="stat-card-icon" style="background: linear-gradient(135deg, #00C17C, #00A066);">👥</div>
                <div class="stat-card-label">Total Clients</div>
                <div class="stat-card-number">{len(clients)}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="stat-card" style="--card-color: #6C63FF; animation-delay: 0.7s;">
                <div class="stat-card-icon" style="background: linear-gradient(135deg, #6C63FF, #5A52D5);">📦</div>
                <div class="stat-card-label">Products</div>
                <div class="stat-card-number">{len(products)}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Recent Invoices Section
    st.markdown("""
        <div style="margin-bottom: 1.5rem;">
            <h2 style="font-family: 'Inter', sans-serif; font-size: 1.5rem; font-weight: 600; color: #183475; margin: 0;">
                Recent Invoices
            </h2>
            <p style="font-family: 'Inter', sans-serif; font-size: 0.9rem; color: #718096; margin: 0.5rem 0 0 0;">
                View your latest invoice transactions
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    
    if not invoices:
        st.info("No invoices yet. Create your first invoice from the sidebar.")
        return

    # Display recent invoices in modern table format
    top_10 = sorted(invoices, key=lambda x: x.get("created_at", ""), reverse=True)[:10]
    
    # Build table rows
    rows_html = ""
    for inv in top_10:
        status = inv.get("status", "Pending")
        status_class = f"status-{status.lower()}"
        rows_html += f"""<tr>
<td><span class="invoice-number">{inv['invoice_number']}</span></td>
<td>{inv['client_name']}</td>
<td><strong>{inv['total']:.2f}</strong></td>
<td>{inv['currency']}</td>
<td><span class="status-badge {status_class}">{status}</span></td>
<td>{inv['created_at']}</td>
</tr>"""
    
    # Render complete table
    st.markdown(f"""<div class="invoice-table">
<table class="modern-table">
<thead>
<tr>
<th>INVOICE #</th>
<th>CLIENT</th>
<th>TOTAL</th>
<th>CURRENCY</th>
<th>STATUS</th>
<th>DATE</th>
</tr>
</thead>
<tbody>
{rows_html}
</tbody>
</table>
</div>""", unsafe_allow_html=True)


def page_products(settings: Dict[str, Any]) -> None:
    st.markdown("# 📦 Products Management")
    st.markdown("---")

    search = st.text_input("🔍 Search products", placeholder="Search by name or SKU")
    products = logic.list_products(search=search if search else None)

    st.markdown("### 📋 Products List")
    if products:
        display_rows = [
            {
                "ID": p["id"],
                "Name": p["name"],
                "SKU": p["sku"],
                "Unit": p["unit"],
                "Unit Price": f"{p['unit_price']:.2f}",
                "Qty in Stock": p["quantity_in_stock"],
                "Active": "✓" if p["is_active"] else "✗",
            }
            for p in products
        ]
        st.dataframe(display_rows, use_container_width=True, hide_index=True)
    else:
        st.info("No products yet. Add your first product below.")

    st.markdown("#### Add / Edit Product")
    col_new, col_edit = st.columns(2)

    with col_new:
        st.markdown("**Add New Product**")
        with st.form("product_create"):
            name = st.text_input("Name")
            sku = st.text_input("SKU")
            unit = st.text_input("Unit", value="pcs")
            unit_price = st.number_input("Unit Price", min_value=0.0, value=0.0, step=0.1)
            qty = st.number_input("Quantity in stock", min_value=0.0, value=0.0, step=1.0)
            desc = st.text_area("Description", height=60)
            is_active = st.checkbox("Active", value=True)
            submitted = st.form_submit_button("Create Product")
            
            if submitted:
                if not name:
                    st.error("Name is required.")
                else:
                    logic.create_product({
                        "name": name,
                        "sku": sku,
                        "unit": unit,
                        "unit_price": unit_price,
                        "quantity_in_stock": qty,
                        "description": desc,
                        "is_active": is_active,
                    })
                    st.success("Product created successfully.")
                    st.rerun()

    with col_edit:
        st.markdown("**Edit Existing Product**")
        if products:
            product_options = {f"{p['name']} (#{p['id']})": p["id"] for p in products}
            selected_label = st.selectbox("Select product", list(product_options.keys()))
            selected_id = product_options[selected_label]
            product = logic.get_product(selected_id)
            
            if product:
                with st.form("product_edit"):
                    name_e = st.text_input("Name", value=product["name"])
                    sku_e = st.text_input("SKU", value=product.get("sku") or "")
                    unit_e = st.text_input("Unit", value=product.get("unit") or "")
                    unit_price_e = st.number_input("Unit Price", min_value=0.0, value=float(product["unit_price"]), step=0.1)
                    qty_e = st.number_input("Quantity in stock", min_value=0.0, value=float(product["quantity_in_stock"]), step=1.0)
                    desc_e = st.text_area("Description", value=product.get("description") or "", height=60)
                    is_active_e = st.checkbox("Active", value=bool(product["is_active"]))
                    
                    col_save, col_del = st.columns(2)
                    with col_save:
                        save_btn = st.form_submit_button("Save Changes")
                    with col_del:
                        del_btn = st.form_submit_button("Delete Product")

                    if save_btn:
                        if not name_e:
                            st.error("Name is required.")
                        else:
                            logic.update_product(selected_id, {
                                "name": name_e,
                                "sku": sku_e,
                                "unit": unit_e,
                                "unit_price": unit_price_e,
                                "quantity_in_stock": qty_e,
                                "description": desc_e,
                                "is_active": is_active_e,
                            })
                            st.success("Product updated.")
                            st.rerun()

                    if del_btn:
                        logic.delete_product(selected_id)
                        st.warning("Product deleted.")
                        st.rerun()
        else:
            st.info("No products to edit.")


def page_clients(settings: Dict[str, Any]) -> None:
    st.markdown("# 👥 Clients Management")
    st.markdown("---")

    search = st.text_input("🔍 Search clients", placeholder="Search by name or phone")
    clients = logic.list_clients(search=search if search else None)

    st.markdown("### 📋 Clients List")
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
        st.info("No clients yet. Add your first client below.")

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
                            st.success("Client updated.")
                            st.rerun()
                    
                    if del_btn:
                        logic.delete_client(selected_id)
                        st.warning("Client deleted.")
                        st.rerun()
        else:
            st.info("No clients to edit.")


def page_create_invoice(settings: Dict[str, Any]) -> None:
    st.markdown("# 📝 Create Invoice / Quotation")
    st.markdown("---")

    # Invoice Type Selection
    st.markdown("### 📄 Document Type")
    invoice_type = st.selectbox(
        "Select Invoice Type",
        ["Quotation Request", "Commercial Invoice", "Proforma Invoice"],
        help="Select the type of document to generate"
    )
    st.markdown("<br>", unsafe_allow_html=True)

    clients = logic.list_clients()
    products = logic.list_products()
    employees = load_employees()

    st.markdown("### Client Details")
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

    st.markdown("### Items")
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

    st.markdown("### Summary & Totals")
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
    
    # Agent selection
    st.markdown("### Agent Assignment")
    employee_options = {e["name"]: e["id"] for e in employees}
    agent_name = st.selectbox("Assigned Agent", ["-- None --"] + list(employee_options.keys()))
    agent_id = employee_options.get(agent_name) if agent_name != "-- None --" else None

    col_save, col_save_pdf = st.columns(2)
    
    with col_save:
        if st.button("Save Invoice"):
            if not client_name:
                st.error("Client name is required.")
            elif not st.session_state.invoice_items:
                st.error("At least one item is required.")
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
                )
                
                # Update agent_id if selected
                if agent_id:
                    conn = db.get_connection()
                    cur = conn.cursor()
                    cur.execute("UPDATE invoices SET agent_id=? WHERE id=?", (agent_id, inv["id"]))
                    conn.commit()
                    conn.close()
                
                st.success(f"Invoice saved with number {inv['invoice_number']}.")
                _reset_invoice_form()
                st.rerun()

    with col_save_pdf:
        if st.button("Save & Generate PDF"):
            if not client_name:
                st.error("Client name is required.")
            elif not st.session_state.invoice_items:
                st.error("At least one item is required.")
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
                )
                
                # Update agent_id if selected
                if agent_id:
                    conn = db.get_connection()
                    cur = conn.cursor()
                    cur.execute("UPDATE invoices SET agent_id=? WHERE id=?", (agent_id, inv["id"]))
                    conn.commit()
                    conn.close()
                
                st.success(f"Invoice saved with number {inv['invoice_number']}.")

                items = st.session_state.invoice_items.copy()
                pdf_bytes = pdf.build_invoice_pdf(inv, items, settings)
                st.download_button(
                    "Download Invoice PDF",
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
    pending_count = sum(1 for inv in all_invoices if inv.get("status") == "Pending")
    paid_count = sum(1 for inv in all_invoices if inv.get("status") == "Paid")
    cancelled_count = sum(1 for inv in all_invoices if inv.get("status") == "Cancelled")
    total_value = sum(inv.get("total", 0) for inv in all_invoices if inv.get("status") == "Paid")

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

    # Filters and Search
    col_search, col_status, col_sort = st.columns([3, 2, 2])
    with col_search:
        search = st.text_input("🔍 Search", placeholder="Invoice # or client name", label_visibility="collapsed")
    with col_status:
        status_filter = st.selectbox("Status", ["All", "Pending", "Paid", "Cancelled"])
    with col_sort:
        sort_by = st.selectbox("Sort by", ["Date (Newest)", "Date (Oldest)", "Total (High)", "Total (Low)"])

    # Apply filters
    invoices = logic.list_invoices(search=search if search else None)
    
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

        with st.container():
            st.markdown(f"""
            <div style="border: 1px solid #e0e0e0; border-radius: 10px; padding: 20px; margin-bottom: 15px; 
                        background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h3 style="margin: 0; color: #183475;">📄 {inv['invoice_number']}</h3>
                        <p style="margin: 5px 0; color: #666;">👤 {inv['client_name']}</p>
                        <p style="margin: 5px 0; color: #999; font-size: 14px;">📅 {inv['created_at']}</p>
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
            
            # Action buttons
            col_view, col_pdf, col_paid, col_cancel = st.columns([2, 2, 2, 2])
            with col_view:
                if st.button("👁️ View Details", key=f"view_{inv['id']}"):
                    st.session_state.selected_invoice_id = inv["id"]
            with col_pdf:
                items = logic.invoice_items_from_row(inv)
                pdf_bytes = pdf.build_invoice_pdf(inv, items, settings)
                st.download_button(
                    "📥 Download PDF",
                    data=pdf_bytes,
                    file_name=f"{inv['invoice_number']}.pdf",
                    mime="application/pdf",
                    key=f"pdf_{inv['id']}"
                )
            with col_paid:
                if inv.get("status") == "Pending":
                    if st.button("✅ Mark as Paid", key=f"paid_{inv['id']}"):
                        result = InvoiceStatusManager.update_status(
                            inv["id"], 
                            InvoiceStatus.PAID, 
                            source="manual", 
                            lock_status=True
                        )
                        if result["success"]:
                            st.success(result["message"])
                            st.rerun()
                        else:
                            st.error(result["message"])
            with col_cancel:
                if inv.get("status") == "Pending":
                    if st.button("❌ Cancel", key=f"cancel_{inv['id']}"):
                        result = InvoiceStatusManager.update_status(
                            inv["id"], 
                            InvoiceStatus.CANCELLED, 
                            source="manual", 
                            lock_status=True
                        )
                        if result["success"]:
                            st.success(result["message"])
                            st.rerun()
                        else:
                            st.error(result["message"])

    # Invoice detail view
    if "selected_invoice_id" in st.session_state:
        st.markdown("---")
        st.markdown("### 📋 Invoice Details")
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


def page_settings(settings: Dict[str, Any]) -> None:
    st.markdown("# ⚙️ System Settings")
    st.markdown("---")
    
    # Check if admin
    if st.session_state.user["role"] != "admin":
        st.warning("⚠️ Settings are only accessible to administrators.")
        return

    # Company Settings
    st.markdown("### 🏢 Company Settings")
    with st.form("settings_form"):
        company_name = st.text_input("Company Name", value=settings.get("company_name", ""))
        company_address = st.text_area("Company Address", value=settings.get("company_address", ""), height=60)
        company_phone = st.text_input("Company Phone", value=settings.get("company_phone", ""))
        company_tax_id = st.text_input("Company Tax / CR", value=settings.get("company_tax_id", ""))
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
                "company_tax_id": company_tax_id,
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
    st.markdown("### Employee Management")
    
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


if __name__ == "__main__":
    main()
