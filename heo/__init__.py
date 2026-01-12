# heo/__init__.py

from . import db, logic, ui

# Route to the correct PDF template based on invoice_type
try:
	from . import pdf_router as pdf
except Exception:
	# Fallback to existing generator if router isn't available
	try:
		from . import pdf_clean_engineering as pdf
	except Exception:
		from . import pdf_enhanced as pdf

__all__ = ["db", "logic", "pdf", "ui"]
