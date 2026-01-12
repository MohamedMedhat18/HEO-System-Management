"""
Dashboard Page - Modern responsive dashboard with statistics and recent invoices
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core import db, utils


def render():
    """Render dashboard page"""
    
    # Modern CSS styling
    st.markdown("""
    <style>
    /* Header Styling */
    .dashboard-header {
        background: linear-gradient(135deg, #183475 0%, #3880fa 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 15px rgba(24, 52, 117, 0.2);
        animation: slideInDown 0.5s ease-out;
    }
    
    .dashboard-title {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-align: center;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    
    .dashboard-subtitle {
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.1rem;
        text-align: center;
        margin-top: 0.5rem;
    }
    
    /* Stat Cards */
    .stat-card {
        background: linear-gradient(135deg, var(--card-color-1) 0%, var(--card-color-2) 100%);
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        animation: fadeInUp 0.6s ease-out;
        animation-fill-mode: both;
    }
    
    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
    }
    
    .stat-card-1 { 
        --card-color-1: #6C63FF;
        --card-color-2: #5A52D5;
        animation-delay: 0.1s;
    }
    .stat-card-2 { 
        --card-color-1: #00C17C;
        --card-color-2: #00A569;
        animation-delay: 0.2s;
    }
    .stat-card-3 { 
        --card-color-1: #FF6A3D;
        --card-color-2: #E85A2F;
        animation-delay: 0.3s;
    }
    .stat-card-4 { 
        --card-color-1: #3880fa;
        --card-color-2: #2868d8;
        animation-delay: 0.4s;
    }
    
    .stat-value {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0.5rem 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    
    .stat-label {
        color: rgba(255, 255, 255, 0.95);
        font-size: 1rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* White stat cards */
    .white-stat-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border: 2px solid #f0f2f6;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        animation: scaleIn 0.5s ease-out;
        animation-fill-mode: both;
    }
    
    .white-stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.12);
        border-color: #183475;
    }
    
    .white-stat-card-1 { animation-delay: 0.5s; }
    .white-stat-card-2 { animation-delay: 0.6s; }
    .white-stat-card-3 { animation-delay: 0.7s; }
    
    .white-stat-value {
        color: #183475;
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }
    
    .white-stat-label {
        color: #666;
        font-size: 0.95rem;
        font-weight: 500;
    }
    
    /* Table Section */
    .table-section {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
        margin-top: 2rem;
        animation: fadeInUp 0.6s ease-out;
        animation-delay: 0.8s;
        animation-fill-mode: both;
    }
    
    .section-title {
        color: #183475;
        font-size: 1.5rem;
        font-weight: 600;
        margin-bottom: 1.5rem;
        padding-bottom: 0.75rem;
        border-bottom: 3px solid #f0f2f6;
    }
    
    /* Professional Table */
    .invoice-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 1rem;
    }
    
    .invoice-table thead {
        background: linear-gradient(135deg, #183475 0%, #3880fa 100%);
    }
    
    .invoice-table th {
        color: white;
        padding: 1rem;
        text-align: left;
        font-weight: 600;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .invoice-table tbody tr {
        border-bottom: 1px solid #f0f2f6;
        transition: background-color 0.2s ease;
    }
    
    .invoice-table tbody tr:hover {
        background-color: #f8f9fa;
    }
    
    .invoice-table td {
        padding: 1rem;
        color: #333;
        font-size: 0.9rem;
    }
    
    /* Animations */
    @keyframes slideInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes scaleIn {
        from {
            opacity: 0;
            transform: scale(0.9);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Dashboard Header
    st.markdown("""
    <div class="dashboard-header">
        <h1 class="dashboard-title">Invoice Management Dashboard</h1>
        <p class="dashboard-subtitle">Welcome to EL HEKMA ENGINEERING OFFICE Co.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get statistics
    stats = db.get_dashboard_stats()
    
    # Main statistics - 4 gradient cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card stat-card-1">
            <div class="stat-label">Total Invoices</div>
            <div class="stat-value">{stats['total_invoices']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card stat-card-2">
            <div class="stat-label">Paid Invoices</div>
            <div class="stat-value">{stats['paid_invoices']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-card stat-card-3">
            <div class="stat-label">Pending Invoices</div>
            <div class="stat-value">{stats['pending_invoices']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        revenue_formatted = utils.format_currency(stats['total_revenue'], 'USD')
        st.markdown(f"""
        <div class="stat-card stat-card-4">
            <div class="stat-label">Total Revenue</div>
            <div class="stat-value">{revenue_formatted}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Additional statistics - 3 white cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="white-stat-card white-stat-card-1">
            <div class="white-stat-label">Total Clients</div>
            <div class="white-stat-value">{stats['total_clients']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="white-stat-card white-stat-card-2">
            <div class="white-stat-label">Total Products</div>
            <div class="white-stat-value">{stats['total_products']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="white-stat-card white-stat-card-3">
            <div class="white-stat-label">Cancelled</div>
            <div class="white-stat-value">{stats['cancelled_invoices']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Recent Invoices Table
    st.markdown("""
    <div class="table-section">
        <h2 class="section-title">Recent Invoices</h2>
    """, unsafe_allow_html=True)
    
    # Get recent invoices
    recent_invoices = db.list_invoices()[:10]  # Last 10 invoices
    
    if recent_invoices:
        # Build table HTML
        table_html = """
        <table class="invoice-table">
            <thead>
                <tr>
                    <th>Invoice #</th>
                    <th>Date</th>
                    <th>Client</th>
                    <th>Amount</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
        """
        
        for invoice in recent_invoices:
            # Get client name
            client = db.get_client(invoice['client_id']) if invoice.get('client_id') else None
            client_name = client['name'] if client else 'N/A'
            
            # Format date
            date = utils.format_date(invoice['invoice_date'])
            
            # Format amount
            amount = utils.format_currency(invoice['total'], invoice.get('currency', 'USD'))
            
            # Status badge
            status_badge = utils.get_status_badge_html(invoice['status'])
            
            table_html += f"""
                <tr>
                    <td><strong>{invoice['invoice_number']}</strong></td>
                    <td>{date}</td>
                    <td>{client_name}</td>
                    <td>{amount}</td>
                    <td>{status_badge}</td>
                </tr>
            """
        
        table_html += """
            </tbody>
        </table>
        """
        
        st.markdown(table_html, unsafe_allow_html=True)
    else:
        st.info("No invoices yet. Create your first invoice!")
    
    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    render()
