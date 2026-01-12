"""
Settings Page - Manage company settings and configuration
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core import db, models


def render():
    """Render settings page"""
    
    st.title("⚙️ Settings")
    
    # Get current settings
    settings = db.get_settings()
    
    # Tabs for different settings sections
    tab1, tab2 = st.tabs(["🏢 Company Information", "💱 Currency & Defaults"])
    
    with tab1:
        render_company_settings(settings)
    
    with tab2:
        render_currency_settings(settings)


def render_company_settings(settings: dict):
    """Render company information settings"""
    
    st.markdown("### Company Information")
    st.markdown("Update your company details that will appear on invoices and documents.")
    st.markdown("---")
    
    with st.form("company_settings_form"):
        company_name = st.text_input(
            "Company Name *",
            value=settings.get('company_name', 'EL HEKMA ENGINEERING OFFICE Co.'),
            placeholder="Enter company name"
        )
        
        company_address = st.text_area(
            "Company Address",
            value=settings.get('company_address', ''),
            placeholder="Enter full company address",
            height=100
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            company_phone = st.text_input(
                "Company Phone",
                value=settings.get('company_phone', ''),
                placeholder="e.g., +1234567890"
            )
        
        with col2:
            company_tax_id = st.text_input(
                "Tax ID / VAT Number",
                value=settings.get('company_tax_id', ''),
                placeholder="e.g., TAX-123456"
            )
        
        st.markdown("---")
        
        # Logo upload (placeholder for now)
        st.markdown("#### Company Logo")
        st.info("💡 Logo upload feature: Place your logo as `logo.png` in the `streamlit_app/assets/` folder.")
        
        logo_path = st.text_input(
            "Logo Path",
            value=settings.get('logo_path', 'assets/logo.png'),
            help="Relative path to logo file"
        )
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("💾 Save Company Settings", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("🔄 Reset to Defaults", use_container_width=True):
                st.rerun()
        
        if submitted:
            # Validation
            if not company_name or company_name.strip() == "":
                st.error("Company name is required!")
                return
            
            # Update settings
            settings_data = {
                'company_name': company_name.strip(),
                'company_address': company_address.strip() if company_address else "",
                'company_phone': company_phone.strip() if company_phone else "",
                'company_tax_id': company_tax_id.strip() if company_tax_id else "",
                'logo_path': logo_path.strip() if logo_path else "assets/logo.png"
            }
            
            try:
                db.update_settings(settings_data)
                st.success("✅ Company settings saved successfully!")
                st.balloons()
                st.rerun()
            except Exception as e:
                st.error(f"Error saving settings: {str(e)}")


def render_currency_settings(settings: dict):
    """Render currency and default settings"""
    
    st.markdown("### Currency & Defaults")
    st.markdown("Configure default currency and other system preferences.")
    st.markdown("---")
    
    with st.form("currency_settings_form"):
        st.markdown("#### Default Currency")
        st.markdown("This currency will be pre-selected when creating new invoices.")
        
        currencies = {
            'USD': '🇺🇸 US Dollar (USD)',
            'EUR': '🇪🇺 Euro (EUR)',
            'GBP': '🇬🇧 British Pound (GBP)',
            'SAR': '🇸🇦 Saudi Riyal (SAR)',
            'AED': '🇦🇪 UAE Dirham (AED)',
            'EGP': '🇪🇬 Egyptian Pound (EGP)',
            'JPY': '🇯🇵 Japanese Yen (JPY)'
        }
        
        current_currency = settings.get('default_currency', 'USD')
        currency_options = list(currencies.values())
        currency_keys = list(currencies.keys())
        
        default_index = currency_keys.index(current_currency) if current_currency in currency_keys else 0
        
        selected_currency_display = st.selectbox(
            "Default Currency",
            currency_options,
            index=default_index
        )
        
        # Get currency code from display value
        selected_currency = currency_keys[currency_options.index(selected_currency_display)]
        
        st.markdown("---")
        
        # Additional settings can be added here
        st.markdown("#### Other Settings")
        st.info("Additional system settings will be available in future updates.")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("💾 Save Currency Settings", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("🔄 Reset to Defaults", use_container_width=True):
                st.rerun()
        
        if submitted:
            # Update settings
            settings_data = {
                'default_currency': selected_currency
            }
            
            try:
                db.update_settings(settings_data)
                st.success("✅ Currency settings saved successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Error saving settings: {str(e)}")
    
    # System information
    st.markdown("---")
    st.markdown("### 📊 System Information")
    
    col1, col2, col3 = st.columns(3)
    
    # Get system stats
    stats = db.get_dashboard_stats()
    
    with col1:
        st.metric("Total Clients", stats['total_clients'])
    
    with col2:
        st.metric("Total Products", stats['total_products'])
    
    with col3:
        st.metric("Total Invoices", stats['total_invoices'])


if __name__ == "__main__":
    render()
