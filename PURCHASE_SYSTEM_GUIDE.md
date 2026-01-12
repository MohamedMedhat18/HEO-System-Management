# Purchase Management System Guide
## دليل نظام إدارة المشتريات الشامل

---

## 🎯 Overview / نظرة عامة

This comprehensive guide covers the new Purchase Management System, which includes:
- **Purchase Orders Management** - إدارة أوامر الشراء
- **Supplier Management** - إدارة الموردين
- **Stock Reports & Velocity Analysis** - تقارير المخزون وتحليل السرعة
- **WhatsApp Notifications** - إشعارات واتساب تلقائية

---

## 📋 1. Purchase Orders / أوامر الشراء

### Features / المميزات
- ✅ Automatic PO number generation (PO-YYYY-NNNN)
- ✅ Supplier selection from active suppliers
- ✅ Multi-item orders with quantity and cost tracking
- ✅ Automatic profit margin calculation
- ✅ WhatsApp alerts for margins below 25%
- ✅ Status tracking (Pending, Received, Cancelled)
- ✅ Payment tracking (Unpaid, Partial, Paid)
- ✅ Purchase analytics and reporting

### Creating a Purchase Order / إنشاء أمر شراء

1. Navigate to **Purchase Orders** from sidebar
2. Go to **Create Order** tab
3. Fill in order details:
   - **PO Number**: Auto-generated (e.g., PO-2024-0001)
   - **Supplier**: Select from active suppliers
   - **Order Date**: Date of purchase order
   - **Expected Delivery**: Estimated delivery date
   
4. Add items:
   - **Product**: Select from product catalog
   - **Quantity**: Number of units to purchase
   - **Cost Price**: Purchase cost per unit
   - **System automatically calculates profit margin**
   
5. Enter additional costs:
   - **Tax %**: Tax percentage (default 14%)
   - **Shipping Cost**: Delivery/shipping charges
   
6. Add notes (optional)
7. Click **Create Purchase Order**

### Profit Margin Alert / تنبيه هامش الربح

**Important**: If profit margin < 25%, system will:
- ⚠️ Display warning in UI
- 📱 Send WhatsApp notification to configured numbers
- 📊 Log alert for review

**Formula**: `Margin = ((Selling Price - Cost Price) / Cost Price) × 100`

**Example**:
- Product: Surgical Mask
- Cost Price: $10
- Selling Price: $12
- Margin: ((12 - 10) / 10) × 100 = **20%** ⚠️ **Alert!**

### Managing Orders / إدارة الأوامر

**View All Orders**:
- Filter by Status (Pending/Received/Cancelled)
- Filter by Payment (Unpaid/Partial/Paid)
- Search by PO number

**Update Order Status**:
- Click **Mark Received** when order arrives
- Click **Mark Paid** when payment is completed
- System tracks all status changes

**Analytics**:
- Total Orders & Value
- Pending Orders count
- Unpaid Amount
- Top Suppliers by spending

---

## 🏭 2. Supplier Management / إدارة الموردين

### Features / المميزات
- ✅ Complete supplier profiles
- ✅ Contact information management
- ✅ Rating system (0-5 stars)
- ✅ Purchase history tracking
- ✅ Performance metrics
- ✅ Active/Inactive status
- ✅ Country-based filtering

### Adding a Supplier / إضافة مورد

1. Navigate to **Suppliers** page
2. Go to **Add Supplier** tab
3. Fill in supplier details:

**Basic Information**:
- **Supplier Name*** (required): Business name
- **Company Name**: Official company name
- **Contact Person**: Primary contact name
- **Phone Number**: Contact phone

**Business Details**:
- **Email**: Business email
- **Country*** (required): Country of origin
- **Tax ID / VAT Number**: Tax registration
- **Payment Terms**: Net 30/60/90, COD, etc.

**Location & Notes**:
- **Address**: Full business address
- **Notes**: Additional information

4. Click **Add Supplier**

