# ⚡ Quick Start Guide - HEO Invoice Management System

## 🚀 Get Started in 5 Minutes!

### Step 1: Install Dependencies (1 minute)
```powershell
cd "c:\Users\TW\HEO System Mangement"
pip install streamlit reportlab arabic-reshaper python-bidi Pillow bcrypt
```

### Step 2: Run the Application (30 seconds)
```powershell
streamlit run streamlit_app/app.py
```

The app will open at: **http://localhost:8501**

### Step 3: Initial Setup (2 minutes)

#### Configure Company Settings
1. Click **⚙️ Settings** in the sidebar
2. Update company information:
   - Company Name
   - Address
   - Phone
   - Tax ID
3. Set default currency (USD, EUR, SAR, etc.)
4. Click **💾 Save**

### Step 4: Add Your First Client (1 minute)
1. Click **👥 Clients** in the sidebar
2. Go to **"➕ Add New Client"** tab
3. Fill in:
   - Client Name (required)
   - Phone (optional)
   - Address (optional)
4. Click **✅ Add Client**

### Step 5: Add Your First Product (1 minute)
1. Click **📦 Products** in the sidebar
2. Go to **"➕ Add New Product"** tab
3. Fill in:
   - Product Name (required)
   - SKU (optional, e.g., PROD-0001)
   - Unit (pcs, kg, etc.)
   - Price (required)
   - Stock Quantity (optional)
4. Click **✅ Add Product**

### Step 6: Create Your First Invoice (2 minutes)
1. Click **📄 Invoices** in the sidebar
2. Go to **"➕ Create New Invoice"** tab
3. Select client from dropdown
4. Add items:
   - Select product
   - Enter quantity
   - Click **➕ Add Item**
5. Set tax/discount (optional)
6. Choose status (Pending/Paid/Draft)
7. Click **✅ Create Invoice**

### Step 7: Generate PDF (1 minute)
1. After creating invoice, click **👁️ View**
2. Click **🔄 Generate PDF**
3. Click **⬇️ Download PDF**
4. Open PDF to verify formatting

---

## 🎯 Essential Features Overview

### Dashboard (🏠)
- **4 gradient stat cards:** Total Invoices, Paid, Pending, Revenue
- **3 white stat cards:** Clients, Products, Cancelled
- **Recent invoices table:** Last 10 invoices with status badges
- **Animated UI:** Smooth transitions and hover effects

### Clients (👥)
- **List view:** All clients with search
- **Add/Edit/Delete:** Full CRUD operations
- **No email field:** Simplified for corporate use
- **Phone validation:** Automatic format checking

### Products (📦)
- **List view:** All products with search
- **Stock tracking:** Visual indicators (🟢 >10, 🟡 1-10, 🔴 0)
- **SKU management:** Optional SKU codes
- **Multiple units:** pcs, kg, liter, meter, box, set

### Invoices (📄)
- **Multi-item invoices:** Add multiple products
- **Auto-calculations:** Subtotal, tax, discount, total
- **Invoice numbering:** Auto-generated INV-YYYYMMDD-XXXX
- **Status tracking:** Pending, Paid, Draft, Cancelled

### Invoice View (👁️)
- **Full details:** All invoice information
- **PDF generation:** ReportLab with Arabic support
- **PDF download:** Direct download button
- **Status updates:** Change invoice status

### Settings (⚙️)
- **Company info:** Name, address, phone, tax ID
- **Currency defaults:** USD, EUR, GBP, SAR, AED, EGP, JPY
- **Logo path:** Configure logo location
- **System stats:** Dashboard overview

---

## 📱 UI Navigation

### Sidebar Menu
```
🏠 Dashboard      → Statistics and recent activity
📄 Invoices       → Create and manage invoices
👥 Clients        → Manage client database
📦 Products       → Manage product catalog
⚙️ Settings       → System configuration
```

### Color Coding
- **Blue (#183475):** Primary brand color, headers
- **Purple (#6C63FF):** Total invoices
- **Green (#00C17C):** Paid invoices, success
- **Orange (#FF6A3D):** Pending invoices, warnings
- **Red (#DC3545):** Cancelled, errors

---

## ⚡ Power User Tips

### Invoice Creation Workflow
1. **Prepare:** Add clients and products first
2. **Create:** Build invoice with multiple items
3. **Review:** Check totals and status
4. **Generate:** Create PDF immediately
5. **Download:** Save PDF for records

### Search & Filter
- **Clients:** Search by name or phone
- **Products:** Search by name or SKU
- **Invoices:** Search by number, filter by status

### Keyboard Shortcuts
- **Tab:** Navigate between form fields
- **Enter:** Submit forms (when focused on button)
- **Ctrl+R:** Refresh page

---

## 🔥 What's New in v1.0

✅ **Complete architectural rebuild**
- Modular structure (streamlit_app/pages/core/)
- Separated concerns for maintainability
- Reusable core modules

✅ **No FastAPI backend**
- Pure Streamlit application
- Simplified deployment
- Reduced dependencies

✅ **Invoice numbering system**
- Format: INV-YYYYMMDD-XXXX
- Auto-increment per day
- Collision-free generation

✅ **PDF with Arabic support**
- ReportLab integration
- Arabic text reshaping
- Bilingual templates

✅ **Removed email from clients**
- Simplified client data
- Corporate-focused design

✅ **Modern responsive UI**
- Gradient animations
- Professional tables
- Status badges

---

## 🛠️ Common Tasks

### Reset Database
```powershell
Remove-Item heo_database.db
streamlit run streamlit_app/app.py
```

### Update Dependencies
```powershell
pip install -r requirements.txt --upgrade
```

### Clear Session State
1. Press **R** in browser
2. Or click **🔄 Refresh** button

### Export Data
Database is SQLite: `heo_database.db`
Use any SQLite browser to export data.

---

## ⚠️ Important Notes

### Fonts Required for PDF
- **Tajawal-Regular.ttf:** For Arabic text
- **Roboto-Regular.ttf:** For English text
- See: `streamlit_app/assets/fonts/README.md`

### Logo Optional
- Add `logo.png` to `streamlit_app/assets/`
- 200x80 pixels recommended
- See: `streamlit_app/assets/README.md`

### Backup Regularly
```powershell
Copy-Item heo_database.db backups/heo_database_$(Get-Date -Format 'yyyyMMdd').db
```

---

## 📞 Need Help?

1. **Check Guides:**
   - `DEPLOYMENT_GUIDE.md` - Complete deployment instructions
   - `streamlit_app/assets/README.md` - Asset setup
   - `streamlit_app/assets/fonts/README.md` - Font installation

2. **Test Features:**
   - Add test client
   - Add test product
   - Create test invoice
   - Generate test PDF

3. **Verify Installation:**
   ```powershell
   pip list | Select-String "streamlit|reportlab|arabic"
   ```

---

## 🎉 You're Ready!

Your HEO Invoice Management System is now running and ready for use!

**Enjoy your modern, professional invoice management system! 🚀📄**
