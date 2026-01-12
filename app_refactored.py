"""
HEO System Management - Production Version
==========================================

A professional invoice management system with user authentication,
employee management, and advanced PDF generation capabilities.

Features:
    - Role-based authentication (admin/agent)
    - Product and client management
    - Multi-type invoice generation (Quotation/Commercial/Proforma)
    - Professional PDF generation with Arabic support
    - Automated invoice status management
    - Employee assignment tracking

Author: HEO System Development Team
Version: 2.0
License: Proprietary
"""

from __future__ import annotations

import os
import json
import logging
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass
from enum import Enum

import streamlit as st

try:
    import bcrypt
    BCRYPT_AVAILABLE = True
except ImportError:
    bcrypt = None
    BCRYPT_AVAILABLE = False
    logging.warning("bcrypt not available, falling back to SHA256")

# Import modular components
from heo import db, logic, pdf, ui


# ============================================================================
# CONFIGURATION & CONSTANTS
# ============================================================================

class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "admin"
    AGENT = "agent"


class InvoiceType(str, Enum):
    """Invoice type enumeration."""
    QUOTATION = "Quotation Request"
    COMMERCIAL = "Commercial Invoice"
    PROFORMA = "Proforma Invoice"


class InvoiceStatus(str, Enum):
    """Invoice status enumeration."""
    PENDING = "Pending"
    PAID = "Paid"
    CANCELLED = "Cancelled"


@dataclass
class AppConfig:
    """Application configuration."""
    auto_cancel_days: int = 15
    default_admin_username: str = "admin"
    default_admin_password: str = "admin123"
    logo_path: str = "assets/logo.png"
    db_path: str = "heo.db"


# Initialize configuration
config = AppConfig()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# AUTHENTICATION & SECURITY
# ============================================================================

class AuthenticationManager:
    """Handles user authentication and password management."""
    
    @staticmethod
    def hash_password(plain_password: str) -> str:
        """
        Hash a plain text password using bcrypt or SHA256 fallback.
        
        Args:
            plain_password: Plain text password to hash
            
        Returns:
            Hashed password string
        """
        if BCRYPT_AVAILABLE:
            return bcrypt.hashpw(
                plain_password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
        else:
            import hashlib
            return hashlib.sha256(plain_password.encode('utf-8')).hexdigest()
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Verify a plain text password against a hashed password.
        
        Args:
            plain_password: Plain text password to verify
            hashed_password: Hashed password to compare against
            
        Returns:
            True if password matches, False otherwise
        """
        try:
            if BCRYPT_AVAILABLE:
                return bcrypt.checkpw(
                    plain_password.encode('utf-8'),
                    hashed_password.encode('utf-8')
                )
            else:
                import hashlib
                return hashlib.sha256(
                    plain_password.encode('utf-8')
                ).hexdigest() == hashed_password
        except Exception as e:
            logger.error(f"Password verification error: {e}")
            return False
    
    @staticmethod
    def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Authenticate a user with username and password.
        
        Args:
            username: Username to authenticate
            password: Plain text password
            
        Returns:
            User dict with id, username, role if successful, None otherwise
        """
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT id, username, password, role FROM users WHERE username = ?",
                (username,)
            )
            row = cur.fetchone()
            conn.close()
            
            if row and AuthenticationManager.verify_password(password, row["password"]):
                return {
                    "id": row["id"],
                    "username": row["username"],
                    "role": row["role"]
                }
            return None
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return None


# ============================================================================
# DATABASE MANAGEMENT
# ============================================================================

class DatabaseManager:
    """Handles database initialization and migrations."""
    
    @staticmethod
    def initialize_database() -> None:
        """Initialize database and run all migrations."""
        logger.info("Initializing database...")
        db.init_db()
        DatabaseManager._ensure_users_table()
        DatabaseManager._ensure_employees_table()
        DatabaseManager._ensure_invoice_extensions()
        DatabaseManager._create_default_admin()
        logger.info("Database initialization complete")
    
    @staticmethod
    def _ensure_users_table() -> None:
        """Create users table for authentication if not exists."""
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin','agent')),
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.commit()
        conn.close()
        logger.info("Users table verified")
    
    @staticmethod
    def _ensure_employees_table() -> None:
        """Create employees table if not exists."""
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
        logger.info("Employees table verified")
    
    @staticmethod
    def _ensure_invoice_extensions() -> None:
        """Add agent_id and pdf_path columns to invoices if missing."""
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("PRAGMA table_info(invoices)")
        existing_columns = {row["name"] for row in cur.fetchall()}
        
        columns_to_add = {
            "agent_id": "INTEGER",
            "pdf_path": "TEXT"
        }
        
        for column_name, column_type in columns_to_add.items():
            if column_name not in existing_columns:
                try:
                    cur.execute(f"ALTER TABLE invoices ADD COLUMN {column_name} {column_type}")
                    logger.info(f"Added column {column_name} to invoices table")
                except Exception as e:
                    logger.warning(f"Could not add column {column_name}: {e}")
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def _create_default_admin() -> None:
        """Create default admin user if not exists."""
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE username = ?", (config.default_admin_username,))
            
            if cur.fetchone() is None:
                admin_pwd = os.environ.get('ADMIN_PASSWORD', config.default_admin_password)
                hashed_pwd = AuthenticationManager.hash_password(admin_pwd)
                cur.execute(
                    "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                    (config.default_admin_username, hashed_pwd, UserRole.ADMIN.value)
                )
                conn.commit()
                logger.info(f"Created default admin user: {config.default_admin_username}")
            
            conn.close()
        except Exception as e:
            logger.error(f"Error creating default admin: {e}")


