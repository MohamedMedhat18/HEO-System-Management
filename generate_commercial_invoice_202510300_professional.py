"""Generate Commercial Invoice 202510300 with the exact professional blue design.

This script uses the same internal template that the app now uses for
"Commercial Invoice" (heo.pdf -> pdf_router -> pdf_professional).

Running this file will write a PDF under generated_pdfs/ with the
professional layout (header, table with Unit, totals, NET TOTAL,
THE SELLER, footer) exactly as in the reference design.
"""

from pathlib import Path
import importlib

from heo import db

# Ensure DB is ready (same pattern as other scripts)
db.init_db()

# Import routed PDF entrypoint (uses pdf_professional for Commercial Invoice)
pdf_mod = importlib.import_module("heo.pdf")

# ---- Invoice header data ----
invoice = {
    "invoice_type": "Commercial Invoice",  # routed to professional template
    "invoice_number": "202510300",
    "created_at": "2025-10-26",
    "language": "English",
    "currency": "EGP",
    "client_name": "El Fagr For Medical Devices",
    "client_phone": "01116116090",
    "client_country": "Egypt",
}

# ---- Invoice items (example content) ----
# Matches professional layout columns: #, Code, Description, Unit, Quantity, Unit Price, Total Price
items = [
    {
        "code": "FOF_02",
        "description": "Ceiling Pendant - Operation Room (FOF_02)",
        "unit": "Set",
        "quantity": 2.0,
        "unit_price": 2500.00,
    },
    {
        "code": "PST_01",
        "description": "Patient Stretcher Trolley (PST_01)",
        "unit": "Unit",
        "quantity": 1.0,
        "unit_price": 1800.00,
    },
    {
        "code": "FVR_05",
        "description": "Medical Bed with Side Rails (FVR_05)",
        "unit": "Unit",
        "quantity": 3.0,
        "unit_price": 950.00,
    },
]

# Compute simple totals for the footer/summary
subtotal = sum((it["quantity"] * it["unit_price"]) for it in items)
discount = 0.0
tax = 0.0
total = subtotal + tax - discount

invoice["subtotal"] = subtotal
invoice["discount"] = discount
invoice["tax"] = tax
invoice["total"] = total

# ---- Company settings (logo + info) ----
settings = {
    "company_name": "EL HEKMA ENGINEERING OFFICE Co.",
    "company_address": "41 Al-Mawardi Street, Al-Qasr Al-Aini, Cairo, Egypt",
    "company_phone": "+201026531004 / +201147304880",
    "company_website": "www.heomed.com",
    "logo_path": "assets/logo.png",
}

# ---- Output path ----
output_dir = Path("generated_pdfs")
output_dir.mkdir(exist_ok=True)

# استخدم نفس الاسم الذي أشرتَ إليه، حتى يتم استبدال
# الملف القديم Commercial_Invoice_202510300_2025-10-26 (1).pdf
output_path = output_dir / "Commercial_Invoice_202510300_2025-10-26 (1).pdf"

print("Generating Commercial Invoice 202510300 using professional design...")
pdf_bytes = pdf_mod.build_invoice_pdf(invoice, items, settings)
with open(output_path, "wb") as f:
    f.write(pdf_bytes)
print(f"Wrote: {output_path} ({len(pdf_bytes)/1024:.2f} KB)")
