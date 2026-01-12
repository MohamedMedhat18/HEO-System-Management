
from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st
from pathlib import Path


def apply_page_config() -> None:
    st.set_page_config(
        page_title="HEO System",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_header(settings: Dict[str, Any]) -> None:
    logo_path = settings.get("logo_path") or "assets/logo.png"

    col_logo, col_title = st.columns([1, 4])
    with col_logo:
        if Path(logo_path).exists():
            st.image(logo_path, width=80)
    with col_title:
        st.title(settings.get("company_name", "HEO System"))
        st.caption("Invoice & Quotation Management")
    st.divider()


def sidebar_menu() -> str:
    with st.sidebar:
        # Header with logo/icon
        st.markdown("""
            <div style="text-align: center; padding: 1rem 0;">
                <h2 style="color: #1f77b4; margin: 0;">📊 HEO</h2>
                <p style="color: #666; font-size: 0.8rem; margin: 0;">Medical Systems</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Get current user role
        user = st.session_state.get("user")
        role = user.get("role") if user else "agent"
        
        # Define menu with icons based on role
        if role == "admin":
            menu_options = {
                "📊 Dashboard": "Dashboard",
                "📝 Create Invoice": "Create Invoice",
                "📋 Invoices": "Invoices",
                "🛒 Purchase Orders": "Purchase Orders",
                "📦 Products Inventory": "Products Inventory",
                "➕ Manage Products": "Manage Products",
                "👥 Clients": "Clients",
                "📈 Sales Reports": "Sales Reports",
                "👤 User Management": "User Management",
                "🔐 Manage Roles": "Manage Roles",
                "📜 Activity Logs": "Activity Logs",
                "📊 Stock Reports": "Stock Reports",
                "⚙️ Settings": "Settings"
            }
        
        elif role == "manager":
            menu_options = {
                "📊 Dashboard": "Dashboard",
                "📝 Create Invoice": "Create Invoice",
                "📋 Invoices": "Invoices",
                "🛒 Purchase Orders": "Purchase Orders",
                "📦 Products Inventory": "Products Inventory",
                "➕ Manage Products": "Manage Products",
                "👥 Clients": "Clients",
                "📈 Sales Reports": "Sales Reports",
                "👤 User Management": "User Management",
                "🔐 Manage Roles": "Manage Roles",
                "📊 Stock Reports": "Stock Reports",
                "⚙️ Settings": "Settings"
            }
        
        elif role == "sales_agent":
            menu_options = {
                "📊 My Dashboard": "My Dashboard",
                "📝 Create Invoice": "Create Invoice",
                "📋 My Invoices": "My Invoices",
                "📦 Products Inventory": "Products Inventory",
                "👥 Clients": "Clients"
            }
        
        elif role == "purchase_agent":
            menu_options = {
                "📊 My Dashboard": "My Dashboard",
                "🛒 Purchase Orders": "Purchase Orders",
                "📦 Products Inventory": "Products Inventory",
                "➕ Manage Products": "Manage Products"
            }
        
        elif role == "warehouse_manager":
            menu_options = {
                "📦 Inventory Dashboard": "Inventory Dashboard",
                "📋 Products Inventory": "Products Inventory",
                "➕ Manage Products": "Manage Products",
                "⚙️ Settings": "Settings"
            }
        
        else:
            # Default for old roles (agent, accountant, viewer)
            menu_options = {
                "📊 Dashboard": "Dashboard",
                "📝 Create Invoice": "Create Invoice",
                "📋 Invoices": "Invoices",
                "📦 Products": "Products",
                "👥 Clients": "Clients",
                "⚙️ Settings": "Settings"
            }
        
        # Custom CSS for Gmail-like navigation
        st.markdown("""
            <style>
            /* Hide default radio buttons */
            div[data-testid="stRadio"] > label {
                display: none;
            }
            
            /* Style radio options */
            div[data-testid="stRadio"] > div {
                gap: 0.25rem;
            }
            
            div[data-testid="stRadio"] > div > label {
                background: transparent;
                padding: 0.75rem 1rem;
                border-radius: 0 25px 25px 0;
                cursor: pointer;
                transition: all 0.2s;
                display: flex;
                align-items: center;
                margin-left: -1rem;
            }
            
            div[data-testid="stRadio"] > div > label:hover {
                background: rgba(31, 119, 180, 0.1);
            }
            
            /* Selected item */
            div[data-testid="stRadio"] > div > label:has(input:checked) {
                background: rgba(31, 119, 180, 0.2);
                font-weight: 600;
            }
            
            /* Hide radio circles */
            div[data-testid="stRadio"] input[type="radio"] {
                display: none;
            }
            
            /* Text styling */
            div[data-testid="stRadio"] > div > label > div {
                font-size: 0.95rem;
            }
            </style>
        """, unsafe_allow_html=True)
        
        # Display menu
        selected = st.radio(
            "Navigation",
            list(menu_options.keys()),
            label_visibility="collapsed"
        )
        
        # Get actual page name
        page = menu_options[selected]
        
        st.markdown("---")
        
        # User info at bottom
        if user:
            st.markdown(f"""
                <div style="padding: 0.5rem; background: rgba(31, 119, 180, 0.1); border-radius: 10px;">
                    <p style="margin: 0; font-size: 0.85rem;"><strong>👤 {user.get('username', 'User')}</strong></p>
                    <p style="margin: 0; font-size: 0.75rem; color: #666;">{role.replace('_', ' ').title()}</p>
                </div>
            """, unsafe_allow_html=True)
    
    return page


def metric_cards(metrics: List[Dict[str, Any]]) -> None:
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            st.metric(label=m["label"], value=m["value"], help=m.get("help"))
