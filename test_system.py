"""
Comprehensive System Test Script
Tests all critical functionality before release
"""

import sys
import traceback
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

def test_database_initialization():
    """Test database setup and migrations"""
    print("\n=== Testing Database Initialization ===")
    try:
        from heo import db
        db.init_db()
        print("✓ Database initialized successfully")
        
        # Test connection
        conn = db.get_connection()
        cur = conn.cursor()
        
        # Check tables exist
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row['name'] for row in cur.fetchall()]
        required_tables = ['products', 'clients', 'invoices', 'settings']
        
        for table in required_tables:
            if table in tables:
                print(f"✓ Table '{table}' exists")
            else:
                print(f"✗ Table '{table}' missing")
                return False
        
        # Check invoice columns
        cur.execute("PRAGMA table_info(invoices)")
        columns = {row['name'] for row in cur.fetchall()}
        required_columns = ['status_locked', 'status_changed_at', 'status_change_source', 'invoice_type']
        
        for col in required_columns:
            if col in columns:
                print(f"✓ Column 'invoices.{col}' exists")
            else:
                print(f"✗ Column 'invoices.{col}' missing")
                return False
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        traceback.print_exc()
        return False


def test_settings_operations():
    """Test settings CRUD operations"""
    print("\n=== Testing Settings Operations ===")
    try:
        from heo import logic
        
        # Get settings
        settings = logic.get_settings()
        print(f"✓ Retrieved settings: {settings.get('company_name', 'N/A')}")
        
        # Update settings
        test_data = {
            "company_name": "HEO Test Company",
            "company_address": "123 Test Street",
            "company_phone": "+1234567890",
            "company_tax_id": "TAX-123",
            "logo_path": "assets/logo.png",
            "default_currency": "USD",
            "default_language": "English"
        }
        logic.update_settings(test_data)
        print("✓ Settings updated successfully")
        
        # Verify update
        updated = logic.get_settings()
        if updated['company_name'] == test_data['company_name']:
            print("✓ Settings update verified")
        else:
            print("✗ Settings update verification failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Settings operations failed: {e}")
        traceback.print_exc()
        return False


def test_product_operations():
    """Test product CRUD operations"""
    print("\n=== Testing Product Operations ===")
    try:
        from heo import logic
        
        # Create product
        product_data = {
            "name": "Test Product",
            "sku": "TEST-001",
            "unit": "pcs",
            "unit_price": 100.0,
            "quantity_in_stock": 50,
            "description": "Test product description",
            "is_active": True
        }
        product_id = logic.create_product(product_data)
        print(f"✓ Product created with ID: {product_id}")
        
        # Get product
        product = logic.get_product(product_id)
        if product and product['name'] == product_data['name']:
            print("✓ Product retrieved successfully")
        else:
            print("✗ Product retrieval failed")
            return False
        
        # Update product
        product_data['name'] = "Updated Test Product"
        product_data['unit_price'] = 150.0
        logic.update_product(product_id, product_data)
        print("✓ Product updated successfully")
        
        # Verify update
        updated = logic.get_product(product_id)
        if updated['name'] == "Updated Test Product" and updated['unit_price'] == 150.0:
            print("✓ Product update verified")
        else:
            print("✗ Product update verification failed")
            return False
        
        # List products
        products = logic.list_products()
        if len(products) > 0:
            print(f"✓ Listed {len(products)} products")
        
        # Search products
        found = logic.list_products(search="Updated")
        if len(found) > 0:
            print("✓ Product search works")
        
        # Delete product
        logic.delete_product(product_id)
        deleted = logic.get_product(product_id)
        if deleted is None:
            print("✓ Product deleted successfully")
        else:
            print("✗ Product deletion failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Product operations failed: {e}")
        traceback.print_exc()
        return False


def test_client_operations():
    """Test client CRUD operations"""
    print("\n=== Testing Client Operations ===")
    try:
        from heo import logic
        
        # Create client
        client_data = {
            "name": "Test Client",
            "phone": "+1234567890",
            "address": "123 Test Avenue"
        }
        client_id = logic.create_client(client_data)
        print(f"✓ Client created with ID: {client_id}")
        
        # Get client
        client = logic.get_client(client_id)
        if client and client['name'] == client_data['name']:
            print("✓ Client retrieved successfully")
        else:
            print("✗ Client retrieval failed")
            return False
        
        # Update client
        client_data['name'] = "Updated Test Client"
        logic.update_client(client_id, client_data)
        print("✓ Client updated successfully")
        
        # Verify update
        updated = logic.get_client(client_id)
        if updated['name'] == "Updated Test Client":
            print("✓ Client update verified")
        else:
            print("✗ Client update verification failed")
            return False
        
        # List clients
        clients = logic.list_clients()
        if len(clients) > 0:
            print(f"✓ Listed {len(clients)} clients")
        
        # Don't delete - keep for invoice test
        return True, client_id
        
    except Exception as e:
        print(f"✗ Client operations failed: {e}")
        traceback.print_exc()
        return False, None


