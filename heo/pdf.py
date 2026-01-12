"""PDF generation entrypoint (backward compatible).

The Streamlit app (and scripts) should import this as:

    from heo import pdf
    pdf.build_invoice_pdf(...)

Internally this simply forwards to ``pdf_router.build_invoice_pdf`` so
that routing logic stays in a single place.
"""

from __future__ import annotations

from .pdf_router import build_invoice_pdf

__all__ = ["build_invoice_pdf"]