# ============================================================================
# BUSINESS LOGIC MANAGERS
# ============================================================================

class InvoiceManager:
    """Manages invoice-related business logic."""
    
    @staticmethod
    def auto_cancel_pending_invoices() -> int:
        """
        Automatically cancel invoices pending longer than configured days.
        
        Returns:
            Number of invoices cancelled
        """
        try:
            cutoff_dt = datetime.utcnow() - timedelta(days=config.auto_cancel_days)
            cutoff = cutoff_dt.strftime('%Y-%m-%d %H:%M:%S')
            now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("""
                UPDATE invoices 
                SET status=?, updated_at=? 
                WHERE status=? AND created_at<=?
            """, (InvoiceStatus.CANCELLED.value, now, InvoiceStatus.PENDING.value, cutoff))
            
            cancelled_count = cur.rowcount
            conn.commit()
            conn.close()
            
            if cancelled_count > 0:
                logger.info(f"Auto-cancelled {cancelled_count} pending invoices")
            
            return cancelled_count
        except Exception as e:
            logger.error(f"Error auto-cancelling invoices: {e}")
            return 0
    
    @staticmethod
    def create_invoice_with_agent(
        invoice_data: Dict[str, Any],
        agent_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Create invoice and optionally assign agent.
        
        Args:
            invoice_data: Invoice creation data
            agent_id: Optional agent ID to assign
            
        Returns:
            Created invoice record
        """
        invoice = logic.create_invoice(**invoice_data)
        
        if agent_id:
            try:
                conn = db.get_connection()
                cur = conn.cursor()
                cur.execute(
                    "UPDATE invoices SET agent_id=? WHERE id=?",
                    (agent_id, invoice["id"])
                )
                conn.commit()
                conn.close()
                invoice["agent_id"] = agent_id
            except Exception as e:
                logger.error(f"Error assigning agent to invoice: {e}")
        
        return invoice
    
    @staticmethod
    def validate_invoice_data(
        client_name: str,
        items: List[Dict[str, Any]]
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate invoice data before creation.
        
        Args:
            client_name: Client name
            items: List of invoice items
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not client_name or not client_name.strip():
            return False, "Client name is required"
        
        if not items:
            return False, "At least one item is required"
        
        for item in items:
            if not item.get("description"):
                return False, "All items must have a description"
            if item.get("quantity", 0) <= 0:
                return False, "All items must have quantity greater than 0"
            if item.get("unit_price", 0) < 0:
                return False, "Item prices cannot be negative"
        
        return True, None


class EmployeeManager:
    """Manages employee-related operations."""
    
    @staticmethod
    def load_all() -> List[Dict[str, Any]]:
        """
        Load all employees from database.
        
        Returns:
            List of employee dictionaries
        """
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, name, role, email FROM employees ORDER BY name")
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            return rows
        except Exception as e:
            logger.error(f"Error loading employees: {e}")
            return []
    
    @staticmethod
    def create(name: str, role: str = 'agent', email: str = '') -> Optional[int]:
        """
        Create a new employee.
        
        Args:
            name: Employee name
            role: Employee role (default: 'agent')
            email: Employee email
            
        Returns:
            New employee ID if successful, None otherwise
        """
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO employees (name, role, email) VALUES (?, ?, ?)",
                (name, role, email)
            )
            emp_id = cur.lastrowid
            conn.commit()
            conn.close()
            logger.info(f"Created employee: {name} (ID: {emp_id})")
            return emp_id
        except Exception as e:
            logger.error(f"Error creating employee: {e}")
            return None
    
    @staticmethod
    def delete(emp_id: int) -> bool:
        """
        Delete an employee.
        
        Args:
            emp_id: Employee ID to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = db.get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM employees WHERE id=?", (emp_id,))
            conn.commit()
            conn.close()
            logger.info(f"Deleted employee ID: {emp_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting employee: {e}")
            return False


# ============================================================================
# SESSION STATE MANAGEMENT
# ============================================================================

class SessionManager:
    """Manages Streamlit session state."""
    
    @staticmethod
    def initialize() -> None:
        """Initialize all required session state variables."""
        if "invoice_items" not in st.session_state:
            st.session_state.invoice_items = []
        
        if "user" not in st.session_state:
            st.session_state.user = None
    
    @staticmethod
    def reset_invoice_form() -> None:
        """Reset invoice form data."""
        st.session_state.invoice_items = []
    
    @staticmethod
    def get_current_user() -> Optional[Dict[str, Any]]:
        """Get currently logged in user."""
        return st.session_state.get("user")
    
    @staticmethod
    def set_current_user(user: Optional[Dict[str, Any]]) -> None:
        """Set currently logged in user."""
        st.session_state.user = user
    
    @staticmethod
    def is_admin() -> bool:
        """Check if current user is admin."""
        user = SessionManager.get_current_user()
        return user is not None and user.get("role") == UserRole.ADMIN.value


# ============================================================================
# UI COMPONENTS
# ============================================================================

class UIComponents:
    """Reusable UI components and styling."""
    
    @staticmethod
    def apply_professional_styling() -> None:
        """Apply professional CSS styling to the application."""
        st.markdown("""
            <style>
            /* Professional Blue Theme */
            :root {
                --primary-color: #183475;
                --accent-color: #3880fa;
                --light-blue: #e5eeff;
                --bg-light: #f8fafc;
            }
            
            .stApp {
                background-color: #f8fafc;
            }
            
            h1, h2, h3 {
                color: #183475 !important;
                font-weight: 600;
            }
            
            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, #183475 0%, #2a4a8f 100%);
            }
            
            [data-testid="stSidebar"] * {
                color: white !important;
            }
            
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
            
            [data-testid="stMetric"] {
                background: white;
                padding: 1.5rem;
                border-radius: 12px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
                border-left: 4px solid #3880fa;
            }
            
            .stTextInput input, .stTextArea textarea, .stSelectbox select, .stNumberInput input {
                border-radius: 8px;
                border: 1px solid #c2d1e3;
                padding: 0.5rem 0.75rem;
            }
            
            .stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox select:focus {
                border-color: #3880fa;
                box-shadow: 0 0 0 2px rgba(56, 128, 250, 0.1);
            }
            
            .stDataFrame {
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            }
            
            .stSuccess {
                background-color: #d1f4e0;
                color: #0d5e34;
                border-radius: 8px;
                padding: 1rem;
            }
            
            .stError {
                background-color: #fce8e8;
                color: #c53030;
                border-radius: 8px;
                padding: 1rem;
            }
            
            .streamlit-expanderHeader {
                background-color: #f3f7fd;
                border-radius: 8px;
                color: #183475;
                font-weight: 500;
            }
            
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
            
            .stForm {
                background: white;
                padding: 1.5rem;
                border-radius: 12px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            }
            
            hr {
                border: none;
                border-top: 2px solid #e5eeff;
                margin: 2rem 0;
            }
            </style>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def render_metric_card(label: str, value: str, icon: str = "📊", color: str = "#3880fa") -> None:
        """
        Render a professional metric card.
        
        Args:
            label: Metric label
            value: Metric value
            icon: Emoji icon
            color: Border color
        """
        st.markdown(f"""
            <div style='background: white; padding: 1.5rem; border-radius: 12px; 
                        box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-left: 4px solid {color};'>
                <div style='color: #666; font-size: 0.9rem; margin-bottom: 0.5rem;'>{icon} {label}</div>
                <div style='color: #183475; font-size: 2rem; font-weight: 600;'>{value}</div>
            </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def render_page_header(title: str, icon: str = "📊") -> None:
        """
        Render a professional page header.
        
        Args:
            title: Page title
            icon: Emoji icon
        """
        st.markdown(f"# {icon} {title}")
        st.markdown("---")


# ============================================================================
# PAGE CONTROLLERS
# ============================================================================

class DashboardController:
    """Controller for Dashboard page."""
    
    @staticmethod
    def render(settings: Dict[str, Any]) -> None:
        """Render the dashboard page."""
        UIComponents.render_page_header("Dashboard", "📊")
        
        # Load data
        products = logic.list_products()
        clients = logic.list_clients()
        invoices = logic.list_invoices()
        
        # Calculate metrics
        total_revenue = sum(float(inv["total"]) for inv in invoices) if invoices else 0.0
        
        # Render metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            UIComponents.render_metric_card("Total Invoices", str(len(invoices)), "📄")
        with col2:
            UIComponents.render_metric_card("Total Clients", str(len(clients)), "👥")
        with col3:
            UIComponents.render_metric_card("Products", str(len(products)), "📦")
        with col4:
            UIComponents.render_metric_card("Total Revenue", f"{total_revenue:,.0f}", "💰", "#28a745")
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📋 Recent Invoices")
        
        if not invoices:
            st.info("No invoices yet. Create your first invoice from the sidebar.")
            return
        
        # Display recent invoices
        recent_invoices = invoices[:10]
        rows = [
            {
                "Invoice #": inv["invoice_number"],
                "Client": inv["client_name"],
                "Total": f"{inv['total']:.2f}",
                "Currency": inv["currency"],
                "Status": inv["status"],
                "Date": inv["created_at"],
            }
            for inv in recent_invoices
        ]
        st.dataframe(rows, use_container_width=True, hide_index=True)


class ProductsController:
    """Controller for Products page."""
    
    @staticmethod
    def render(settings: Dict[str, Any]) -> None:
        """Render the products management page."""
        UIComponents.render_page_header("Products Management", "📦")
        
        # Search functionality
        search = st.text_input("🔍 Search products", placeholder="Search by name or SKU")
        products = logic.list_products(search=search if search else None)
        
        # Display products list
        st.markdown("### 📋 Products List")
        ProductsController._render_products_table(products)
        
        # Add/Edit forms
        st.markdown("#### Add / Edit Product")
        col_new, col_edit = st.columns(2)
        
        with col_new:
            ProductsController._render_create_form()
        
        with col_edit:
            ProductsController._render_edit_form(products)
    
    @staticmethod
    def _render_products_table(products: List[Dict[str, Any]]) -> None:
        """Render products data table."""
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
    
    @staticmethod
    def _render_create_form() -> None:
        """Render product creation form."""
        st.markdown("**Add New Product**")
        with st.form("product_create"):
            name = st.text_input("Name*")
            sku = st.text_input("SKU")
            unit = st.text_input("Unit", value="pcs")
            unit_price = st.number_input("Unit Price*", min_value=0.0, value=0.0, step=0.1)
            qty = st.number_input("Quantity in stock", min_value=0.0, value=0.0, step=1.0)
            desc = st.text_area("Description", height=60)
            is_active = st.checkbox("Active", value=True)
            submitted = st.form_submit_button("Create Product")
            
            if submitted:
                if not name or not name.strip():
                    st.error("Name is required.")
                else:
                    try:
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
                    except Exception as e:
                        st.error(f"Error creating product: {str(e)}")
    
    @staticmethod
    def _render_edit_form(products: List[Dict[str, Any]]) -> None:
        """Render product edit form."""
        st.markdown("**Edit Existing Product**")
        
        if not products:
            st.info("No products to edit.")
            return
        
        product_options = {f"{p['name']} (#{p['id']})": p["id"] for p in products}
        selected_label = st.selectbox("Select product", list(product_options.keys()))
        selected_id = product_options[selected_label]
        product = logic.get_product(selected_id)
        
        if not product:
            st.error("Product not found.")
            return
        
        with st.form("product_edit"):
            name_e = st.text_input("Name*", value=product["name"])
            sku_e = st.text_input("SKU", value=product.get("sku") or "")
            unit_e = st.text_input("Unit", value=product.get("unit") or "")
            unit_price_e = st.number_input(
                "Unit Price*",
                min_value=0.0,
                value=float(product["unit_price"]),
                step=0.1
            )
            qty_e = st.number_input(
                "Quantity in stock",
                min_value=0.0,
                value=float(product["quantity_in_stock"]),
                step=1.0
            )
            desc_e = st.text_area("Description", value=product.get("description") or "", height=60)
            is_active_e = st.checkbox("Active", value=bool(product["is_active"]))
            
            col_save, col_del = st.columns(2)
            with col_save:
                save_btn = st.form_submit_button("Save Changes")
            with col_del:
                del_btn = st.form_submit_button("Delete Product")
            
            if save_btn:
                if not name_e or not name_e.strip():
                    st.error("Name is required.")
                else:
                    try:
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
                    except Exception as e:
                        st.error(f"Error updating product: {str(e)}")
            
            if del_btn:
                try:
                    logic.delete_product(selected_id)
                    st.warning("Product deleted.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error deleting product: {str(e)}")


class ClientsController:
    """Controller for Clients page."""
    
    @staticmethod
    def render(settings: Dict[str, Any]) -> None:
        """Render the clients management page."""
        UIComponents.render_page_header("Clients Management", "👥")
        
        # Search functionality
        search = st.text_input("🔍 Search clients", placeholder="Search by name or phone")
        clients = logic.list_clients(search=search if search else None)
        
        # Display clients list
        st.markdown("### 📋 Clients List")
        ClientsController._render_clients_table(clients)
        
        # Add/Edit forms
        st.markdown("#### Add / Edit Client")
        col_new, col_edit = st.columns(2)
        
        with col_new:
            ClientsController._render_create_form()
        
        with col_edit:
            ClientsController._render_edit_form(clients)
    
    @staticmethod
    def _render_clients_table(clients: List[Dict[str, Any]]) -> None:
        """Render clients data table."""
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
    
    @staticmethod
    def _render_create_form() -> None:
        """Render client creation form."""
        st.markdown("**Add New Client**")
        with st.form("client_create"):
            name = st.text_input("Name*")
            phone = st.text_input("Phone")
            address = st.text_area("Address", height=60)
            submitted = st.form_submit_button("Create Client")
            
            if submitted:
                if not name or not name.strip():
                    st.error("Name is required.")
                else:
                    try:
                        logic.create_client({
                            "name": name,
                            "phone": phone,
                            "address": address,
                        })
                        st.success("Client created successfully.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error creating client: {str(e)}")
    
    @staticmethod
    def _render_edit_form(clients: List[Dict[str, Any]]) -> None:
        """Render client edit form."""
        st.markdown("**Edit Existing Client**")
        
        if not clients:
            st.info("No clients to edit.")
            return
        
        client_options = {f"{c['name']} (#{c['id']})": c["id"] for c in clients}
        selected_label = st.selectbox("Select client", list(client_options.keys()))
        selected_id = client_options[selected_label]
        client = logic.get_client(selected_id)
        
        if not client:
            st.error("Client not found.")
            return
        
        with st.form("client_edit"):
            name_e = st.text_input("Name*", value=client["name"])
            phone_e = st.text_input("Phone", value=client.get("phone") or "")
            address_e = st.text_area("Address", value=client.get("address") or "", height=60)
            
            col_save, col_del = st.columns(2)
            with col_save:
                save_btn = st.form_submit_button("Save Changes")
            with col_del:
                del_btn = st.form_submit_button("Delete Client")
            
            if save_btn:
                if not name_e or not name_e.strip():
                    st.error("Name is required.")
                else:
                    try:
                        logic.update_client(selected_id, {
                            "name": name_e,
                            "phone": phone_e,
                            "address": address_e,
                        })
                        st.success("Client updated.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error updating client: {str(e)}")
            
            if del_btn:
                try:
                    logic.delete_client(selected_id)
                    st.warning("Client deleted.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error deleting client: {str(e)}")


class CreateInvoiceController:
    """Controller for Create Invoice page."""
    
    @staticmethod
    def render(settings: Dict[str, Any]) -> None:
        """Render the create invoice page."""
        UIComponents.render_page_header("Create Invoice / Quotation", "📝")
        
        # Invoice type selection
        st.markdown("### 📄 Document Type")
        invoice_type = st.selectbox(
            "Select Invoice Type",
            [t.value for t in InvoiceType],
            help="Select the type of document to generate"
        )
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Load required data
        clients = logic.list_clients()
        products = logic.list_products()
        employees = EmployeeManager.load_all()
        
        # Client selection section
        selected_client = CreateInvoiceController._render_client_section(clients)
        
        # Get client details
        client_name, client_phone, client_address = CreateInvoiceController._get_client_details(selected_client)
        
        # Items section
        CreateInvoiceController._render_items_section(products)
        
        # Summary and totals
        subtotal, discount, tax, total = CreateInvoiceController._render_summary_section()
        
        # Additional details
        currency, exchange_rate, language, notes = CreateInvoiceController._render_additional_details(settings)
        
        # Agent assignment
        agent_id = CreateInvoiceController._render_agent_section(employees)
        
        # Save buttons
        CreateInvoiceController._render_save_buttons(
            client_name, client_phone, client_address, selected_client,
            subtotal, discount, tax, total, currency, exchange_rate,
            language, notes, invoice_type, agent_id, settings
        )
    
    @staticmethod
    def _render_client_section(clients: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Render client selection section."""
        st.markdown("### Client Details")
        col_sel, col_new = st.columns(2)
        
        selected_client = None
        
        with col_sel:
            client_options = {f"{c['name']} (#{c['id']})": c["id"] for c in clients}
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
                    if not quick_name or not quick_name.strip():
                        st.error("Client name is required.")
                    else:
                        try:
                            new_id = logic.create_client({
                                "name": quick_name,
                                "phone": quick_phone,
                                "address": quick_address,
                            })
                            st.success(f"Client created with ID {new_id}. Please select it from the dropdown.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error creating client: {str(e)}")
        
        return selected_client
    
    @staticmethod
    def _get_client_details(selected_client: Optional[Dict[str, Any]]) -> Tuple[str, str, str]:
        """Get client details from selected client or user input."""
        if selected_client:
            client_name_default = selected_client["name"]
            client_phone_default = selected_client.get("phone") or ""
            client_address_default = selected_client.get("address") or ""
        else:
            client_name_default = ""
            client_phone_default = ""
            client_address_default = ""
        
        client_name = st.text_input("Client Name*", value=client_name_default)
        client_phone = st.text_input("Client Phone", value=client_phone_default)
        client_address = st.text_area("Client Address", value=client_address_default, height=60)
        
        return client_name, client_phone, client_address
    
    @staticmethod
    def _render_items_section(products: List[Dict[str, Any]]) -> None:
        """Render invoice items section."""
        st.markdown("### Items")
        col_item_form, col_items_table = st.columns([1, 2])
        
        with col_item_form:
            st.markdown("**Add Item**")
            product_map = {p["name"]: p for p in products}
            selected_product_name = st.selectbox(
                "Product (optional)",
                ["-- Free text --"] + list(product_map.keys())
            )
            
            desc_default = "" if selected_product_name == "-- Free text --" else selected_product_name
            description = st.text_input("Description*", value=desc_default)
            quantity = st.number_input("Quantity*", min_value=0.0, value=1.0, step=1.0)
            
            if selected_product_name != "-- Free text --":
                unit_price_default = float(product_map[selected_product_name]["unit_price"])
            else:
                unit_price_default = 0.0
            unit_price = st.number_input("Unit Price*", min_value=0.0, value=unit_price_default, step=0.1)
            
            if st.button("Add Item"):
                if not description or not description.strip():
                    st.error("Description is required.")
                elif quantity <= 0:
                    st.error("Quantity must be greater than 0.")
                else:
                    st.session_state.invoice_items.append({
                        "description": description,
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
                for i, it in enumerate(st.session_state.invoice_items, start=1):
                    line_total = it["quantity"] * it["unit_price"]
                    rows.append({
                        "#": i,
                        "Description": it["description"],
                        "Qty": it["quantity"],
                        "Unit Price": f"{it['unit_price']:.2f}",
                        "Total": f"{line_total:.2f}",
                    })
                st.dataframe(rows, use_container_width=True, hide_index=True)
                
                remove_idx = st.number_input(
                    "Remove item # (index)",
                    min_value=0,
                    max_value=len(rows),
                    value=0,
                    step=1
                )
                if st.button("Remove Item"):
                    if remove_idx > 0 and remove_idx <= len(st.session_state.invoice_items):
                        st.session_state.invoice_items.pop(remove_idx - 1)
                        st.success("Item removed.")
                        st.rerun()
    
    @staticmethod
    def _render_summary_section() -> Tuple[float, float, float, float]:
        """Render summary and totals section."""
        st.markdown("### Summary & Totals")
        
        subtotal = sum(
            it["quantity"] * it["unit_price"]
            for it in st.session_state.invoice_items
        )
        
        col_sub, col_disc, col_tax = st.columns(3)
        with col_sub:
            st.metric("Subtotal", f"{subtotal:.2f}")
        with col_disc:
            discount = st.number_input("Discount", min_value=0.0, value=0.0, step=1.0)
        with col_tax:
            tax = st.number_input("Tax", min_value=0.0, value=0.0, step=1.0)
        
        total = subtotal - discount + tax
        st.metric("Total", f"{total:.2f}")
        
        return subtotal, discount, tax, total
    
    @staticmethod
    def _render_additional_details(settings: Dict[str, Any]) -> Tuple[str, float, str, str]:
        """Render additional invoice details section."""
        col_curr, col_lang = st.columns(2)
        
        with col_curr:
            currency = st.text_input("Currency", value=settings.get("default_currency", "USD"))
            exchange_rate = st.number_input("Exchange rate", min_value=0.0, value=1.0, step=0.01)
        
        with col_lang:
            language = st.selectbox(
                "Language",
                ["English", "Arabic"],
                index=0 if settings.get("default_language") == "English" else 1
            )
        
        notes = st.text_area("Notes", height=80)
        
        return currency, exchange_rate, language, notes
    
    @staticmethod
    def _render_agent_section(employees: List[Dict[str, Any]]) -> Optional[int]:
        """Render agent assignment section."""
        st.markdown("### Agent Assignment")
        employee_options = {e["name"]: e["id"] for e in employees}
        agent_name = st.selectbox("Assigned Agent", ["-- None --"] + list(employee_options.keys()))
        agent_id = employee_options.get(agent_name) if agent_name != "-- None --" else None
        return agent_id
    
    @staticmethod
    def _render_save_buttons(
        client_name: str,
        client_phone: str,
        client_address: str,
        selected_client: Optional[Dict[str, Any]],
        subtotal: float,
        discount: float,
        tax: float,
        total: float,
        currency: str,
        exchange_rate: float,
        language: str,
        notes: str,
        invoice_type: str,
        agent_id: Optional[int],
        settings: Dict[str, Any]
    ) -> None:
        """Render save buttons section."""
        col_save, col_save_pdf = st.columns(2)
        
        invoice_data = {
            "client_id": selected_client["id"] if selected_client else None,
            "client_name": client_name,
            "client_phone": client_phone,
            "client_address": client_address,
            "items": st.session_state.invoice_items,
            "subtotal": subtotal,
            "discount": discount,
            "tax": tax,
            "total": total,
            "currency": currency,
            "exchange_rate": exchange_rate,
            "language": language,
            "notes": notes,
            "invoice_type": invoice_type,
        }
        
        with col_save:
            if st.button("Save Invoice"):
                is_valid, error_msg = InvoiceManager.validate_invoice_data(
                    client_name,
                    st.session_state.invoice_items
                )
                
                if not is_valid:
                    st.error(error_msg)
                else:
                    try:
                        inv = InvoiceManager.create_invoice_with_agent(invoice_data, agent_id)
                        st.success(f"Invoice saved with number {inv['invoice_number']}.")
                        SessionManager.reset_invoice_form()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error saving invoice: {str(e)}")
        
        with col_save_pdf:
            if st.button("Save & Generate PDF"):
                is_valid, error_msg = InvoiceManager.validate_invoice_data(
                    client_name,
                    st.session_state.invoice_items
                )
                
                if not is_valid:
                    st.error(error_msg)
                else:
                    try:
                        inv = InvoiceManager.create_invoice_with_agent(invoice_data, agent_id)
                        st.success(f"Invoice saved with number {inv['invoice_number']}.")
                        
                        items = st.session_state.invoice_items.copy()
                        pdf_bytes = pdf.build_invoice_pdf(inv, items, settings)
                        st.download_button(
                            "Download Invoice PDF",
                            data=pdf_bytes,
                            file_name=f"{inv['invoice_number']}.pdf",
                            mime="application/pdf",
                        )
                        SessionManager.reset_invoice_form()
                    except Exception as e:
                        st.error(f"Error generating PDF: {str(e)}")


class InvoicesController:
    """Controller for Invoices list page."""
    
    @staticmethod
    def render(settings: Dict[str, Any]) -> None:
        """Render the invoices list page."""
        UIComponents.render_page_header("Invoices Management", "📄")
        
        # Search functionality
        search = st.text_input(
            "🔍 Search invoices",
            placeholder="Search by invoice number or client name"
        )
        invoices = logic.list_invoices(search=search if search else None)
        
        if not invoices:
            st.info("No invoices yet.")
            return
        
        # Display invoices table
        InvoicesController._render_invoices_table(invoices)
        
        # Invoice detail view and PDF generation
        InvoicesController._render_invoice_detail(invoices, settings)
    
    @staticmethod
    def _render_invoices_table(invoices: List[Dict[str, Any]]) -> None:
        """Render invoices data table."""
        rows = [
            {
                "ID": inv["id"],
                "Invoice #": inv["invoice_number"],
                "Type": inv.get("invoice_type", "Invoice"),
                "Client": inv["client_name"],
                "Total": f"{inv['total']:.2f}",
                "Currency": inv["currency"],
                "Status": inv["status"],
                "Date": inv["created_at"],
            }
            for inv in invoices
        ]
        st.dataframe(rows, use_container_width=True, hide_index=True)
    
    @staticmethod
    def _render_invoice_detail(invoices: List[Dict[str, Any]], settings: Dict[str, Any]) -> None:
        """Render invoice detail view section."""
        st.markdown("#### View & PDF")
        
        ids = [inv["id"] for inv in invoices]
        selected_id = st.selectbox("Select invoice ID", ids)
        invoice = logic.get_invoice(selected_id)
        
        if not invoice:
            st.error("Invoice not found.")
            return
        
        # Display invoice header
        st.markdown(
            f"**Invoice #{invoice['invoice_number']} – {invoice['client_name']}**"
        )
        st.write(f"Type: {invoice.get('invoice_type', 'Invoice')}")
        st.write(f"Date: {invoice['created_at']} – Status: {invoice['status']}")
        
        # Display items table
        items = logic.invoice_items_from_row(invoice)
        if items:
            table_rows = [
                {
                    "#": i,
                    "Description": it["description"],
                    "Qty": it["quantity"],
                    "Unit Price": f"{it['unit_price']:.2f}",
                    "Total": f"{it['quantity'] * it['unit_price']:.2f}",
                }
                for i, it in enumerate(items, start=1)
            ]
            st.dataframe(table_rows, use_container_width=True, hide_index=True)
        
        # Display totals
        col_totals1, col_totals2 = st.columns(2)
        with col_totals1:
            st.metric("Subtotal", f"{invoice['subtotal']:.2f}")
            st.metric("Discount", f"{invoice['discount']:.2f}")
        with col_totals2:
            st.metric("Tax", f"{invoice['tax']:.2f}")
            st.metric("Total", f"{invoice['total']:.2f}")
        
        # Display notes
        st.markdown("**Notes**")
        st.write(invoice.get("notes") or "No notes")
        
        # PDF generation button
        if st.button("Regenerate PDF"):
            try:
                pdf_bytes = pdf.build_invoice_pdf(invoice, items, settings)
                st.download_button(
                    "Download Invoice PDF",
                    data=pdf_bytes,
                    file_name=f"{invoice['invoice_number']}.pdf",
                    mime="application/pdf",
                )
            except Exception as e:
                st.error(f"Error generating PDF: {str(e)}")


class SettingsController:
    """Controller for Settings page."""
    
    @staticmethod
    def render(settings: Dict[str, Any]) -> None:
        """Render the settings page."""
        UIComponents.render_page_header("System Settings", "⚙️")
        
        # Check admin access
        if not SessionManager.is_admin():
            st.warning("⚠️ Settings are only accessible to administrators.")
            return
        
        # Company settings section
        SettingsController._render_company_settings(settings)
        
        # Employee management section
        SettingsController._render_employee_management()
    
    @staticmethod
    def _render_company_settings(settings: Dict[str, Any]) -> None:
        """Render company settings form."""
        st.markdown("### 🏢 Company Settings")
        
        with st.form("settings_form"):
            company_name = st.text_input(
                "Company Name",
                value=settings.get("company_name", "")
            )
            company_address = st.text_area(
                "Company Address",
                value=settings.get("company_address", ""),
                height=60
            )
            company_phone = st.text_input(
                "Company Phone",
                value=settings.get("company_phone", "")
            )
            company_tax_id = st.text_input(
                "Company Tax / CR",
                value=settings.get("company_tax_id", "")
            )
            default_currency = st.text_input(
                "Default Currency",
                value=settings.get("default_currency", "USD")
            )
            default_language = st.selectbox(
                "Default Language",
                ["English", "Arabic"],
                index=0 if settings.get("default_language") == "English" else 1,
            )
            
            logo_file = st.file_uploader("Logo (PNG recommended)", type=["png", "jpg", "jpeg"])
            
            submitted = st.form_submit_button("Save Settings")
            
            if submitted:
                logo_path = SettingsController._handle_logo_upload(logo_file, settings)
                
                try:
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
                except Exception as e:
                    st.error(f"Error saving settings: {str(e)}")
        
        # Preview section
        SettingsController._render_settings_preview(settings)
    
    @staticmethod
    def _handle_logo_upload(
        logo_file: Optional[Any],
        settings: Dict[str, Any]
    ) -> str:
        """
        Handle logo file upload.
        
        Args:
            logo_file: Uploaded file object
            settings: Current settings
            
        Returns:
            Path to saved logo file
        """
        logo_path = settings.get("logo_path") or config.logo_path
        
        if logo_file is not None:
            try:
                os.makedirs("assets", exist_ok=True)
                saved_path = "assets/logo.png"
                logo_bytes = logo_file.getvalue()
                
                with open(saved_path, "wb") as f:
                    f.write(logo_bytes)
                
                logo_path = saved_path
                st.success("Logo uploaded successfully!")
                logger.info("Logo uploaded successfully")
            except PermissionError:
                st.error("Permission denied: Cannot write to assets/logo.png.")
                logger.error("Permission denied when uploading logo")
            except Exception as e:
                st.error(f"Error uploading logo: {str(e)}")
                logger.error(f"Error uploading logo: {e}")
        
        return logo_path
    
    @staticmethod
    def _render_settings_preview(settings: Dict[str, Any]) -> None:
        """Render settings preview section."""
        st.markdown("#### Preview")
        st.write("Current logo & header preview:")
        
        logo_path = Path(settings.get("logo_path") or config.logo_path)
        if logo_path.exists():
            st.image(str(logo_path), width=150, caption="Company Logo")
        else:
            st.info("Logo not found")
        
        st.write(f"**{settings.get('company_name', '')}**")
        st.write(settings.get("company_address", ""))
    
    @staticmethod
    def _render_employee_management() -> None:
        """Render employee management section."""
        st.markdown("### 👥 Employee Management")
        
        # Add employee form
        with st.form("add_employee_form"):
            emp_name = st.text_input("Employee Name*")
            emp_role = st.selectbox("Role", options=["agent", "admin"])
            emp_email = st.text_input("Email")
            add_emp = st.form_submit_button("Add Employee")
            
            if add_emp:
                if not emp_name or not emp_name.strip():
                    st.error("Employee name is required.")
                else:
                    emp_id = EmployeeManager.create(emp_name, emp_role, emp_email)
                    if emp_id:
                        st.success(f"Employee '{emp_name}' added successfully.")
                        st.rerun()
                    else:
                        st.error("Failed to create employee.")
        
        # Display existing employees
        st.markdown("#### Existing Employees")
        employees = EmployeeManager.load_all()
        
        if employees:
            for e in employees:
                cols = st.columns([4, 2, 2, 2])
                cols[0].write(e["name"])
                cols[1].write(e.get("role", ""))
                cols[2].write(e.get("email", ""))
                if cols[3].button("Delete", key=f"del_emp_{e['id']}"):
                    if EmployeeManager.delete(e['id']):
                        st.success("Employee deleted.")
                        st.rerun()
                    else:
                        st.error("Failed to delete employee.")
        else:
            st.info("No employees yet.")


# ============================================================================
# MAIN APPLICATION
# ============================================================================

class Application:
    """Main application class."""
    
    def __init__(self):
        """Initialize the application."""
        self.config = config
        self._initialize()
    
    def _initialize(self) -> None:
        """Initialize all application components."""
        # Initialize database
        DatabaseManager.initialize_database()
        
        # Auto-cancel pending invoices
        InvoiceManager.auto_cancel_pending_invoices()
        
        # Initialize session state
        SessionManager.initialize()
    
    def run(self) -> None:
        """Run the main application."""
        # Apply page configuration
        ui.apply_page_config()
        
        # Apply professional styling
        UIComponents.apply_professional_styling()
        
        # Load settings
        settings = logic.get_settings()
        
        # Handle authentication
        if not self._handle_authentication():
            return
        
        # Render header and navigation
        ui.render_header(settings)
        page = ui.sidebar_menu()
        
        # Route to appropriate page
        self._route_page(page, settings)
    
    def _handle_authentication(self) -> bool:
        """
        Handle user authentication.
        
        Returns:
            True if user is authenticated, False otherwise
        """
        st.sidebar.title("HEO System Management")
        
        current_user = SessionManager.get_current_user()
        
        if current_user is None:
            # Render login form
            st.sidebar.subheader("Login")
            with st.sidebar.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login")
                
                if submitted:
                    user = AuthenticationManager.authenticate_user(username, password)
                    if user:
                        SessionManager.set_current_user(user)
                        logger.info(f"User logged in: {username}")
                        st.rerun()
                    else:
                        st.sidebar.error("Invalid username or password")
            
            st.info("👈 Please login to continue")
            return False
        
        # User is logged in
        st.sidebar.success(
            f"Welcome, {current_user['username']} ({current_user['role']})"
        )
        if st.sidebar.button("Logout"):
            SessionManager.set_current_user(None)
            logger.info(f"User logged out: {current_user['username']}")
            st.rerun()
        
        return True
    
    def _route_page(self, page: str, settings: Dict[str, Any]) -> None:
        """
        Route to the appropriate page controller.
        
        Args:
            page: Selected page name
            settings: Application settings
        """
        page_routes = {
            "Dashboard": DashboardController.render,
            "Products": ProductsController.render,
            "Clients": ClientsController.render,
            "Create Invoice": CreateInvoiceController.render,
            "Invoices": InvoicesController.render,
            "Settings": SettingsController.render,
        }
        
        controller = page_routes.get(page)
        if controller:
            try:
                controller(settings)
            except Exception as e:
                logger.error(f"Error rendering page {page}: {e}")
                st.error(f"An error occurred while loading the page. Please try again.")
        else:
            st.error(f"Page not found: {page}")


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

def main() -> None:
    """Application entry point."""
    try:
        app = Application()
        app.run()
    except Exception as e:
        logger.critical(f"Critical application error: {e}")
        st.error("A critical error occurred. Please contact support.")


if __name__ == "__main__":
    main()