def test_invoice_operations(client_id):
    """Test invoice CRUD operations"""
    print("\n=== Testing Invoice Operations ===")
    try:
        from heo import logic
        
        # Create invoice
        items = [
            {
                "description": "Test Item 1",
                "unit": "pcs",
                "quantity": 2,
                "unit_price": 100.0
            },
            {
                "description": "Test Item 2",
                "unit": "pcs",
                "quantity": 1,
                "unit_price": 50.0
            }
        ]
        
        invoice_data = {
            "client_id": client_id,
            "client_name": "Test Client",
            "client_phone": "+1234567890",
            "client_address": "123 Test Avenue",
            "items": items,
            "subtotal": 250.0,
            "discount": 0.0,
            "tax": 0.0,
            "total": 250.0,
            "currency": "USD",
            "exchange_rate": 1.0,
            "language": "English",
            "notes": "Test invoice",
            "invoice_type": "Quotation Request"
        }
        
        invoice = logic.create_invoice(**invoice_data)
        print(f"✓ Invoice created: {invoice['invoice_number']}")
        
        # Get invoice
        retrieved = logic.get_invoice(invoice['id'])
        if retrieved and retrieved['invoice_number'] == invoice['invoice_number']:
            print("✓ Invoice retrieved successfully")
        else:
            print("✗ Invoice retrieval failed")
            return False, None
        
        # Get invoice items
        inv_items = logic.invoice_items_from_row(retrieved)
        if len(inv_items) == 2:
            print(f"✓ Invoice items retrieved: {len(inv_items)} items")
        else:
            print("✗ Invoice items retrieval failed")
            return False, None
        
        # List invoices
        invoices = logic.list_invoices()
        if len(invoices) > 0:
            print(f"✓ Listed {len(invoices)} invoices")
        
        # Search invoices
        found = logic.list_invoices(search=invoice['invoice_number'])
        if len(found) > 0:
            print("✓ Invoice search works")
        
        return True, invoice['id']
        
    except Exception as e:
        print(f"✗ Invoice operations failed: {e}")
        traceback.print_exc()
        return False, None


def test_invoice_status_management(invoice_id):
    """Test invoice status management"""
    print("\n=== Testing Invoice Status Management ===")
    try:
        from heo.invoice_service import InvoiceStatusManager, InvoiceStatus
        from heo import logic
        
        # Get invoice
        invoice = logic.get_invoice(invoice_id)
        if invoice['status'] != 'Pending':
            print("✗ Initial status should be Pending")
            return False
        print("✓ Initial status is Pending")
        
        # Update to Paid
        result = InvoiceStatusManager.update_status(
            invoice_id,
            InvoiceStatus.PAID.value,
            source="manual",
            lock_status=True
        )
        
        if not result['success']:
            print(f"✗ Status update failed: {result.get('message')}")
            return False
        print(f"✓ Status updated to Paid: {result['message']}")
        
        # Verify update
        updated = logic.get_invoice(invoice_id)
        if updated['status'] == 'Paid' and updated['status_locked'] == 1:
            print("✓ Status update verified (Paid & locked)")
        else:
            print("✗ Status update verification failed")
            return False
        
        # Try to auto-update locked invoice (should fail)
        result2 = InvoiceStatusManager.update_status(
            invoice_id,
            InvoiceStatus.CANCELLED.value,
            source="automatic",
            lock_status=False
        )
        
        if not result2['success']:
            print("✓ Locked status correctly prevents automatic updates")
        else:
            print("✗ Locked status should prevent automatic updates")
            return False
        
        # Test days until auto-cancel
        days = InvoiceStatusManager.get_days_until_auto_cancel(invoice)
        if days is None:  # Paid invoice shouldn't have auto-cancel
            print("✓ Paid invoices correctly excluded from auto-cancel")
        
        return True
        
    except Exception as e:
        print(f"✗ Invoice status management failed: {e}")
        traceback.print_exc()
        return False


