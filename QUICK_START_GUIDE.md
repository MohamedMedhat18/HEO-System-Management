# Quick Start Guide - HEO System Professional Edition

## Access the System

1. **URL:** http://localhost:8504
2. **Login Credentials:**
   - Username: `admin`
   - Password: `admin123`

---

## New Features Overview

### 1️⃣ Invoice Type Selection
When creating an invoice, you'll now see a dropdown at the top with three options:
- **Quotation Request** (Default) - For price quotes
- **Commercial Invoice** - For completed sales
- **Proforma Invoice** - For advance payment requests

The selected type will automatically appear as the title on the generated PDF.

---

### 2️⃣ Professional UI Theme

**Color Scheme:**
- Primary Blue: #183475
- Accent Blue: #3880fa
- Clean white cards with shadows
- Professional gradient sidebar

**What Changed:**
- ✨ Enhanced sidebar with blue gradient background
- 📊 Beautiful metric cards on dashboard
- 🎨 Modern rounded buttons with hover effects
- 💎 Professional shadows and spacing
- 🔍 Enhanced search bars with icons

---

### 3️⃣ Enhanced Dashboard

The dashboard now features:
- **4 Large Metric Cards:**
  - 📄 Total Invoices
  - 👥 Total Clients  
  - 📦 Products Count
  - 💰 Total Revenue (with green highlight)

Each card has:
- Professional white background
- Colored left border indicator
- Large, readable numbers
- Subtle shadow effects

---

### 4️⃣ Professional Page Headers

All pages now have:
- Large, clear titles with relevant icons
- Horizontal dividers for visual separation
- Search bars with magnifying glass icons
- Consistent professional appearance

**Page Icons:**
- 📊 Dashboard
- 📦 Products Management
- 👥 Clients Management
- 📝 Create Invoice / Quotation
- 📄 Invoices Management
- ⚙️ System Settings

---

### 5️⃣ Standardized Company Information

**Automatic Company Details:**
- Company: EL HEKMA ENGINEERING OFFICE Co.
- Subtitle: For Medical Devices & Supplies AND Professional Engineering Solutions
- Address: 41 Al-Mawardi Street, Al-Qasr Al-Aini, Cairo, Egypt
- Phone: +201026531004 / +201147304880
- Fax: +2027932115
- Email: info@heomed.com
- Website: www.heomed.com

This information appears automatically on all PDFs and can be updated in Settings.

---

## How to Create an Invoice

### Step-by-Step:

1. **Select Document Type**
   - Choose from Quotation Request, Commercial Invoice, or Proforma Invoice

2. **Client Details**
   - Select existing client OR create quick client
   - Edit client information if needed

3. **Add Items**
   - Select product from dropdown OR enter free text
   - Enter quantity and unit price
   - Click "Add Item"

4. **Review Items**
   - Check the items table
   - Remove items if needed using "Remove Item #"

5. **Summary & Totals**
   - View subtotal automatically calculated
   - Add discount if applicable
   - Add tax if applicable
   - See total amount

6. **Additional Details**
   - Currency (default: EGP)
   - Exchange rate (default: 1.0)
   - Language (English/Arabic)
   - Notes (optional)

7. **Assign Agent** (Optional)
   - Select employee from dropdown

8. **Save**
   - Click "Save Invoice" - Saves to database
   - Click "Save & Generate PDF" - Saves AND creates PDF

---

## PDF Output

The generated PDF will include:
- **Header:** Company logo and full contact information
- **Title:** Your selected invoice type (Quotation Request, Commercial Invoice, or Proforma Invoice)
- **Client Information:** Name, phone, address
- **Items Table:** Professional blue-themed table with all items
- **Totals:** Subtotal, discount, tax, and grand total
- **Watermark:** Professional background watermark
- **Borders:** Modern blue borders and styling

---

## Tips & Best Practices

### For Quotations:
- Use "Quotation Request" type
- Add detailed product descriptions
- Include validity period in notes

### For Commercial Invoices:
- Use "Commercial Invoice" type
- Include payment terms in notes
- Verify all prices are final

### For Proforma Invoices:
- Use "Proforma Invoice" type
- Specify advance payment required in notes
- Include shipping/delivery details

---

## Keyboard Shortcuts

While the app is running:
- **Ctrl + R** - Refresh the page
- **Ctrl + Shift + R** - Hard refresh (clears cache)

---

## System Status

✅ **All Systems Operational**

- Database: Connected (heo.db)
- Authentication: Active
- PDF Generation: Working
- UI Theme: Applied
- Invoice Types: 3 options available

---

## Troubleshooting

### If styling doesn't appear:
1. Hard refresh the page (Ctrl + Shift + R)
2. Check browser console for errors
3. Ensure app.py was saved properly

### If invoice type doesn't save:
1. Check database has invoice_type column
2. Verify dropdown selection before saving
3. Check database entry after creating invoice

### If PDF doesn't generate:
1. Verify logo.png exists in assets/
2. Check permissions on assets folder
3. View terminal for error messages

---

## Support Files

- `ENHANCEMENTS_COMPLETED.md` - Full technical documentation
- `ENHANCEMENT_PLAN.md` - Original 20-point roadmap
- `MERGE_SUMMARY.md` - Code merge history

---

## Next Steps (Optional)

Consider adding:
- [ ] Charts and analytics to dashboard
- [ ] Date range filters for invoices
- [ ] Export to Excel functionality
- [ ] Email integration for sending invoices
- [ ] Client portal for viewing invoices

---

**Enjoy your professional HEO System!** 🎉

Last Updated: 2024
Version: 2.0 Professional Edition