### Supplier Directory / دليل الموردين

**Features**:
- 🔍 Search by name or company
- 🌍 Filter by country
- ✅ Filter by Active/Inactive status

**Supplier Card Shows**:
- 📞 Contact information (phone, email, contact person)
- 🌍 Business info (country, tax ID, payment terms)
- ⭐ Rating (0-5 stars)
- 📦 Number of purchase orders
- 💰 Total spent with supplier

**Actions**:
- **Activate/Deactivate**: Toggle supplier status
- **Update Rating**: Change supplier rating (0-5)
- **View**: See full supplier details

### Supplier Rating System / نظام التقييم

Rate suppliers based on:
- ⭐⭐⭐⭐⭐ (5/5): Excellent - Fast delivery, high quality
- ⭐⭐⭐⭐ (4/5): Very Good - Reliable, minor delays
- ⭐⭐⭐ (3/5): Good - Average performance
- ⭐⭐ (2/5): Fair - Frequent issues
- ⭐ (1/5): Poor - Not recommended

---

## 📊 3. Stock Reports / تقارير المخزون

### Daily Stock Reports / التقارير اليومية

**Automatic Generation**:
- 📅 Reports generated daily at **5:00 PM**
- 🔄 Manual generation available anytime
- 📈 30-day history maintained

**Report Contents**:
1. **Fast Moving Items** 🚀
   - Sold >= 50 units in last 7 days
   - High demand products
   - Restocking priority

2. **Slow Moving Items** 🐢
   - Sold 10-49 units in last 7 days
   - Moderate demand
   - Normal monitoring

3. **Stagnant Items** ⏸️
   - Sold < 10 units in last 7 days
   - Low demand
   - Review pricing/discontinue

**Report Metrics**:
- Fast Moving Items count
- Slow Moving Items count
- Stagnant Items count
- Total Inventory Value

### Product Velocity Analysis / تحليل سرعة الحركة

**Custom Period Analysis**:
1. Select date range (From - To)
2. Click **Analyze Velocity**
3. View categorized products:
   - **Fast Moving**: High turnover rate
   - **Slow Moving**: Moderate turnover
   - **Stagnant**: Low/no movement

**Use Cases**:
- Identify best-selling products
- Detect obsolete inventory
- Optimize stock levels
- Plan marketing campaigns
- Make restocking decisions

### Generate Report Now / توليد تقرير فوري

Click **Generate Report Now** button to create instant report:
- Analyzes last 7 days of sales
- Categorizes all products by velocity
- Saves report to database
- Displays summary metrics

---

## 📱 4. WhatsApp Notifications / إشعارات واتساب

### Features / المميزات
- ✅ Multiple phone number support
- ✅ Automated notifications
- ✅ Notification type filtering
- ✅ Active/Inactive status per number

### Notification Types / أنواع الإشعارات

1. **ALL**: Receive all notifications
2. **LOW_STOCK**: Only low stock alerts
3. **PROFIT_MARGIN**: Only margin warnings (<25%)
4. **DAILY_REPORT**: Only daily reports at 5 PM

### Adding WhatsApp Numbers / إضافة أرقام واتساب

1. Go to **Stock Reports** page
2. Select **Report Settings** tab
3. Scroll to **Add WhatsApp Number**
4. Enter details:
   - **Phone Number**: Without +2 prefix (e.g., 01069146905)
   - **Name**: Contact person name
   - **Notification Type**: Select type
5. Click **Add Number**

**Example Configuration**:
```
Phone: 01069146905
Name: Manager Ahmed
Type: ALL
Status: Active ✅
```

### Managing Numbers / إدارة الأرقام

**View Configured Numbers**:
- 📞 Phone number
- 👤 Contact name
- 🔔 Notification type
- ✅ Active/Inactive status

**Actions**:
- 🗑️ **Delete**: Remove number from list
- Status toggle: Activate/Deactivate notifications

### Notification Triggers / مسببات الإشعارات

