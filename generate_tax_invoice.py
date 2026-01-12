"""
Generate TAX INVOICE sample using the new professional template
"""
from pathlib import Path
from heo import pdf_tax_invoice

OUT_DIR = Path("generated_pdfs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "TAX_INVOICE_SAMPLE.pdf"

# Sample invoice data
invoice = {
    "invoice_number": "INV-2026-001",
    "created_at": "2026-01-08",
    "language": "English",
    "currency": "EGP",
    "client_name": "ABC Construction Ltd.",
    "client_phone": "+20 123 456 7890",
    "client_address": "123 Main Street, Cairo, Egypt",
    "subtotal": 10000.00,
    "tax": 1400.00,
    "discount": 500.00,
    "total": 10900.00,
    "notes": "Payment terms: Net 30 days. Please reference invoice number on payment.",
}

items = [
    {
        "code": "ENG-001",
        "description": "Structural Engineering Design Services",
        "quantity": 1,
        "unit_price": 5000.00,
    },
    {
        "code": "ENG-002",
        "description": "Technical Drawings and Documentation",
        "quantity": 2,
        "unit_price": 2000.00,
    },
    {
        "code": "ENG-003",
        "description": "Site Supervision and Quality Control",
        "quantity": 1,
        "unit_price": 3000.00,
    },
]

settings = {
    "company_name": "EL HEKMA ENGINEERING OFFICE Co.",
    "company_address": "Engineering District, Cairo, Egypt",
    "company_phone": "+20 100 123 4567",
    "company_website": "www.elhekma.com",
    "company_tax_id": "123-456-789",
    "logo_path": "assets/logo.png",
}

pdf_bytes = pdf_tax_invoice.build_invoice_pdf(invoice, items, settings)
with open(OUT_FILE, "wb") as f:
    f.write(pdf_bytes)

print(f"✅ TAX INVOICE generated: {OUT_FILE}")
print(f"   Size: {len(pdf_bytes) / 1024:.2f} KB")
