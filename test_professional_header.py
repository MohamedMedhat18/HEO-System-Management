#!/usr/bin/env python3
"""
Test Professional Header Design - Logo LEFT, Company Info RIGHT
"""

from heo import pdf_enhanced, logic
from datetime import datetime

# Create test invoice
invoice_data = {
    "invoice_number": f"INV-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
    "client_name": "Test Client Ltd.",
    "client_phone": "+20 100 123 4567",
    "client_address": "123 Client Street, Cairo, Egypt",
    "invoice_type": "فاتورة / Invoice",
    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "currency": "EGP",
    "language": "English",
    "payment_method": "Cash",
    "notes": "Thank you for your business!",
    "subtotal": 1000.00,
    "sales_tax": 0.0,
    "discount": 0.0,
    "total": 1000.00
}

items = [
    {
        "code": "001",
        "description": "Flowmeter test",
        "quantity": 2.0,
        "unit_price": 250.00,
        "total_price": 500.00
    },
    {
        "code": "002",
        "description": "Installation Service",
        "quantity": 1.0,
        "unit_price": 500.00,
        "total_price": 500.00
    }
]

print("=" * 70)
print("Testing Professional Header Design")
print("=" * 70)
print()
print("Design Features:")
print("  - Logo on LEFT (Blue background)")
print("  - Company Info on RIGHT (White background)")
print("  - Professional border and spacing")
print()

try:
    settings = logic.get_settings()
    pdf_bytes = pdf_enhanced.build_invoice_pdf(invoice_data, items, settings)
    
    output_file = f"generated_pdfs/{invoice_data['invoice_number']}.pdf"
    with open(output_file, "wb") as f:
        f.write(pdf_bytes)
    
    print(f"SUCCESS! PDF Generated")
    print(f"File: {output_file}")
    print(f"Size: {len(pdf_bytes)/1024:.2f} KB")
    print()
    print("Please open the PDF to verify the professional design!")
    print("=" * 70)

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
