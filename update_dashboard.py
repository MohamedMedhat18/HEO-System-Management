"""Script to update dashboard statistics cards"""
import re

# Read the file
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern 1: Update stat cards to use stat-card class
replacements = [
    # Card 1
    (r"<div style='background: white; padding: 1\.5rem; border-radius: 12px; box-shadow: 0 2px 8px rgba\(0,0,0,0\.08\); border-left: 4px solid #3880fa;'>",
     '<div class="stat-card" style="--card-color: #005DFF; animation-delay: 0.5s;">'),
    
    # Card icons and labels - Invoice
    (r"<div style='color: #666; font-size: 0\.9rem; margin-bottom: 0\.5rem;'>📄 Total Invoices</div>\s*<div style='color: #183475; font-size: 2rem; font-weight: 600;'>\{len\(invoices\)\}</div>",
     '<div class="stat-card-icon" style="background: linear-gradient(135deg, #005DFF, #0047CC);">📄</div>\n                <div class="stat-card-label">Total Invoices</div>\n                <div class="stat-card-number">{len(invoices)}</div>'),
    
    # Card icons and labels - Clients (contains corrupted char)
    (r"<div style='color: #666; font-size: 0\.9rem; margin-bottom: 0\.5rem;'>.*Total Clients</div>\s*<div style='color: #183475; font-size: 2rem; font-weight: 600;'>\{len\(clients\)\}</div>",
     '<div class="stat-card-icon" style="background: linear-gradient(135deg, #00C17C, #00A066);">👥</div>\n                <div class="stat-card-label">Total Clients</div>\n                <div class="stat-card-number">{len(clients)}</div>'),
    
    # Card icons and labels - Products (contains corrupted char)
    (r"<div style='color: #666; font-size: 0\.9rem; margin-bottom: 0\.5rem;'>.*Products</div>\s*<div style='color: #183475; font-size: 2rem; font-weight: 600;'>\{len\(products\)\}</div>",
     '<div class="stat-card-icon" style="background: linear-gradient(135deg, #6C63FF, #5A52D5);">📦</div>\n                <div class="stat-card-label">Products</div>\n                <div class="stat-card-number">{len(products)}</div>'),
]

for old_pattern, new_text in replacements:
    content = re.sub(old_pattern, new_text, content)

# Update comment
content = content.replace("# Second row - Additional metrics", "# Additional Statistics Cards")

# Update Recent Invoices section
content = content.replace(
    '''    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("### 📋 Recent Invoices")''',
    '''    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Recent Invoices Section
    st.markdown("""
        <div class="invoice-table">
            <div class="table-header">📋 Recent Invoices</div>
        </div>
    """, unsafe_allow_html=True)'''
)

# Update table display
old_table_code = '''    # Display recent invoices in table format
    top_10 = sorted(invoices, key=lambda x: x.get("created_at", ""), reverse=True)[:10]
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
    st.dataframe(rows, use_container_width=True, hide_index=True)'''

new_table_code = '''    # Display recent invoices in modern table format
    top_10 = sorted(invoices, key=lambda x: x.get("created_at", ""), reverse=True)[:10]
    
    # Create modern table rows with status badges
    table_html = """
    <div style="background: white; border-radius: 0 0 16px 16px; overflow: hidden; padding: 0;">
        <table class="modern-table">
            <thead>
                <tr>
                    <th>Invoice #</th>
                    <th>Client</th>
                    <th>Total</th>
                    <th>Currency</th>
                    <th>Status</th>
                    <th>Date</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for inv in top_10:
        status = inv.get("status", "Pending")
        status_class = f"status-{status.lower()}"
        table_html += f"""
            <tr>
                <td><span class="invoice-number">{inv['invoice_number']}</span></td>
                <td>{inv['client_name']}</td>
                <td><strong>{inv['total']:.2f}</strong></td>
                <td>{inv['currency']}</td>
                <td><span class="status-badge {status_class}">{status}</span></td>
                <td>{inv['created_at']}</td>
            </tr>
        """
    
    table_html += """
            </tbody>
        </table>
    </div>
    """
    
    st.markdown(table_html, unsafe_allow_html=True)'''

content = content.replace(old_table_code, new_table_code)

# Write the file back
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Dashboard updated successfully!")
print("  - Updated statistics cards with modern design")
print("  - Updated Recent Invoices section with modern table")
print("  - Added animations and hover effects")
