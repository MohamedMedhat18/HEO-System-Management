"""
HEO Invoice Management System - Main Application Entry Point
Modern, Professional Invoice & Quotation Management System
"""

import streamlit as st
import sys
from pathlib import Path

# Add core directory to path
sys.path.append(str(Path(__file__).parent))

from core import db

# Page configuration
st.set_page_config(
    page_title="HEO Invoice Management",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
db.init_database()

# Custom CSS for modern styling
st.markdown("""
<style>
    /* Import Inter font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Global styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background-color: #f8f9fa;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #183475 0%, #2d4a8a 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    /* Sidebar navigation buttons */
    [data-testid="stSidebar"] button {
        background-color: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
        transition: all 0.3s ease !important;
    }
    
    [data-testid="stSidebar"] button:hover {
        background-color: rgba(255, 255, 255, 0.2) !important;
        transform: translateX(5px);
    }
    
    /* Logo section */
    .sidebar-logo {
        text-align: center;
        padding: 2rem 1rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.2);
        margin-bottom: 2rem;
    }
    
    .sidebar-logo h1 {
        color: white;
        font-size: 1.5rem;
        font-weight: 700;
        margin: 0;
    }
    
    .sidebar-logo p {
        color: rgba(255, 255, 255, 0.8);
        font-size: 0.9rem;
        margin-top: 0.5rem;
    }
    
    /* Navigation section titles */
    .nav-section-title {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 1.5rem 0 0.75rem 0;
        padding: 0 1rem;
    }
    
    /* Buttons */
    .stButton button {
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    
    /* Cards */
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        margin-bottom: 1rem;
    }
    
    /* Forms */
    .stTextInput input, .stTextArea textarea, .stSelectbox select {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
        transition: border-color 0.3s ease;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox select:focus {
        border-color: #183475;
        box-shadow: 0 0 0 2px rgba(24, 52, 117, 0.1);
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #183475;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Responsive design */
    @media (max-width: 768px) {
        .sidebar-logo h1 {
            font-size: 1.2rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
with st.sidebar:
    # Logo section
    st.markdown("""
    <div class="sidebar-logo">
        <h1>📄 HEO System</h1>
        <p>Invoice Management</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation
    st.markdown('<div class="nav-section-title">Main Menu</div>', unsafe_allow_html=True)
    
    if st.button("🏠 Dashboard", use_container_width=True):
        st.session_state['current_page'] = 'dashboard'
        st.rerun()
    
    st.markdown('<div class="nav-section-title">Management</div>', unsafe_allow_html=True)
    
    if st.button("📄 Invoices", use_container_width=True):
        st.session_state['current_page'] = 'invoices'
        st.rerun()
    
    if st.button("👥 Clients", use_container_width=True):
        st.session_state['current_page'] = 'clients'
        st.rerun()
    
    if st.button("📦 Products", use_container_width=True):
        st.session_state['current_page'] = 'products'
        st.rerun()
    
    st.markdown('<div class="nav-section-title">System</div>', unsafe_allow_html=True)
    
    if st.button("⚙️ Settings", use_container_width=True):
        st.session_state['current_page'] = 'settings'
        st.rerun()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 1rem; color: rgba(255, 255, 255, 0.6); font-size: 0.85rem;">
        <p>EL HEKMA ENGINEERING<br>OFFICE Co.</p>
        <p style="font-size: 0.75rem; margin-top: 0.5rem;">v1.0.0 - 2024</p>
    </div>
    """, unsafe_allow_html=True)

# Initialize current page in session state
if 'current_page' not in st.session_state:
    st.session_state['current_page'] = 'dashboard'

# Route to appropriate page
current_page = st.session_state['current_page']

if current_page == 'dashboard':
    from pages import dashboard
    dashboard.render()

elif current_page == 'invoices':
    from pages import invoices
    invoices.render()

elif current_page == 'clients':
    from pages import clients
    clients.render()

elif current_page == 'products':
    from pages import products
    products.render()

elif current_page == 'settings':
    from pages import settings
    settings.render()

elif current_page == 'invoice_view':
    from pages import invoice_view
    invoice_view.render()

else:
    # Default to dashboard
    from pages import dashboard
    dashboard.render()