**1. Low Stock Alert**:
- Triggered when: Product stock < min_stock_level
- Contains: Product name, current stock, min level
- Sent to: Numbers with LOW_STOCK or ALL type

**2. Profit Margin Warning**:
- Triggered when: Margin < 25% on purchase order
- Contains: Product name, cost, selling price, margin %
- Sent to: Numbers with PROFIT_MARGIN or ALL type

**3. Daily Report**:
- Triggered at: 5:00 PM daily
- Contains: Fast/Slow/Stagnant counts, total value
- Sent to: Numbers with DAILY_REPORT or ALL type

---

## 🔧 5. Best Practices / أفضل الممارسات

### Purchase Orders

1. **Always verify profit margins before confirming**
   - Target: Minimum 25% margin
   - Review alerts carefully
   - Adjust pricing if needed

2. **Update order status promptly**
   - Mark as Received when goods arrive
   - Update payment status when paid
   - Maintains accurate records

3. **Add detailed notes**
   - Special terms
   - Quality issues
   - Delivery problems

### Supplier Management

1. **Keep supplier info updated**
   - Update contact details regularly
   - Verify tax IDs
   - Maintain accurate addresses

2. **Rate suppliers consistently**
   - Update after each order
   - Consider delivery time, quality, service
   - Use ratings for decision-making

3. **Deactivate inactive suppliers**
   - Keep directory clean
   - Focus on active relationships
   - Preserve history

### Stock Reports

1. **Review daily reports**
   - Check fast-moving items for restocking
   - Monitor slow-moving items
   - Plan promotions for stagnant items

2. **Use velocity analysis**
   - Weekly/monthly reviews
   - Identify trends
   - Optimize inventory mix

3. **Act on insights**
   - Increase stock of fast movers
   - Reduce orders for slow movers
   - Liquidate stagnant inventory

### WhatsApp Notifications

1. **Configure multiple contacts**
   - Owner/Manager: ALL notifications
   - Warehouse: LOW_STOCK only
   - Finance: PROFIT_MARGIN only

2. **Test notifications**
   - Verify phone numbers work
   - Check message format
   - Ensure timely delivery

3. **Review notification logs**
   - Track alert frequency
   - Identify patterns
   - Adjust thresholds if needed

---

## 📊 6. Reports & Analytics / التقارير والتحليلات

### Purchase Analytics

**Available Metrics**:
- Total Orders: Lifetime purchase orders
- Total Spent: Cumulative spending
- Average Order Value: Mean PO amount
- Paid Amount: Total payments made
- Outstanding: Unpaid balances

**Top Suppliers Report**:
- Ranked by total spending
- Shows order count per supplier
- Helps identify key relationships
- Use for negotiating better terms

### Stock Velocity Report

**Period Analysis**:
- Custom date range selection
- Product categorization by velocity
- Sales quantity tracking
- Revenue calculation

**Decision Making**:
- Fast movers: Increase inventory
- Slow movers: Reduce orders, promote
- Stagnant: Discount or discontinue

### Daily Shift Reports

**Automatic Generation**:
- Every day at 5:00 PM
- 7-day rolling analysis
- Saved for 30 days
- WhatsApp summary sent

**Report Contents**:
- Product lists by category
- Unit counts sold
- Current stock levels
- Total inventory value

---

## 🚀 7. Advanced Features / المميزات المتقدمة

### Automated Stock Deduction

When purchase order is marked **Received**:
- ✅ Products automatically added to inventory
- ✅ Stock movements logged
- ✅ Last restocked date updated
- ✅ Low stock check performed

### Profit Margin Intelligence

System automatically:
- 📊 Calculates margin on all purchases
- ⚠️ Alerts if margin < 25%
- 📱 Sends WhatsApp notifications
- 📈 Tracks margin trends

### Multi-Currency Support (Future)

Planned features:
- Multiple currency tracking
- Exchange rate management
- Cost conversion
- Financial reporting

