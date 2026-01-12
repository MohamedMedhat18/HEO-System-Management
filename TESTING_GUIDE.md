# Testing Guide for Refactored Code

## Quick Test Plan

### 1. Verify the Refactored Code Works

```bash
# From PowerShell in your project directory
& "C:/Users/TW/HEO System Mangement/.venv/Scripts/Activate.ps1"
streamlit run app_refactored.py
```

Expected: Application loads without errors

---

### 2. Test All Features

#### Authentication ✓
- [ ] Login with admin/admin123
- [ ] Logout
- [ ] Invalid credentials show error
- [ ] Non-admin cannot access Settings

#### Dashboard ✓
- [ ] All metrics display correctly
- [ ] Recent invoices table shows data
- [ ] Professional styling applied

#### Products Management ✓
- [ ] Search products works
- [ ] Create new product
- [ ] Edit existing product
- [ ] Delete product
- [ ] Data table displays correctly

#### Clients Management ✓
- [ ] Search clients works
- [ ] Create new client
- [ ] Edit existing client
- [ ] Delete client
- [ ] Data table displays correctly

#### Create Invoice ✓
- [ ] Invoice type dropdown has 3 options
- [ ] Select existing client
- [ ] Create quick client
- [ ] Add items from products
- [ ] Add free text items
- [ ] Remove items
- [ ] Calculate totals correctly
- [ ] Assign agent
- [ ] Save invoice
- [ ] Save & generate PDF

#### Invoices List ✓
- [ ] Search invoices works
- [ ] View invoice details
- [ ] Invoice type displays
- [ ] Regenerate PDF works
- [ ] Data table displays correctly

#### Settings ✓
- [ ] Only accessible to admin
- [ ] Update company information
- [ ] Upload logo
- [ ] Manage employees
- [ ] Delete employees

---

### 3. Code Quality Checks

#### Type Hints ✓
```bash
# Install mypy if not already installed
pip install mypy

# Run type checker
mypy app_refactored.py --ignore-missing-imports
```

Expected: No critical type errors

#### Code Style ✓
```bash
# Install flake8 if not already installed
pip install flake8

# Run style checker
flake8 app_refactored.py --max-line-length=100 --ignore=E501,W503
```

Expected: Minimal style warnings

#### Documentation ✓
Check that every public method has:
- Docstring with description
- Args documentation
- Returns documentation
- Type hints

---

### 4. Performance Tests

#### Database Operations
- [ ] Invoice creation < 1 second
- [ ] Product list load < 500ms
- [ ] Search operations < 500ms

#### PDF Generation
- [ ] PDF generation < 3 seconds
- [ ] Download works without errors

---

### 5. Error Handling Tests

#### Invalid Input
- [ ] Empty client name shows error
- [ ] No items shows error
- [ ] Negative prices handled
- [ ] Zero quantity handled

#### File Operations
- [ ] Logo upload with wrong format
- [ ] Logo upload permission denied
- [ ] Missing logo file handled

#### Database Errors
- [ ] Duplicate product SKU
- [ ] Invalid foreign keys
- [ ] Connection errors

---

### 6. Security Tests

#### Authentication
- [ ] Passwords hashed (not plain text)
- [ ] Invalid login attempts blocked
- [ ] Session management secure

#### Authorization
- [ ] Settings page admin-only
- [ ] Employee management admin-only

#### Input Sanitization
- [ ] SQL injection prevented (parameterized queries)
- [ ] XSS prevention in text fields

---

### 7. Comparison Test

Run both versions side-by-side:

**Terminal 1 - Original:**
```bash
streamlit run app.py --server.port 8501
```

**Terminal 2 - Refactored:**
```bash
streamlit run app_refactored.py --server.port 8502
```

Compare:
- [ ] Same functionality
- [ ] Same data access
- [ ] Same PDF output
- [ ] Better code organization
- [ ] Better error messages
- [ ] Better logging

---

### 8. Migration Checklist

Before replacing app.py:

- [ ] All tests passed
- [ ] No errors in logs
- [ ] PDF generation works
- [ ] All pages accessible
- [ ] Database compatible
- [ ] No data loss

Execute migration:

```bash
# Backup
Copy-Item app.py -Destination app_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').py

# Replace
Copy-Item app_refactored.py -Destination app.py -Force

# Restart
streamlit run app.py
```

---

### 9. Unit Tests (Optional)

Create `test_app.py`:

