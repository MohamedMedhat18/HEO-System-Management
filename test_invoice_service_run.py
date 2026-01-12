from heo.invoice_service import InvoiceStatusManager
from datetime import datetime, timedelta

print('Testing get_days_until_auto_cancel with integer id (likely not present in DB)...')
res = InvoiceStatusManager.get_days_until_auto_cancel(999999)
print('Result for non-existing id:', res)

print('\nTesting get_days_until_auto_cancel with invoice dict (Pending, created 5 business days ago)...')
created = (datetime.utcnow() - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
invoice = {
    'id': -1,
    'invoice_number': 'TEST-000',
    'status': 'Pending',
    'status_locked': 0,
    'created_at': created
}
res2 = InvoiceStatusManager.get_days_until_auto_cancel(invoice)
print('Result for constructed invoice dict:', res2)
