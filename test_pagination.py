"""
Test invoice generation with 3 different dataset sizes
"""
import os
import sys
from pathlib import Path

# Add the workspace to path so we can import invoice_generator
sys.path.insert(0, str(Path(__file__).parent))

from invoice_generator import create_invoice_pdf, INVOICE_DATA

# ============================================================================
# TEST 1: SMALL DATASET (3 items)
# ============================================================================
small_data = INVOICE_DATA.copy()
small_data['items'] = INVOICE_DATA['items'][:3]
small_data['subtotal'] = sum(item['qty'] * item['unit_price'] for item in small_data['items'])
small_data['tax'] = small_data['subtotal'] * 0.14
output_small = 'test_small_3items.pdf'
create_invoice_pdf(small_data, output_small)
size_small = os.path.getsize(output_small)
print(f"✓ Test 1 - SMALL (3 items): {output_small} ({size_small} bytes)")

# ============================================================================
# TEST 2: MEDIUM DATASET (8 items)
# ============================================================================
medium_data = INVOICE_DATA.copy()
medium_items = INVOICE_DATA['items'] * 2  # 8 items by repeating
medium_data['items'] = medium_items[:8]
medium_data['subtotal'] = sum(item['qty'] * item['unit_price'] for item in medium_data['items'])
medium_data['tax'] = medium_data['subtotal'] * 0.14
output_medium = 'test_medium_8items.pdf'
create_invoice_pdf(medium_data, output_medium)
size_medium = os.path.getsize(output_medium)
print(f"✓ Test 2 - MEDIUM (8 items): {output_medium} ({size_medium} bytes)")

# ============================================================================
# TEST 3: LARGE DATASET (15 items)
# ============================================================================
large_data = INVOICE_DATA.copy()
large_items = INVOICE_DATA['items'] * 4  # 16 items by repeating 4x
large_data['items'] = large_items[:15]
large_data['subtotal'] = sum(item['qty'] * item['unit_price'] for item in large_data['items'])
large_data['tax'] = large_data['subtotal'] * 0.14
output_large = 'test_large_15items.pdf'
create_invoice_pdf(large_data, output_large)
size_large = os.path.getsize(output_large)
print(f"✓ Test 3 - LARGE (15 items): {output_large} ({size_large} bytes)")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "="*70)
print("PAGINATION & FILE SIZE TEST SUMMARY")
print("="*70)
print(f"Small  (3 items):  {size_small:>8} bytes")
print(f"Medium (8 items):  {size_medium:>8} bytes")
print(f"Large  (15 items): {size_large:>8} bytes")
print(f"\nFile size growth: {size_medium - size_small:+} bytes (3→8), {size_large - size_medium:+} bytes (8→15)")
print("="*70)
