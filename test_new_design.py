#!/usr/bin/env python3
"""
Test the new PDF design with logo and complete company information
"""

from heo import pdf_enhanced, logic
from datetime import datetime

# Create a test invoice with complete data
invoice_data = {
    "invoice_number": f"TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
    "client_name": "Test Client Company Ltd.",
    "client_phone": "+20 100 123 4567",
    "client_address": "123 Test Street, Cairo, Egypt",
    "invoice_type": "فاتورة / Invoice",
    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "currency": "EGP",
    "language": "English",
    "payment_method": "Bank Transfer",
    "notes": "Thank you for your business!",
    "subtotal": 5000.00,
    "sales_tax": 0.0,
    "discount": 0.0,
    "total": 5000.00
}

# Create test items
items = [
    {
        "code": "ITEM-001",
        "description": "Medical Equipment - Patient Monitor",
        "quantity": 2,
        "unit_price": 1500.00,
        "total_price": 3000.00
    },
    {
        "code": "ITEM-002",
        "description": "Surgical Instruments Set",
        "quantity": 1,
        "unit_price": 2000.00,
        "total_price": 2000.00
    }
]

print("=" * 70)
print("Testing New PDF Design with Complete Company Info")
print("=" * 70)
print()

try:
    # Get current settings
    settings = logic.get_settings()
    
    # Generate the PDF
    pdf_bytes = pdf_enhanced.build_invoice_pdf(invoice_data, items, settings)
    
    # Save to file
    output_file = f"generated_pdfs/{invoice_data['invoice_number']}.pdf"
    with open(output_file, "wb") as f:
        f.write(pdf_bytes)
    
    print(f"PDF Generated Successfully!")
    print(f"File: {output_file}")
    print(f"Size: {len(pdf_bytes)} bytes ({len(pdf_bytes)/1024:.2f} KB)")
    print()
    print("New Design Features:")
    print("   - Company Logo (40mm x 20mm)")
    print("   - Complete Company Information:")
    print("     * Company Name")
    print("     * Address")
    print("     * Phone")
    print("     * Email")
    print("     * Website")
    print("     * Tax ID")
    print("     * CR Number")
    print()
    print("Please check the generated PDF to verify the design!")
    print("=" * 70)

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
