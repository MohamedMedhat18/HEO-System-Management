# HEO System Management - Enhanced Merged Version
# Combines modular design with advanced features:
# - Auto-package installation
# - User authentication (admin/agent roles)
# - Employee management
# - Advanced PDF generation with Arabic support
# - Automated invoice status management
# - QR code generation
# - Enhanced database migrations

from __future__ import annotations

import sys
import subprocess
import importlib
import traceback
import os
import json
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

# Auto-install required packages
_REQUIRED = {
    "streamlit": "streamlit",
    "bcrypt": "bcrypt",
    "reportlab": "reportlab",
    "arabic_reshaper": "arabic-reshaper",
    "bidi.algorithm": "python-bidi",
    "Pillow": "Pillow",
}

_installed_modules = {}
_missing = []

def _try_import(name):
    try:
        return importlib.import_module(name)
    except Exception:
        return None

def _ensure_packages():
    global _installed_modules, _missing
    for import_name, pip_name in _REQUIRED.items():
        mod = _try_import(import_name)
        if mod is None:
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", pip_name],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                mod = _try_import(import_name)
            except Exception:
                mod = None
        if mod is None:
            _missing.append((import_name, pip_name))
        else:
            _installed_modules[import_name] = mod

try:
    _ensure_packages()
except Exception:
    _missing.append(("package_install", "see traceback"))
    traceback.print_exc()

# Import streamlit or exit
st = _installed_modules.get("streamlit")
if st is None:
    print("⚠️ Missing required module 'streamlit'.")
    print("Run: pip install -r requirements.txt")
    raise SystemExit("Missing streamlit")

bcrypt = _installed_modules.get("bcrypt")

# Import our modular components
from heo import db, logic, pdf, ui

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

# Auto-cancel pending invoices older than 15 days
def auto_cancel_pending():
    cutoff_dt = datetime.utcnow() - timedelta(days=15)
    cutoff = cutoff_dt.strftime('%Y-%m-%d %H:%M:%S')
    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE invoices 
        SET status='Cancelled', updated_at=? 
        WHERE status='Pending' AND created_at<=?
    """, (now, cutoff))
    conn.commit()
    conn.close()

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

# Show missing packages warning
def show_missing_packages_notice():
    if _missing:
        st.sidebar.markdown("### ⚠️ Missing Python packages")
        for imp, pipname in _missing:
            st.sidebar.error(f"Module '{imp}' missing. Run: pip install {pipname}")

# Main application
def main() -> None:
    _init_session_state()
    
    ui.apply_page_config()
    
    settings = logic.get_settings()
    
    # Authentication UI
    st.sidebar.title("HEO System Management")
    show_missing_packages_notice()
    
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
    st.subheader("Dashboard")

    products = logic.list_products()
    clients = logic.list_clients()
    invoices = logic.list_invoices()

    total_revenue = sum(float(inv["total"]) for inv in invoices) if invoices else 0.0

    metrics = [
        {"label": "Total Invoices", "value": len(invoices), "help": "All invoices in the system"},
        {"label": "Total Clients", "value": len(clients), "help": "Active clients"},
        {"label": "Products", "value": len(products), "help": "Products & services"},
        {"label": "Total Billed", "value": f"{total_revenue:,.2f}", "help": "Sum of invoice totals"},
    ]
    ui.metric_cards(metrics)

    st.markdown("### Recent Invoices")
    if not invoices:
        st.info("No invoices yet. Create your first invoice from the sidebar.")
        return

    top_10 = invoices[:10]
    rows = []
    for inv in top_10:
        rows.append({
            "Invoice #": inv["invoice_number"],
            "Client": inv["client_name"],
            "Total": f"{inv['total']:.2f}",
            "Currency": inv["currency"],
            "Status": inv["status"],
            "Date": inv["created_at"],
        })
    st.dataframe(rows, use_container_width=True, hide_index=True)


def page_products(settings: Dict[str, Any]) -> None:
    st.subheader("Products")

    search = st.text_input("Search products", placeholder="Search by name or SKU")
    products = logic.list_products(search=search if search else None)

    st.markdown("#### Products List")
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
    st.subheader("Clients")

    search = st.text_input("Search clients", placeholder="Search by name or phone")
    clients = logic.list_clients(search=search if search else None)

    st.markdown("#### Clients List")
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
    st.subheader("Create Invoice / Quotation")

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
        
        if selected_product_name != "-- Free text --":
            unit_price_default = float(product_map[selected_product_name]["unit_price"])
        else:
            unit_price_default = 0.0
        unit_price = st.number_input("Unit Price", min_value=0.0, value=unit_price_default, step=0.1)

        if st.button("Add Item"):
            if not description:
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
            subtotal = 0.0
            for i, it in enumerate(st.session_state.invoice_items, start=1):
                line_total = it["quantity"] * it["unit_price"]
                subtotal += line_total
                rows.append({
                    "#": i,
                    "Description": it["description"],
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
    st.subheader("Invoices")

    search = st.text_input("Search invoices", placeholder="Search by invoice number or client name")
    invoices = logic.list_invoices(search=search if search else None)

    if not invoices:
        st.info("No invoices yet.")
        return

    rows = [
        {
            "ID": inv["id"],
            "Invoice #": inv["invoice_number"],
            "Client": inv["client_name"],
            "Total": f"{inv['total']:.2f}",
            "Currency": inv["currency"],
            "Status": inv["status"],
            "Date": inv["created_at"],
        }
        for inv in invoices
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)

    st.markdown("#### View & PDF")
    ids = [inv["id"] for inv in invoices]
    selected_id = st.selectbox("Select invoice ID", ids)
    invoice = logic.get_invoice(selected_id)
    
    if invoice:
        st.markdown(f"**Invoice #{invoice['invoice_number']} – {invoice['client_name']}**")
        st.write(f"Date: {invoice['created_at']} – Status: {invoice['status']}")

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

        col_totals1, col_totals2 = st.columns(2)
        with col_totals1:
            st.metric("Subtotal", f"{invoice['subtotal']:.2f}")
            st.metric("Discount", f"{invoice['discount']:.2f}")
        with col_totals2:
            st.metric("Tax", f"{invoice['tax']:.2f}")
            st.metric("Total", f"{invoice['total']:.2f}")

        st.markdown("**Notes**")
        st.write(invoice.get("notes") or "")

        if st.button("Regenerate PDF"):
            pdf_bytes = pdf.build_invoice_pdf(invoice, items, settings)
            st.download_button(
                "Download Invoice PDF",
                data=pdf_bytes,
                file_name=f"{invoice['invoice_number']}.pdf",
                mime="application/pdf",
            )


def page_settings(settings: Dict[str, Any]) -> None:
    st.subheader("Settings")
    
    # Check if admin
    if st.session_state.user["role"] != "admin":
        st.warning("Settings are only accessible to administrators.")
        return

    # Company Settings
    st.markdown("### Company Settings")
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
        logo_path = settings.get("logo_path") or "assets/logo.png"

        if logo_file is not None:
            import os
            os.makedirs("assets", exist_ok=True)
            saved_path = "assets/logo.png"
            with open(saved_path, "wb") as f:
                f.write(logo_file.read())
            logo_path = saved_path
            st.success("Logo updated (will be used after saving settings).")

        submitted = st.form_submit_button("Save Settings")
        if submitted:
            logic.update_settings({
                "company_name": company_name,
                "company_address": company_address,
                "company_phone": company_phone,
                "company_tax_id": company_tax_id,
                "logo_path": logo_path,
                "default_currency": default_currency,
                "default_language": default_language,
            })
            st.success("Settings saved.")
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
