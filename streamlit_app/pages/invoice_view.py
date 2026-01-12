"""
Invoice View Page - View single invoice details and generate/download PDF
"""

import streamlit as st
import sys
from pathlib import Path
import os

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core import db, utils, pdf


def render():
    """Render invoice view page"""
    
    # Get invoice ID from session state
    invoice_id = st.session_state.get('view_invoice_id')
    
    if not invoice_id:
        st.warning("No invoice selected. Please select an invoice from the list.")
        if st.button("← Go to Invoices"):
            st.switch_page("pages/invoices.py")
        return
    
    # Get invoice data
    invoice = db.get_invoice(invoice_id)
    
    if not invoice:
        st.error("Invoice not found!")
        if st.button("← Go to Invoices"):
            del st.session_state['view_invoice_id']
            st.switch_page("pages/invoices.py")
        return
    
    # Get related data
    client = db.get_client(invoice['client_id']) if invoice.get('client_id') else None
    settings = db.get_settings()
    
    # Header with back button
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("← Back"):
            del st.session_state['view_invoice_id']
            st.switch_page("pages/invoices.py")
    
    st.title(f"📄 Invoice: {invoice['invoice_number']}")
    st.markdown("---")
    
    # Invoice details in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 📅 Invoice Details")
        st.markdown(f"**Date:** {utils.format_date(invoice['invoice_date'])}")
        st.markdown(f"**Status:** {invoice['status']}")
        status_badge = utils.get_status_badge_html(invoice['status'])
        st.markdown(status_badge, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 👤 Client Information")
        if client:
            st.markdown(f"**Name:** {client['name']}")
            if client.get('phone'):
                st.markdown(f"**Phone:** {client['phone']}")
            if client.get('address'):
                st.markdown(f"**Address:** {client['address']}")
        else:
            st.markdown("*No client information*")
    
    with col3:
        st.markdown("### 💰 Payment Summary")
        st.markdown(f"**Currency:** {invoice.get('currency', 'USD')}")
        st.markdown(f"**Subtotal:** {utils.format_currency(invoice['subtotal'], invoice.get('currency', 'USD'))}")
        if invoice.get('tax', 0) > 0:
            tax_amount = (invoice['subtotal'] * invoice['tax']) / 100
            st.markdown(f"**Tax ({invoice['tax']}%):** {utils.format_currency(tax_amount, invoice.get('currency', 'USD'))}")
        if invoice.get('discount', 0) > 0:
            discount_amount = (invoice['subtotal'] * invoice['discount']) / 100
            st.markdown(f"**Discount ({invoice['discount']}%):** -{utils.format_currency(discount_amount, invoice.get('currency', 'USD'))}")
        st.markdown(f"### **Total:** {utils.format_currency(invoice['total'], invoice.get('currency', 'USD'))}")
    
    # Items table
    st.markdown("---")
    st.markdown("### 📦 Invoice Items")
    
    # Create table HTML
    table_html = """
    <table style="width: 100%; border-collapse: collapse; margin-top: 1rem;">
        <thead style="background: linear-gradient(135deg, #183475 0%, #3880fa 100%); color: white;">
            <tr>
                <th style="padding: 12px; text-align: left;">#</th>
                <th style="padding: 12px; text-align: left;">Product</th>
                <th style="padding: 12px; text-align: center;">Unit</th>
                <th style="padding: 12px; text-align: right;">Quantity</th>
                <th style="padding: 12px; text-align: right;">Unit Price</th>
                <th style="padding: 12px; text-align: right;">Total</th>
            </tr>
        </thead>
        <tbody>
    """
    
    for idx, item in enumerate(invoice['items'], 1):
        bg_color = "#f8f9fa" if idx % 2 == 0 else "white"
        table_html += f"""
            <tr style="background-color: {bg_color}; border-bottom: 1px solid #dee2e6;">
                <td style="padding: 12px;">{idx}</td>
                <td style="padding: 12px;">{item['product_name']}</td>
                <td style="padding: 12px; text-align: center;">{item['unit']}</td>
                <td style="padding: 12px; text-align: right;">{item['quantity']:.2f}</td>
                <td style="padding: 12px; text-align: right;">{utils.format_currency(item['unit_price'], invoice.get('currency', 'USD'))}</td>
                <td style="padding: 12px; text-align: right; font-weight: bold;">{utils.format_currency(item['total'], invoice.get('currency', 'USD'))}</td>
            </tr>
        """
    
    table_html += """
        </tbody>
    </table>
    """
    
    st.markdown(table_html, unsafe_allow_html=True)
    
    # Notes
    if invoice.get('notes'):
        st.markdown("---")
        st.markdown("### 📝 Notes")
        st.info(invoice['notes'])
    
    # PDF Actions
    st.markdown("---")
    st.markdown("### 📥 PDF Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Generate PDF", use_container_width=True, type="primary"):
            try:
                # Generate PDF path
                pdf_filename = f"{invoice['invoice_number']}.pdf"
                pdf_dir = Path(__file__).parent.parent.parent / "generated_pdfs"
                pdf_path = pdf_dir / pdf_filename
                
                # Ensure directory exists
                pdf_dir.mkdir(exist_ok=True)
                
                # Generate PDF
                pdf.generate_invoice_pdf(
                    invoice_data=invoice,
                    client_data=client if client else {},
                    company_data=settings,
                    output_path=str(pdf_path)
                )
                
                # Update invoice with PDF path
                db.update_invoice(invoice_id, {'pdf_path': str(pdf_path)})
                
                st.success(f"✅ PDF generated successfully: {pdf_filename}")
                st.session_state['pdf_generated'] = True
                st.rerun()
                
            except Exception as e:
                st.error(f"Error generating PDF: {str(e)}")
    
    # Download button (show if PDF exists)
    pdf_path = invoice.get('pdf_path')
    if pdf_path and os.path.exists(pdf_path):
        with col2:
            with open(pdf_path, "rb") as pdf_file:
                st.download_button(
                    label="⬇️ Download PDF",
                    data=pdf_file,
                    file_name=f"{invoice['invoice_number']}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        
        with col3:
            if st.button("🗑️ Delete PDF", use_container_width=True, type="secondary"):
                try:
                    os.remove(pdf_path)
                    db.update_invoice(invoice_id, {'pdf_path': ''})
                    st.success("PDF deleted!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error deleting PDF: {str(e)}")
    
    # Update status section
    st.markdown("---")
    st.markdown("### ⚙️ Update Status")
    
    col1, col2 = st.columns(2)
    with col1:
        new_status = st.selectbox(
            "Change Status",
            ["Pending", "Paid", "Draft", "Cancelled"],
            index=["Pending", "Paid", "Draft", "Cancelled"].index(invoice['status'])
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("💾 Update Status", use_container_width=True):
            try:
                db.update_invoice(invoice_id, {'status': new_status})
                st.success(f"Status updated to {new_status}!")
                st.rerun()
            except Exception as e:
                st.error(f"Error updating status: {str(e)}")


if __name__ == "__main__":
    render()