---

## ❓ 8. Troubleshooting / حل المشكلات

### WhatsApp Not Sending

**Issue**: Notifications not delivered

**Solutions**:
1. Verify phone number format (without +2)
2. Check number is Active (🟢)
3. Ensure pywhatkit installed: `pip install pywhatkit`
4. Verify internet connection
5. Check WhatsApp Web is logged in

### Purchase Order Not Creating

**Issue**: Error when creating PO

**Solutions**:
1. Verify supplier is selected
2. Ensure at least one item added
3. Check quantities > 0
4. Verify cost prices > 0
5. Review error message

### Report Not Generating

**Issue**: Daily report fails

**Solutions**:
1. Check stock_movements table has data
2. Verify date range is valid
3. Ensure products exist
4. Review database connection
5. Check error logs

### Supplier Dropdown Empty

**Issue**: No suppliers available

**Solutions**:
1. Add suppliers first in Suppliers page
2. Verify suppliers are Active
3. Check database connection
4. Refresh page

---

## 📞 9. Support / الدعم الفني

### Contact Information

For technical support:
- **System Admin**: Check Settings page
- **Database Issues**: Review Activity Logs
- **Feature Requests**: Submit feedback

### Documentation

Additional guides:
- `INVENTORY_SYSTEM_GUIDE.md` - Product management
- `QUICK_START_GUIDE.md` - Getting started
- `DEPLOYMENT_GUIDE.md` - Installation

---

## 🎓 10. Training Scenarios / سيناريوهات تدريبية

### Scenario 1: Complete Purchase Flow

**Goal**: Purchase 100 surgical masks from supplier

**Steps**:
1. Add supplier (if not exists)
2. Create purchase order
3. Select surgical masks
4. Enter quantity: 100
5. Enter cost: $8/unit
6. System shows margin vs selling price $12
7. Margin = 50% ✅ Good!
8. Complete order
9. When delivered: Mark as Received
10. Stock auto-updated to +100 units

### Scenario 2: Low Margin Warning

**Goal**: Handle low profit margin alert

**Steps**:
1. Create purchase order
2. Product cost: $10
3. Selling price: $11
4. Margin: 10% ⚠️ Below 25%!
5. System shows warning
6. WhatsApp sent to manager
7. **Decision Options**:
   - Cancel order
   - Negotiate lower cost
   - Increase selling price
   - Accept for strategic reasons

### Scenario 3: Daily Stock Review

**Goal**: Review and act on daily report

**Steps**:
1. Open Stock Reports at 5 PM
2. Review automatic report
3. **Fast Movers** (>=50 sold):
   - Check stock levels
   - Create purchase orders
   - Ensure continuous supply
4. **Slow Movers** (10-49 sold):
   - Monitor trends
   - Consider promotions
5. **Stagnant** (<10 sold):
   - Plan clearance sales
   - Review pricing
   - Consider discontinuing

### Scenario 4: Supplier Performance Review

**Goal**: Evaluate and rate supplier

**Steps**:
1. Go to Suppliers page
2. Click supplier card
3. Review metrics:
   - Order count: 15 orders
   - Total spent: $50,000
   - Average: $3,333/order
4. Consider factors:
   - Delivery: Always on time ✅
   - Quality: High ✅
   - Price: Competitive ✅
   - Service: Responsive ✅
5. Update rating: 5/5 stars ⭐⭐⭐⭐⭐

---

## 🌟 Conclusion / الخلاصة

This Purchase Management System provides:
- ✅ Complete purchase order workflow
- ✅ Comprehensive supplier management
- ✅ Intelligent stock reporting
- ✅ Automated WhatsApp notifications
- ✅ Profit margin protection
- ✅ Velocity-based insights

**Next Steps**:
1. Add your suppliers
2. Create first purchase order
3. Configure WhatsApp numbers
4. Review daily reports
5. Optimize inventory based on insights

**Happy Managing!** 🎉
