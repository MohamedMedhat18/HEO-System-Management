# 🚀 Quick Reference Card - Purchase Management System
## بطاقة مرجعية سريعة - نظام إدارة المشتريات

---

## 📋 Purchase Orders / أوامر الشراء

### Create New Order / إنشاء أمر جديد
```
1. Purchase Orders → Create Order Tab
2. Select Supplier
3. Choose Product(s)
4. Enter Quantity & Cost Price
5. Check Margin (Target: ≥25%)
6. Add Tax & Shipping
7. Create Order
```

**⚠️ Alert**: Margin <25% → WhatsApp notification sent!

### Manage Orders / إدارة الأوامر
```
✅ Mark Received  - When goods arrive
💰 Mark Paid      - When payment made
🔍 Filter         - Status/Payment/PO#
📊 Analytics      - View spending reports
```

---

## 🏭 Suppliers / الموردين

### Add Supplier / إضافة مورد
```
1. Suppliers → Add Supplier Tab
2. Fill Name* & Country*
3. Add Contact Details
4. Set Payment Terms
5. Add Supplier
```

### Rate Supplier / تقييم مورد
```
⭐⭐⭐⭐⭐ (5) - Excellent
⭐⭐⭐⭐   (4) - Very Good
⭐⭐⭐     (3) - Good
⭐⭐       (2) - Fair
⭐         (1) - Poor
```

---

## 📊 Stock Reports / تقارير المخزون

### Daily Report / التقرير اليومي
```
🕔 Auto-generated: 5:00 PM daily
🔄 Manual: Click "Generate Report Now"

Categories:
🚀 Fast Moving   - ≥50 sold (7 days)
🐢 Slow Moving   - 10-49 sold
⏸️  Stagnant     - <10 sold
```

### Velocity Analysis / تحليل السرعة
```
1. Stock Reports → Product Velocity
2. Select Date Range
3. Analyze Velocity
4. Review Categories
5. Take Action
```

---

## 📱 WhatsApp Setup / إعداد واتساب

### Add Number / إضافة رقم
```
1. Stock Reports → Report Settings
2. Enter Phone (without +2)
   Example: 01069146905
3. Enter Name
4. Select Type:
   • ALL           - All notifications
   • LOW_STOCK     - Stock alerts only
   • PROFIT_MARGIN - Margin warnings only
   • DAILY_REPORT  - Daily reports only
5. Add Number
```

### Notification Types / أنواع الإشعارات
```
📦 Low Stock      - Stock < Min Level
💰 Profit Margin  - Margin < 25%
📅 Daily Report   - 5 PM summary
```

---

## 🎯 Key Metrics / المؤشرات الرئيسية

### Purchase Orders
```
📊 Total Orders       - All time count
💵 Total Spent        - Cumulative spending
📈 Average Order      - Mean PO value
⏳ Pending Orders     - Not received
💳 Outstanding        - Unpaid amount
```

### Suppliers
```
🏢 Total Suppliers    - All suppliers
✅ Active Suppliers   - Currently active
⭐ Average Rating     - Mean supplier rating
🔝 Top Suppliers      - By spending
```

### Stock Reports
```
🚀 Fast Moving        - High demand items
🐢 Slow Moving        - Moderate demand
⏸️  Stagnant          - Low/no movement
💰 Total Value        - Inventory worth
```

---

## ⚡ Quick Actions / إجراءات سريعة

### Purchase Order Workflow
```
Create → Review → Confirm → Receive → Pay
   ↓        ↓         ↓         ↓       ↓
  PO#   Check    Alert if  Mark ✅  Mark 💰
       Margin   Margin<25%
```

### Supplier Management
```
Add → Use → Rate → Review → Update
 ↓     ↓     ↓      ↓        ↓
New   PO   ⭐1-5  Stats   Rating
```

### Stock Analysis
```
Generate → Review → Categorize → Act
    ↓         ↓          ↓         ↓
  Report   Fast/     Identify  Restock/
          Slow/      Issues    Promote
          Stagnant
```

---

## 🔔 Alert Levels / مستويات التنبيه

### Profit Margin
```
✅ ≥40%  - Excellent margin
✅ 25-39% - Good margin
⚠️ <25%   - WARNING! WhatsApp sent
❌ <10%   - Critical! Review required
```

### Stock Velocity
```
🚀 ≥50 sold   - Fast moving → Restock
🐢 10-49 sold - Slow moving → Monitor
⏸️ <10 sold   - Stagnant → Promote/Discount
```

