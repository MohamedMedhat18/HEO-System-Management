#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import json
import os
import uuid
from datetime import datetime
from heo.db import init_db, get_connection
from heo.pdf import build_invoice_pdf

# Delete old database if exists
if os.path.exists('heo_system.db'):
    os.remove('heo_system.db')
    print('✓ Old database removed')

# Initialize database
init_db()
print('✓ Database initialized')

# Get sample data from database
conn = get_connection()
cursor = conn.cursor()

# Insert sample client
cursor.execute("""
    INSERT INTO clients (name, phone, address) 
    VALUES ('عميل الاختبار', '0555555555', 'العنوان الرئيسي')
""")
client_id = cursor.lastrowid

# Create sample items
items_json = json.dumps([
    {"name": "منتج اختبار 1", "quantity": 2, "unit_price": 250.00, "total": 500.00},
    {"name": "منتج اختبار 2", "quantity": 1, "unit_price": 750.00, "total": 750.00}
])

# Use unique invoice number
unique_number = f"INV-WHITE-FIX-{uuid.uuid4().hex[:8]}"

# Create invoice
cursor.execute("""
    INSERT INTO invoices (invoice_number, client_id, client_name, client_phone, client_address,
                         items_json, subtotal, discount, tax, total, status)
    VALUES (?, ?, 'عميل الاختبار', '0555555555', 'العنوان الرئيسي',
            ?, 1250.00, 0, 0, 1250.00, 'draft')
""", (unique_number, client_id, items_json))

invoice_id = cursor.lastrowid
conn.commit()

# Build PDF
invoice_data = {
    "number": unique_number,
    "client_name": "عميل الاختبار",
    "client_address": "العنوان الرئيسي",
    "client_phone": "0555555555",
    "subtotal": 1250.00,
    "discount": 0,
    "tax": 0,
    "total": 1250.00,
    "status": "draft"
}

items_data = [
    {"name": "منتج اختبار 1", "quantity": 2, "unit_price": 250.00, "total": 500.00},
    {"name": "منتج اختبار 2", "quantity": 1, "unit_price": 750.00, "total": 750.00}
]

settings_data = {
    "company_name": "شركة العينة",
    "company_logo": None,
    "language": "Arabic"
}

# Generate PDF
pdf_path = 'generated_pdfs/NET_TOTAL_WHITE_FIX.pdf'
pdf_bytes = build_invoice_pdf(invoice_data, items_data, settings_data)

# Write to file
with open(pdf_path, 'wb') as f:
    f.write(pdf_bytes)

print(f'✓ PDF generated: {pdf_path}')

conn.close()