def test_business_day_calculator():
    """Test business day calculations"""
    print("\n=== Testing Business Day Calculator ===")
    try:
        from heo.invoice_service import BusinessDayCalculator
        from datetime import datetime, timedelta
        
        # Test weekend detection
        saturday = datetime(2025, 11, 29)  # Saturday
        sunday = datetime(2025, 11, 30)    # Sunday
        monday = datetime(2025, 12, 1)     # Monday
        
        if BusinessDayCalculator.is_weekend(saturday):
            print("✓ Saturday correctly identified as weekend")
        else:
            print("✗ Saturday should be weekend")
            return False
        
        if BusinessDayCalculator.is_weekend(sunday):
            print("✓ Sunday correctly identified as weekend")
        else:
            print("✗ Sunday should be weekend")
            return False
        
        if not BusinessDayCalculator.is_weekend(monday):
            print("✓ Monday correctly identified as weekday")
        else:
            print("✗ Monday should be weekday")
            return False
        
        # Test adding business days
        start = datetime(2025, 11, 27)  # Thursday
        result = BusinessDayCalculator.add_business_days(start, 3)
        # Thu + 3 business days = Fri, Mon, Tue = Tue (Dec 2)
        expected = datetime(2025, 12, 2)
        if result.date() == expected.date():
            print("✓ Business day addition works correctly")
        else:
            print(f"✗ Business day addition failed: got {result.date()}, expected {expected.date()}")
            return False
        
        # Test counting business days
        count = BusinessDayCalculator.count_business_days(start, result)
        if count == 4:  # Thu, Fri, Mon, Tue = 4 days
            print("✓ Business day counting works correctly")
        else:
            print(f"✗ Business day counting failed: got {count}, expected 4")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Business day calculator failed: {e}")
        traceback.print_exc()
        return False


def test_pdf_generation(invoice_id):
    """Test PDF generation"""
    print("\n=== Testing PDF Generation ===")
    try:
        from heo import logic, pdf
        
        # Get invoice and items
        invoice = logic.get_invoice(invoice_id)
        items = logic.invoice_items_from_row(invoice)
        settings = logic.get_settings()
        
        # Generate PDF
        pdf_bytes = pdf.build_invoice_pdf(invoice, items, settings)
        
        if pdf_bytes and len(pdf_bytes) > 0:
            print(f"✓ PDF generated successfully ({len(pdf_bytes)} bytes)")
            
            # Save test PDF
            test_path = Path("test_invoice.pdf")
            test_path.write_bytes(pdf_bytes)
            print(f"✓ Test PDF saved to: {test_path.absolute()}")
            return True
        else:
            print("✗ PDF generation produced empty result")
            return False
        
    except Exception as e:
        print(f"✗ PDF generation failed: {e}")
        traceback.print_exc()
        return False


def cleanup_test_data(client_id):
    """Clean up test data"""
    print("\n=== Cleaning Up Test Data ===")
    try:
        from heo import logic, db
        
        # Delete test client (will cascade delete invoices)
        if client_id:
            logic.delete_client(client_id)
            print("✓ Test client deleted")
        
        # Clean up test PDF
        test_pdf = Path("test_invoice.pdf")
        if test_pdf.exists():
            test_pdf.unlink()
            print("✓ Test PDF removed")
        
        return True
        
    except Exception as e:
        print(f"⚠ Cleanup warning: {e}")
        return True  # Don't fail on cleanup errors


def main():
    """Run all tests"""
    print("="*60)
    print("HEO SYSTEM COMPREHENSIVE TEST SUITE")
    print("="*60)
    
    results = []
    client_id = None
    invoice_id = None
    
    # Test 1: Database
    results.append(("Database Initialization", test_database_initialization()))
    
    # Test 2: Settings
    results.append(("Settings Operations", test_settings_operations()))
    
    # Test 3: Products
    results.append(("Product Operations", test_product_operations()))
    
    # Test 4: Clients
    client_result = test_client_operations()
    if isinstance(client_result, tuple):
        success, client_id = client_result
        results.append(("Client Operations", success))
    else:
        results.append(("Client Operations", client_result))
    
    # Test 5: Invoices (requires client)
    if client_id:
        invoice_result = test_invoice_operations(client_id)
        if isinstance(invoice_result, tuple):
            success, invoice_id = invoice_result
            results.append(("Invoice Operations", success))
        else:
            results.append(("Invoice Operations", invoice_result))
    
    # Test 6: Status Management (requires invoice)
    if invoice_id:
        results.append(("Invoice Status Management", test_invoice_status_management(invoice_id)))
    
    # Test 7: Business Days
    results.append(("Business Day Calculator", test_business_day_calculator()))
    
    # Test 8: PDF Generation (requires invoice)
    if invoice_id:
        results.append(("PDF Generation", test_pdf_generation(invoice_id)))
    
    # Cleanup
    cleanup_test_data(client_id)
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8} | {test_name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("="*60)
    print(f"Total: {passed + failed} tests | Passed: {passed} | Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! System is ready for release.")
        return 0
    else:
        print(f"\n⚠ {failed} test(s) failed. Please review and fix issues.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
