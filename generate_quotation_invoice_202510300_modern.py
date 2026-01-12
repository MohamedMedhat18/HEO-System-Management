"""Example: Quotation Invoice 202510300 using modern A4 layout

- Reuses the exact A4 layout from invoice_generator.create_invoice_pdf
  (same as INV-20251117-0001 design: full-width header, modern table,
  watermark, etc.).
- Only the data is customized for:
  - Client: El Fagr For Medical Devices
  - Date: 2025-10-25
  - Invoice/Ref No.: 202510300
  - Currency: EGP
  - Items: FOF_02 ... FVR_05 (3 rows)

Update quantities / prices / totals below to your real values, then run:

    python generate_quotation_invoice_202510300_modern.py

This will generate a PDF with the same proportions and A4 usage as
INV-20251117-0001, but with your quotation data.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from invoice_generator import create_invoice_pdf, INVOICE_DATA


def build_quotation_202510300_data() -> dict:
    """Return a data dict compatible with create_invoice_pdf.

    Starts from INVOICE_DATA (the exact-match design) and overrides
    only the fields specific to this quotation.
    """

    data = deepcopy(INVOICE_DATA)

    # --- Company info (kept as-is from base design) ---
    # You can adjust phone/email/website here if needed.

    # --- Invoice header meta ---
    data["invoice"]["type"] = "Quotation Invoice"  # Title box text
    data["invoice"]["number"] = "202510300"
    data["invoice"]["date"] = "2025-10-25"

    # --- Client info ---
    data["client"]["name"] = "El Fagr For Medical Devices"
    data["client"]["phone"] = "01116116090"
    data["client"]["address"] = "Cairo, Egypt"

    # --- Items table ---
    # Example realistic values (you can still override them later).
    # These are just to demonstrate layout + calculations clearly.
    data["items"] = [
        {
            "code": "FOF_02",
            "description": "Flowmeter FOF_02",
            "qty": 2.0,
            "unit_price": 2500.0,
        },
        {
            "code": "PST_01",
            "description": "Pressure Sensor PST_01",
            "qty": 1.0,
            "unit_price": 1800.0,
        },
        {
            "code": "FVR_05",
            "description": "Valve Regulator FVR_05",
            "qty": 3.0,
            "unit_price": 950.0,
        },
    ]

    # --- Totals ---
    # Calculated to match the sample item values above.
    # Subtotal = 2*2500 + 1*1800 + 3*950 = 12,650.00
    data["subtotal"] = 12650.0
    # Example: 0% discount, 14% tax on subtotal.
    data["discount"] = 0.0
    data["tax"] = round(0.14 * data["subtotal"], 2)
    data["currency"] = "EGP"

    # --- Seller / signature ---
    data["seller_name"] = "Dr. Baher Nabil"
    data["seller_date"] = "2025-10-25"

    return data


def main() -> None:
    data = build_quotation_202510300_data()

    output_dir = Path("generated_pdfs")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "Quotation_Invoice_202510300_modern.pdf"

    create_invoice_pdf(data, str(output_path))

    print(f"PDF generated successfully: {output_path}")
    print(f"Size: {output_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
