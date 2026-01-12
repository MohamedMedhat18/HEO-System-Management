"""
Clients Page - Manage clients (without email field)
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core import db, models, utils


def render():
    """Render clients management page"""
    
    st.title("👥 Clients Management")
    
    # Tabs for different views
    tab1, tab2 = st.tabs(["📋 All Clients", "➕ Add New Client"])
    
    with tab1:
        render_clients_list()
    
    with tab2:
        render_add_client()


def render_clients_list():
    """Render list of all clients"""
    
    # Search bar
    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("🔍 Search clients", placeholder="Search by name or phone...")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Get clients
    clients = db.list_clients(search if search else None)
    
    if not clients:
        st.info("No clients found. Add your first client!")
        return
    
    st.markdown(f"**Total Clients:** {len(clients)}")
    st.markdown("---")
    
    # Display clients in cards
    for client in clients:
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"### {client['name']}")
                if client.get('phone'):
                    st.markdown(f"📞 {client['phone']}")
                if client.get('address'):
                    st.markdown(f"📍 {client['address']}")
                st.caption(f"Added: {utils.format_date(client['created_at'])}")
            
            with col2:
                if st.button("✏️ Edit", key=f"edit_{client['id']}", use_container_width=True):
                    st.session_state['edit_client_id'] = client['id']
                    st.rerun()
            
            with col3:
                if st.button("🗑️ Delete", key=f"delete_{client['id']}", use_container_width=True, type="secondary"):
                    if st.session_state.get(f'confirm_delete_{client["id"]}'):
                        db.delete_client(client['id'])
                        st.success("Client deleted!")
                        del st.session_state[f'confirm_delete_{client["id"]}']
                        st.rerun()
                    else:
                        st.session_state[f'confirm_delete_{client["id"]}'] = True
                        st.warning("Click again to confirm deletion")
            
            st.markdown("---")
    
    # Edit client modal
    if 'edit_client_id' in st.session_state:
        render_edit_client(st.session_state['edit_client_id'])


def render_add_client():
    """Render form to add new client"""
    
    st.markdown("### Add New Client")
    
    with st.form("add_client_form"):
        name = st.text_input("Client Name *", placeholder="Enter client name")
        phone = st.text_input("Phone Number", placeholder="e.g., +1234567890")
        address = st.text_area("Address", placeholder="Enter full address")
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Add Client", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("🔄 Clear Form", use_container_width=True):
                st.rerun()
        
        if submitted:
            # Validation
            if not name or name.strip() == "":
                st.error("Client name is required!")
                return
            
            if phone and not utils.validate_phone(phone):
                st.error("Invalid phone number format!")
                return
            
            # Create client
            client_data = {
                'name': name.strip(),
                'phone': phone.strip() if phone else "",
                'address': address.strip() if address else ""
            }
            
            try:
                client_id = db.create_client(client_data)
                st.success(f"✅ Client '{name}' added successfully!")
                st.balloons()
                
                # Clear form
                st.session_state.clear()
                st.rerun()
            except Exception as e:
                st.error(f"Error adding client: {str(e)}")


def render_edit_client(client_id: int):
    """Render form to edit existing client"""
    
    client = db.get_client(client_id)
    
    if not client:
        st.error("Client not found!")
        del st.session_state['edit_client_id']
        return
    
    st.markdown("---")
    st.markdown(f"### ✏️ Edit Client: {client['name']}")
    
    with st.form("edit_client_form"):
        name = st.text_input("Client Name *", value=client['name'])
        phone = st.text_input("Phone Number", value=client.get('phone', ''))
        address = st.text_area("Address", value=client.get('address', ''))
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                del st.session_state['edit_client_id']
                st.rerun()
        
        if submitted:
            # Validation
            if not name or name.strip() == "":
                st.error("Client name is required!")
                return
            
            if phone and not utils.validate_phone(phone):
                st.error("Invalid phone number format!")
                return
            
            # Update client
            client_data = {
                'name': name.strip(),
                'phone': phone.strip() if phone else "",
                'address': address.strip() if address else ""
            }
            
            try:
                db.update_client(client_id, client_data)
                st.success(f"✅ Client '{name}' updated successfully!")
                del st.session_state['edit_client_id']
                st.rerun()
            except Exception as e:
                st.error(f"Error updating client: {str(e)}")


if __name__ == "__main__":
    render()
