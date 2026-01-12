"""
Products Page - Manage products with stock tracking
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core import db, models, utils


def render():
    """Render products management page"""
    
    st.title("📦 Products Management")
    
    # Tabs for different views
    tab1, tab2 = st.tabs(["📋 All Products", "➕ Add New Product"])
    
    with tab1:
        render_products_list()
    
    with tab2:
        render_add_product()


def render_products_list():
    """Render list of all products"""
    
    # Search bar
    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("🔍 Search products", placeholder="Search by name or SKU...")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Get products
    products = db.list_products(search if search else None)
    
    if not products:
        st.info("No products found. Add your first product!")
        return
    
    st.markdown(f"**Total Products:** {len(products)}")
    st.markdown("---")
    
    # Display products in cards
    for product in products:
        with st.container():
            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
            
            with col1:
                st.markdown(f"### {product['name']}")
                if product.get('sku'):
                    st.markdown(f"**SKU:** {product['sku']}")
                if product.get('description'):
                    st.caption(utils.truncate_text(product['description'], 80))
            
            with col2:
                st.metric("Price", utils.format_currency(product['price'], 'USD'))
                st.caption(f"Unit: {product.get('unit', 'pcs')}")
            
            with col3:
                stock = product.get('quantity_in_stock', 0)
                stock_color = "🟢" if stock > 10 else "🟡" if stock > 0 else "🔴"
                st.metric("Stock", f"{stock_color} {stock}")
            
            with col4:
                if st.button("✏️ Edit", key=f"edit_{product['id']}", use_container_width=True):
                    st.session_state['edit_product_id'] = product['id']
                    st.rerun()
                
                if st.button("🗑️ Delete", key=f"delete_{product['id']}", use_container_width=True, type="secondary"):
                    if st.session_state.get(f'confirm_delete_{product["id"]}'):
                        db.delete_product(product['id'])
                        st.success("Product deleted!")
                        del st.session_state[f'confirm_delete_{product["id"]}']
                        st.rerun()
                    else:
                        st.session_state[f'confirm_delete_{product["id"]}'] = True
                        st.warning("Click again to confirm")
            
            st.markdown("---")
    
    # Edit product modal
    if 'edit_product_id' in st.session_state:
        render_edit_product(st.session_state['edit_product_id'])


def render_add_product():
    """Render form to add new product"""
    
    st.markdown("### Add New Product")
    
    with st.form("add_product_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Product Name *", placeholder="Enter product name")
            sku = st.text_input("SKU", placeholder="e.g., PROD-0001")
            unit = st.selectbox("Unit", ["pcs", "kg", "liter", "meter", "box", "set"])
        
        with col2:
            price = st.number_input("Unit Price *", min_value=0.0, step=0.01, format="%.2f")
            quantity = st.number_input("Quantity in Stock", min_value=0.0, step=1.0, format="%.2f")
        
        description = st.text_area("Description", placeholder="Enter product description (optional)")
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Add Product", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("🔄 Clear Form", use_container_width=True):
                st.rerun()
        
        if submitted:
            # Validation
            if not name or name.strip() == "":
                st.error("Product name is required!")
                return
            
            if price < 0:
                st.error("Price cannot be negative!")
                return
            
            # Create product
            product_data = {
                'name': name.strip(),
                'sku': sku.strip() if sku else "",
                'unit': unit,
                'price': price,
                'quantity_in_stock': quantity,
                'description': description.strip() if description else ""
            }
            
            try:
                product_id = db.create_product(product_data)
                st.success(f"✅ Product '{name}' added successfully!")
                st.balloons()
                
                # Clear form
                st.session_state.clear()
                st.rerun()
            except Exception as e:
                st.error(f"Error adding product: {str(e)}")


def render_edit_product(product_id: int):
    """Render form to edit existing product"""
    
    product = db.get_product(product_id)
    
    if not product:
        st.error("Product not found!")
        del st.session_state['edit_product_id']
        return
    
    st.markdown("---")
    st.markdown(f"### ✏️ Edit Product: {product['name']}")
    
    with st.form("edit_product_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Product Name *", value=product['name'])
            sku = st.text_input("SKU", value=product.get('sku', ''))
            unit = st.selectbox(
                "Unit", 
                ["pcs", "kg", "liter", "meter", "box", "set"],
                index=["pcs", "kg", "liter", "meter", "box", "set"].index(product.get('unit', 'pcs'))
            )
        
        with col2:
            price = st.number_input("Unit Price *", min_value=0.0, step=0.01, format="%.2f", value=float(product['price']))
            quantity = st.number_input("Quantity in Stock", min_value=0.0, step=1.0, format="%.2f", value=float(product.get('quantity_in_stock', 0)))
        
        description = st.text_area("Description", value=product.get('description', ''))
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                del st.session_state['edit_product_id']
                st.rerun()
        
        if submitted:
            # Validation
            if not name or name.strip() == "":
                st.error("Product name is required!")
                return
            
            if price < 0:
                st.error("Price cannot be negative!")
                return
            
            # Update product
            product_data = {
                'name': name.strip(),
                'sku': sku.strip() if sku else "",
                'unit': unit,
                'price': price,
                'quantity_in_stock': quantity,
                'description': description.strip() if description else ""
            }
            
            try:
                db.update_product(product_id, product_data)
                st.success(f"✅ Product '{name}' updated successfully!")
                del st.session_state['edit_product_id']
                st.rerun()
            except Exception as e:
                st.error(f"Error updating product: {str(e)}")


if __name__ == "__main__":
    render()
