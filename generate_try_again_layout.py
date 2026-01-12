"""Generate a PDF using the new clean engineering layout (Try Again).

Writes: generated_pdfs/TRY_AGAIN_INV_LAYOUT.pdf
"""

from pathlib import Path
from heo import pdf as heo_pdf

OUT_DIR = Path("generated_pdfs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "TRY_AGAIN_INV_LAYOUT.pdf"

# Use the exact values we extracted from INV-20251118-0001 where possible
invoice = {
    "invoice_number": "INV-20251118-0001",
    "created_at": "2025-11-18 21:36:36",
    "currency": "EGP",
    "client_ref": "test",  # should render as dotted line
    "subtotal": 250.00,
    "tax": 0.00,
    "discount": 0.00,
    "total": 250.00,
}

items = [
    {
        "code": "1",
        "description": "flowmeter test",
        "quantity": 1.00,
        "unit_price": 250.00,
    }
]

settings = {
    "company_name": "EL HEKMA ENGINEERING OFFICE Co.",
    "company_website": "www.hekma-eng.com",
    "seller_title": "THE SELLER",
    "seller_name": "EL HEKMA ENGINEERING OFFICE Co.",
}

pdf_bytes = heo_pdf.build_invoice_pdf(invoice, items, settings)
OUT_FILE.write_bytes(pdf_bytes)

print(f"✅ Generated: {OUT_FILE}")
print(f"   Size: {len(pdf_bytes)/1024:.2f} KB")