### Inventory Health
```
🟢 Optimal  - Fast movers in stock
🟡 Warning  - Slow movers accumulating
🔴 Critical - Too many stagnant items
```

---

## 📞 Support Contacts / جهات الاتصال

### System Issues
```
👤 Admin User: Check Settings page
📋 Activity Logs: View system logs
🔧 Database: Review error messages
```

### Training Resources
```
📖 PURCHASE_SYSTEM_GUIDE.md     - Full guide
📋 PURCHASE_IMPLEMENTATION_SUMMARY.md - Technical
📝 INVENTORY_SYSTEM_GUIDE.md   - Products guide
```

---

## 🎓 Best Practices / أفضل الممارسات

### Daily Tasks ✅
```
□ Review overnight orders
□ Check daily report (5 PM)
□ Update received orders
□ Record payments
□ Monitor WhatsApp alerts
```

### Weekly Tasks 🗓️
```
□ Review supplier performance
□ Analyze slow movers
□ Plan restocking (fast movers)
□ Update supplier ratings
□ Check outstanding payments
```

### Monthly Tasks 📅
```
□ Velocity analysis (full month)
□ Supplier performance review
□ Profit margin trends
□ Inventory optimization
□ Clearance planning (stagnant)
```

---

## 💡 Pro Tips / نصائ احترافية

### Purchase Orders
```
✓ Always check margin before confirming
✓ Add detailed notes for reference
✓ Update status promptly
✓ Track delivery times per supplier
✓ Negotiate better terms with top suppliers
```

### Suppliers
```
✓ Keep contact info current
✓ Rate after each order
✓ Document quality issues
✓ Build relationships with top performers
✓ Have backup suppliers (redundancy)
```

### Stock Management
```
✓ Act on velocity insights quickly
✓ Promote slow movers early
✓ Liquidate stagnant items
✓ Maintain safety stock (fast movers)
✓ Review min stock levels regularly
```

### WhatsApp Notifications
```
✓ Configure multiple contacts
✓ Use type filtering effectively
✓ Test notifications regularly
✓ Respond to margin alerts quickly
✓ Review daily reports consistently
```

---

## 🚨 Troubleshooting Quick Fixes

### Can't Create PO
```
→ Check: Supplier selected?
→ Check: Items added?
→ Check: Quantities > 0?
→ Check: Costs entered?
```

### No Suppliers in Dropdown
```
→ Go to Suppliers page
→ Add supplier first
→ Ensure status = Active ✅
→ Refresh page
```

### Report Empty
```
→ Check: Sales data exists?
→ Check: Date range valid?
→ Check: Products in database?
→ Try manual generation
```

### WhatsApp Not Sending
```
→ Check: Number format (no +2)
→ Check: Status = Active ✅
→ Check: Internet connection
→ Check: WhatsApp Web logged in
```

---

## 🎯 Success Metrics / مقاييس النجاح

### Target Goals
```
✅ Profit Margin:     ≥25% minimum, 35%+ ideal
✅ Fast Moving:       60%+ of inventory
✅ Slow Moving:       30% of inventory
✅ Stagnant:          <10% of inventory
✅ Supplier Rating:   4+ stars average
✅ Order Accuracy:    95%+ correct deliveries
✅ Payment Terms:     Net 30-60 days optimal
```

---

## 🌟 Remember / تذكر

```
📊 Data-Driven Decisions
   Use reports to guide purchasing

💰 Margin Protection
   Never compromise profit for volume

🤝 Supplier Relations
   Good partners = better terms

📈 Continuous Optimization
   Review, adjust, improve

🔔 Stay Alert
   Monitor WhatsApp notifications
```

---

## 🎉 Quick Start Checklist

```
Day 1: Setup
□ Add 3-5 key suppliers
□ Configure WhatsApp numbers
□ Create first purchase order
□ Test margin calculation

Day 2-3: Operations
□ Receive and record deliveries
□ Update payment status
□ Generate first daily report
□ Rate suppliers

Week 1: Optimization
□ Review velocity reports
□ Identify fast/slow movers
□ Adjust min stock levels
□ Plan restocking

Ongoing: Excellence
□ Monitor margins daily
□ Optimize supplier mix
□ Act on velocity insights
□ Maintain accurate records
```

---

**System URL**: http://localhost:9011  
**Default Login**: admin / admin123

**🌟 Professional. Intelligent. Efficient. 🌟**

---

*Need help? Check PURCHASE_SYSTEM_GUIDE.md for detailed instructions*
