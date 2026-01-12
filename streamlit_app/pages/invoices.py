"""
Invoices Page - Create and list invoices
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core import db, models, utils, invoice_number


def render():
    """Render invoices page"""
    
    st.title("📄 Invoices")
    
    # Tabs for different views
    tab1, tab2 = st.tabs(["📋 All Invoices", "➕ Create New Invoice"])
    
    with tab1:
        render_invoices_list()
    
    with tab2:
        render_create_invoice()


def render_invoices_list():
    """Render list of all invoices"""
    
    # Filters
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search = st.text_input("🔍 Search invoices", placeholder="Search by invoice number...")
    with col2:
        status_filter = st.selectbox("Status", ["All", "Pending", "Paid", "Cancelled", "Draft"])
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Get invoices
    status = None if status_filter == "All" else status_filter
    invoices = db.list_invoices(search if search else None, status)
    
    if not invoices:
        st.info("No invoices found. Create your first invoice!")
        return
    
    st.markdown(f"**Total Invoices:** {len(invoices)}")
    st.markdown("---")
    
    # Display invoices in cards
    for invoice in invoices:
        with st.container():
            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
            
            with col1:
                st.markdown(f"### {invoice['invoice_number']}")
                
                # Get client name
                client = db.get_client(invoice['client_id']) if invoice.get('client_id') else None
                client_name = client['name'] if client else 'N/A'
                st.markdown(f"**Client:** {client_name}")
                
                st.caption(f"Date: {utils.format_date(invoice['invoice_date'])}")
            
            with col2:
                st.metric("Total", utils.format_currency(invoice['total'], invoice.get('currency', 'USD')))
                st.caption(f"{len(invoice['items'])} items")
            
            with col3:
                status_badge = utils.get_status_badge_html(invoice['status'])
                st.markdown(status_badge, unsafe_allow_html=True)
            
            with col4:
                if st.button("👁️ View", key=f"view_{invoice['id']}", use_container_width=True):
                    st.session_state['view_invoice_id'] = invoice['id']
                    st.switch_page("pages/invoice_view.py")
                
                if st.button("🗑️ Delete", key=f"delete_{invoice['id']}", use_container_width=True, type="secondary"):
                    if st.session_state.get(f'confirm_delete_{invoice["id"]}'):
                        db.delete_invoice(invoice['id'])
                        st.success("Invoice deleted!")
                        del st.session_state[f'confirm_delete_{invoice["id"]}']
                        st.rerun()
                    else:
                        st.session_state[f'confirm_delete_{invoice["id"]}'] = True
                        st.warning("Click again to confirm")
            
            st.markdown("---")


def render_create_invoice():
    """Render form to create new invoice"""
    
    st.markdown("### Create New Invoice")
    
    # Initialize session state for items
    if 'invoice_items' not in st.session_state:
        st.session_state.invoice_items = []
    
    # Get clients and products
    clients = db.list_clients()
    products = db.list_products()
    
    if not clients:
        st.warning("⚠️ Please add at least one client before creating an invoice.")
        return
    
    if not products:
        st.warning("⚠️ Please add at least one product before creating an invoice.")
        return
    
    with st.form("create_invoice_form"):
        # Basic information
        col1, col2 = st.columns(2)
        
        with col1:
            client_options = {f"{c['name']} ({c.get('phone', 'No phone')})": c['id'] for c in clients}
            selected_client = st.selectbox("Select Client *", list(client_options.keys()))
            client_id = client_options[selected_client]
        
        with col2:
            currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "SAR", "AED", "EGP"])
        
        # Invoice items section
        st.markdown("---")
        st.markdown("### 📦 Invoice Items")
        
        # Add item interface
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        with col1:
            product_options = {f"{p['name']} - {utils.format_currency(p['price'], currency)}": p for p in products}
            selected_product_name = st.selectbox("Select Product", list(product_options.keys()), key="product_select")
        with col2:
            quantity = st.number_input("Qty", min_value=0.01, step=1.0, value=1.0, key="quantity_input")
        with col3:
            if st.form_submit_button("➕ Add Item", use_container_width=True):
                selected_product = product_options[selected_product_name]
                
                # Create item
                item = {
                    'product_id': selected_product['id'],
                    'product_name': selected_product['name'],
                    'unit': selected_product['unit'],
                    'quantity': quantity,
                    'unit_price': selected_product['price'],
                    'total': quantity * selected_product['price']
                }
                
                st.session_state.invoice_items.append(item)
        
        # Display current items
        if st.session_state.invoice_items:
            st.markdown("#### Current Items:")
            for idx, item in enumerate(st.session_state.invoice_items):
                col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
                with col1:
                    st.text(item['product_name'])
                with col2:
                    st.text(f"{item['quantity']} {item['unit']}")
                with col3:
                    st.text(utils.format_currency(item['unit_price'], currency))
                with col4:
                    st.text(utils.format_currency(item['total'], currency))
                with col5:
                    if st.form_submit_button("❌", key=f"remove_{idx}"):
                        st.session_state.invoice_items.pop(idx)
                        st.rerun()
        else:
            st.info("No items added yet. Add at least one item.")
        
        # Calculations
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            tax_percentage = st.number_input("Tax (%)", min_value=0.0, max_value=100.0, step=0.1, value=0.0)
        with col2:
            discount_percentage = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, step=0.1, value=0.0)
        with col3:
            status = st.selectbox("Status", ["Pending", "Paid", "Draft", "Cancelled"])
        
        notes = st.text_area("Notes (Optional)", placeholder="Add any additional notes...")
        
        # Calculate totals
        subtotal = sum(item['total'] for item in st.session_state.invoice_items)
        tax_amount = (subtotal * tax_percentage) / 100
        discount_amount = (subtotal * discount_percentage) / 100
        total = subtotal + tax_amount - discount_amount
        
        # Display totals
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Subtotal", utils.format_currency(subtotal, currency))
        with col2:
            st.metric("Tax", utils.format_currency(tax_amount, currency))
        with col3:
            st.metric("**Total**", utils.format_currency(total, currency))
        
        # Submit button
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            submitted = st.form_submit_button("✅ Create Invoice", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("🔄 Clear All", use_container_width=True):
                st.session_state.invoice_items = []
                st.rerun()
        
        if submitted:
            # Validation
            if not st.session_state.invoice_items:
                st.error("Please add at least one item to the invoice!")
                return
            
            # Generate invoice number
            inv_number = invoice_number.generate_invoice_number()
            
            # Create invoice
            invoice_data = {
                'invoice_number': inv_number,
                'client_id': client_id,
                'items': st.session_state.invoice_items,
                'subtotal': subtotal,
                'tax': tax_percentage,
                'discount': discount_percentage,
                'total': total,
                'currency': currency,
                'status': status,
                'notes': notes.strip() if notes else "",
                'pdf_path': ""
            }
            
            try:
                invoice = db.create_invoice(invoice_data)
                st.success(f"✅ Invoice {inv_number} created successfully!")
                st.balloons()
                
                # Clear items
                st.session_state.invoice_items = []
                
                # Redirect to view
                st.session_state['view_invoice_id'] = invoice['id']
                st.info("Click 'View' to see the invoice and generate PDF.")
                
            except Exception as e:
                st.error(f"Error creating invoice: {str(e)}")


if __name__ == "__main__":
    render()
