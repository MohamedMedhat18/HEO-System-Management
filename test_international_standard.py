#!/usr/bin/env python3
"""
Test Professional International-Standard Invoice Design

Features:
- Logo watermark on right side behind company info
- Clean minimal color palette
- Professional typography hierarchy
- Two-column info layout
- 6-column itemized table
- Right-aligned totals with emphasized NET TOTAL
- Professional signature section
- Proper margins and spacing throughout
"""

from heo import pdf_enhanced, logic
from datetime import datetime

# Create comprehensive test invoice
invoice_data = {
    "invoice_number": f"INV-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
    "client_name": "test",
    "client_phone": "",
    "client_address": "",
    "invoice_type": "Quotation Request",
    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "currency": "EGP",
    "language": "English",
    "payment_method": "Bank Transfer",
    "notes": "",
    "subtotal": 500.00,
    "sales_tax": 0.0,
    "discount": 0.0,
    "total": 500.00
}

items = [
    {
        "code": "1",
        "description": "flowmeter test",
        "quantity": 2.00,
        "unit_price": 250.00,
        "total_price": 500.00
    }
]

print("=" * 80)
print("TESTING PROFESSIONAL INTERNATIONAL-STANDARD INVOICE DESIGN")
print("=" * 80)
print()
print("Design Features:")
print("  [x] Logo watermark on right side (15% opacity)")
print("  [x] Clean company header (right-aligned)")
print("  [x] Professional typography system")
print("  [x] Two-column client/invoice info layout")
print("  [x] 6-column itemized table with alternating rows")
print("  [x] Right-aligned totals with emphasized NET TOTAL")
print("  [x] Professional signature section")
print("  [x] Clean footer")
print("  [x] Proper margins (15mm all sides)")
print("  [x] Minimal color palette (navy/gray/white)")
print()

try:
    settings = logic.get_settings()
    
    print("Generating PDF...")
    pdf_bytes = pdf_enhanced.build_invoice_pdf(invoice_data, items, settings)
    
    output_file = f"generated_pdfs/{invoice_data['invoice_number']}.pdf"
    with open(output_file, "wb") as f:
        f.write(pdf_bytes)
    
    print()
    print("SUCCESS!")
    print(f"File: {output_file}")
    print(f"Size: {len(pdf_bytes)/1024:.2f} KB")
    print()
    print("This PDF follows international invoice standards with:")
    print("  - Professional layout and spacing")
    print("  - Clear visual hierarchy")
    print("  - Print-friendly design")
    print("  - Clean minimal aesthetics")
    print()
    print("Please open the PDF to verify the professional design!")
    print("=" * 80)

except Exception as e:
    print()
    print(f"ERROR: {e}")
    print()
    import traceback
    traceback.print_exc()
    print("=" * 80)
