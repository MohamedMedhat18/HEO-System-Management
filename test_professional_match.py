#!/usr/bin/env python3
"""
Test Professional Design - Matching INV-20251117-0001.pdf
Full blue header, dark blue title, dark blue table header, dark blue NET TOTAL
"""

from heo import pdf_enhanced, logic
from datetime import datetime

# Create test invoice matching the professional design
invoice_data = {
    "invoice_number": f"INV-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
    "client_name": "test",
    "client_phone": "",
    "client_address": "",
    "invoice_type": "Quotation Request",
    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "currency": "EGP",
    "language": "English",
    "payment_method": "",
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

print("=" * 70)
print("Testing Professional Design - Matching INV-20251117-0001.pdf")
print("=" * 70)
print()
print("Design Elements:")
print("  [x] Full Blue Header (Company name + WEB)")
print("  [x] Dark Blue Title Box (Quotation Request)")
print("  [x] Dark Blue Table Header")
print("  [x] Dark Blue NET TOTAL Box")
print("  [x] HEO Watermark")
print()

try:
    settings = logic.get_settings()
    pdf_bytes = pdf_enhanced.build_invoice_pdf(invoice_data, items, settings)
    
    output_file = f"generated_pdfs/{invoice_data['invoice_number']}.pdf"
    with open(output_file, "wb") as f:
        f.write(pdf_bytes)
    
    print(f"SUCCESS!")
    print(f"File: {output_file}")
    print(f"Size: {len(pdf_bytes)/1024:.2f} KB")
    print()
    print("Please compare with: generated_pdfs/INV-20251117-0001.pdf")
    print("=" * 70)

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
