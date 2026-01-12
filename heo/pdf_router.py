"""PDF generation router.

The Streamlit app imports `from heo import pdf` and calls `pdf.build_invoice_pdf(...)`.
This module routes to the correct template based on `invoice_type`.

Keep this minimal and stable: no UI changes, only internal dispatch.
"""

from __future__ import annotations

from typing import Any, Dict, List

from . import pdf_clean_engineering
from . import pdf_quotation
from . import pdf_modern_invoice
from . import pdf_professional


def build_invoice_pdf(invoice: Dict[str, Any], items: List[Dict[str, Any]], settings: Dict[str, Any]) -> bytes:
    invoice_type = str(invoice.get("invoice_type") or invoice.get("type") or "").strip()

    if invoice_type == "Quotation Request":
        return pdf_quotation.build_invoice_pdf(invoice, items, settings)

    # Use the professional blue template design for
    # Commercial and Quotation invoices (exact layout).
    if invoice_type in {"Quotation Invoice", "Commercial Invoice"}:
        return pdf_professional.build_invoice_pdf(invoice, items, settings)

    # Default/fallback: keep current behavior for other invoice types.
    return pdf_clean_engineering.build_invoice_pdf(invoice, items, settings)