```python
import pytest
from app_refactored import (
    AuthenticationManager,
    InvoiceManager,
    SessionManager,
    UserRole,
    InvoiceStatus
)

class TestAuthentication:
    def test_hash_password(self):
        hashed = AuthenticationManager.hash_password("testpass")
        assert len(hashed) > 0
        assert hashed != "testpass"
    
    def test_verify_password(self):
        plain = "testpass"
        hashed = AuthenticationManager.hash_password(plain)
        assert AuthenticationManager.verify_password(plain, hashed)
        assert not AuthenticationManager.verify_password("wrongpass", hashed)

class TestInvoiceValidation:
    def test_valid_invoice(self):
        is_valid, error = InvoiceManager.validate_invoice_data(
            "Client Name",
            [{"description": "Item", "quantity": 1, "unit_price": 10}]
        )
        assert is_valid
        assert error is None
    
    def test_empty_client_name(self):
        is_valid, error = InvoiceManager.validate_invoice_data(
            "",
            [{"description": "Item", "quantity": 1, "unit_price": 10}]
        )
        assert not is_valid
        assert "Client name" in error
    
    def test_no_items(self):
        is_valid, error = InvoiceManager.validate_invoice_data(
            "Client Name",
            []
        )
        assert not is_valid
        assert "at least one item" in error.lower()
    
    def test_zero_quantity(self):
        is_valid, error = InvoiceManager.validate_invoice_data(
            "Client Name",
            [{"description": "Item", "quantity": 0, "unit_price": 10}]
        )
        assert not is_valid
        assert "quantity" in error.lower()

class TestEnums:
    def test_user_role_enum(self):
        assert UserRole.ADMIN.value == "admin"
        assert UserRole.AGENT.value == "agent"
    
    def test_invoice_status_enum(self):
        assert InvoiceStatus.PENDING.value == "Pending"
        assert InvoiceStatus.PAID.value == "Paid"
        assert InvoiceStatus.CANCELLED.value == "Cancelled"
```

Run tests:
```bash
pip install pytest
pytest test_app.py -v
```

---

### 10. Logging Verification

Check logs are working:

1. Start app with logging enabled
2. Perform actions (login, create invoice, etc.)
3. Check console for log messages

Expected log format:
```
2024-11-15 10:30:45,123 - __main__ - INFO - User logged in: admin
2024-11-15 10:31:20,456 - __main__ - INFO - Created employee: John Doe (ID: 5)
2024-11-15 10:32:15,789 - __main__ - INFO - Auto-cancelled 2 pending invoices
```

---

### 11. Integration Test Scenarios

#### Scenario 1: New User Workflow
1. Login as admin
2. Create 3 products
3. Create 2 clients
4. Create employee
5. Create quotation with 2 items
6. Generate PDF
7. Verify all data saved

#### Scenario 2: Edit Workflow
1. Edit product price
2. Edit client address
3. View invoice
4. Regenerate PDF
5. Verify changes reflected

#### Scenario 3: Deletion Workflow
1. Delete product (not in use)
2. Delete client (not in use)
3. Delete employee
4. Verify cascading handled

---

### 12. Browser Compatibility

Test on:
- [ ] Chrome/Edge (Primary)
- [ ] Firefox
- [ ] Safari (if Mac available)

---

### 13. Performance Profiling (Advanced)

```python
# Add to app_refactored.py for profiling
import cProfile
import pstats

def profile_function():
    profiler = cProfile.Profile()
    profiler.enable()
    
    # Run your function
    result = your_function()
    
    profiler.disable()
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative')
    stats.print_stats(20)
    
    return result
```

---

### 14. Final Checklist

Production Readiness:

- [ ] All features work
- [ ] No console errors
- [ ] Professional UI applied
- [ ] Logging configured
- [ ] Error handling comprehensive
- [ ] Code documented
- [ ] Type hints complete
- [ ] Performance acceptable
- [ ] Security validated
- [ ] Backup created

---

## Troubleshooting

### Issue: Import errors
**Solution**: Ensure all dependencies installed
```bash
pip install -r requirements.txt
```

### Issue: Type errors with mypy
**Solution**: Add ignore comments or fix types
```python
# type: ignore
```

### Issue: Streamlit version issues
**Solution**: Upgrade Streamlit
```bash
pip install --upgrade streamlit
```

### Issue: Database locked
**Solution**: Close other connections
```bash
# Close all terminals running app
# Delete heo.db-journal if exists
```

---

## Success Criteria

✅ **Refactoring is successful if:**

1. All original features work
2. No data loss
3. Code is more readable
4. Better error messages
5. Comprehensive logging
6. Complete documentation
7. Type hints everywhere
8. Professional structure
9. Easy to maintain
10. Ready for production

---

## Next Steps After Successful Test

1. **Replace original**:
   ```bash
   Copy-Item app_refactored.py -Destination app.py -Force
   ```

2. **Update documentation**:
   - README.md with new architecture
   - API documentation if needed

3. **Set up CI/CD** (optional):
   - Automated testing
   - Code quality checks
   - Deployment pipeline

4. **Monitor in production**:
   - Check logs regularly
   - Monitor performance
   - Gather user feedback

---

*Happy Testing! 🚀*
