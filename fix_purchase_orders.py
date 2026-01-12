# This file contains the clean purchase_orders function
# Copy this and replace the old one in app.py

def page_purchase_orders(settings: Dict[str, Any]) -> None:
    """نظام المشتريات من المنافسين - Market Purchases Tracking"""
    st.markdown("# 🛒 Purchase Orders - المشتريات من المنافسين")
    st.caption("📝 نظام مستقل لتسجيل مشتريات المنتجات الخارجية من السوق")
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["➕ تسجيل مشترى جديد", "📋 سجل المشتريات", "📊 تقرير أسبوعي"])
    
    with tab1:
        st.markdown("### ➕ تسجيل عملية شراء جديدة")
        st.caption("سجل تفاصيل المنتج المشترى من السوق (المنافسين)")
        
        with st.form("new_purchase_form"):
            # تاريخ الشراء
            col1, col2 = st.columns(2)
            with col1:
                purchase_date = st.date_input("📅 تاريخ الشراء *", value=datetime.now())
            with col2:
                purchase_time = datetime.now().strftime("%H:%M:%S")
                st.text_input("⏰ الوقت", value=purchase_time, disabled=True)
            
            st.markdown("---")
            st.markdown("#### 🏪 معلومات البائع / المنافس")
            
            col1, col2 = st.columns(2)
            with col1:
                seller_name = st.text_input("اسم البائع / المحل *", placeholder="مثال: محمد علي - محل الأجهزة الطبية")
            with col2:
                seller_phone = st.text_input("📞 رقم التليفون", placeholder="01012345678")
            
            seller_address = st.text_area("📍 العنوان", placeholder="العنوان بالتفصيل...")
            
            st.markdown("---")
            st.markdown("#### 📦 تفاصيل المنتج المشترى")
            
            col1, col2 = st.columns(2)
            with col1:
                product_name = st.text_input("اسم المنتج *", placeholder="مثال: جهاز قياس ضغط رقمي")
            with col2:
                quantity = st.number_input("الكمية *", min_value=1.0, value=1.0, step=1.0)
            
            st.markdown("---")
            st.markdown("#### 💰 الأسعار والأرباح")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                purchase_price = st.number_input("💵 سعر الشراء (للوحدة) *", min_value=0.01, value=100.0, step=1.0,
                                                help="السعر الذي اشتريت بيه المنتج من البائع")
            with col2:
                selling_price = st.number_input("💵 سعر البيع (للعميل) *", min_value=0.01, value=150.0, step=1.0,
                                               help="السعر الذي هتبيع بيه للعميل")
            with col3:
                # حساب تلقائي
                if purchase_price > 0:
                    profit = selling_price - purchase_price
                    margin = (profit / purchase_price) * 100
                    total_profit = profit * quantity
                    
                    st.metric("الربح للوحدة", f"${profit:.2f}")
                    st.metric("هامش الربح %", f"{margin:.1f}%")
                    st.metric("الربح الكلي", f"${total_profit:.2f}")
                    
                    # تحذير لو الهامش أقل من 25%
                    if margin < 25:
                        st.error(f"⚠️ تحذير: هامش الربح {margin:.1f}% أقل من 25%!")
                        st.caption("📱 سيتم إرسال إشعار واتساب")
                    elif margin < 35:
                        st.warning(f"⚡ هامش الربح {margin:.1f}% مقبول")
                    else:
                        st.success(f"✅ هامش ربح ممتاز {margin:.1f}%")
            
            st.markdown("---")
            st.markdown("#### 👤 معلومات العميل (اختياري)")
            
            col1, col2 = st.columns(2)
            with col1:
                client_name = st.text_input("اسم العميل", placeholder="اسم العميل الذي طلب المنتج")
            with col2:
                notes = st.text_area("ملاحظات", placeholder="أي ملاحظات إضافية...")
            
            # عرض الملخص النهائي
            st.markdown("---")
            st.markdown("#### 📊 ملخص العملية")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("إجمالي الشراء", f"${purchase_price * quantity:.2f}")
            with col2:
                st.metric("إجمالي البيع", f"${selling_price * quantity:.2f}")
            with col3:
                profit_total = (selling_price - purchase_price) * quantity
                st.metric("صافي الربح", f"${profit_total:.2f}")
            with col4:
                if purchase_price > 0:
                    margin_total = ((selling_price - purchase_price) / purchase_price) * 100
                    st.metric("الهامش %", f"{margin_total:.1f}%")
            
            # Submit button
            submitted = st.form_submit_button("✅ حفظ العملية", use_container_width=True, type="primary")
            
            if submitted:
                if not seller_name or not product_name:
                    st.error("⚠️ يرجى ملء الحقول المطلوبة (اسم البائع واسم المنتج)")
                else:
                    try:
                        conn = db.get_connection()
                        cur = conn.cursor()
                        
                        # Calculate profit
                        profit_amount = (selling_price - purchase_price) * quantity
                        profit_margin = ((selling_price - purchase_price) / purchase_price) * 100 if purchase_price > 0 else 0
                        
                        # Insert into database
                        cur.execute("""
                            INSERT INTO purchase_orders 
                            (purchase_date, seller_name, seller_phone, seller_address,
                             product_name, quantity, purchase_price, selling_price,
                             profit_amount, profit_margin, client_name, notes, created_by)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            purchase_date.isoformat(),
                            seller_name,
                            seller_phone,
                            seller_address,
                            product_name,
                            quantity,
                            purchase_price,
                            selling_price,
                            profit_amount,
                            profit_margin,
                            client_name,
                            notes,
                            st.session_state.user['username']
                        ))
                        
                        conn.commit()
                        conn.close()
                        
                        st.success(f"✅ تم حفظ العملية بنجاح!")
                        st.balloons()
                        
                        # Send WhatsApp if low margin
                        if profit_margin < 25:
                            try:
                                message = f"""⚠️ تنبيه: هامش ربح منخفض

📦 المنتج: {product_name}
🏪 البائع: {seller_name}
💰 هامش الربح: {profit_margin:.1f}%
💵 سعر الشراء: ${purchase_price:.2f}
💵 سعر البيع: ${selling_price:.2f}
📊 صافي الربح: ${profit_amount:.2f}

تم التسجيل بواسطة: {st.session_state.user['username']}
📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
                                
                                # Get active WhatsApp numbers
                                conn = db.get_connection()
                                cur = conn.cursor()
                                cur.execute("""
                                    SELECT phone_number FROM whatsapp_numbers 
                                    WHERE is_active = 1 
                                    AND (notification_type = 'LOW_MARGIN' OR notification_type = 'ALL')
                                """)
                                numbers = cur.fetchall()
                                conn.close()
                                
                                if numbers:
                                    for num in numbers:
                                        db.send_whatsapp_notification(message, num['phone_number'])
                                    st.info("📱 تم إرسال إشعار واتساب للإدارة")
                            except Exception as e:
                                st.warning(f"تعذر إرسال إشعار واتساب: {str(e)}")
                        
                        time.sleep(1)
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ خطأ في حفظ العملية: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
    
    with tab2:
        st.markdown("### 📋 سجل جميع المشتريات")
        st.caption("عرض كل عمليات الشراء من السوق (المنافسين)")
        
        conn = db.get_connection()
        cur = conn.cursor()
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            date_from = st.date_input("من تاريخ", value=datetime.now() - timedelta(days=30), key="date_from_tab2")
        with col2:
            date_to = st.date_input("إلى تاريخ", value=datetime.now(), key="date_to_tab2")
        with col3:
            search_term = st.text_input("🔍 بحث", placeholder="المنتج أو البائع", key="search_tab2")
        
        # Get all purchases
        query = """
            SELECT * FROM purchase_orders 
            WHERE DATE(purchase_date) BETWEEN ? AND ?
        """
        params = [date_from.isoformat(), date_to.isoformat()]
        
        if search_term:
            query += " AND (product_name LIKE ? OR seller_name LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])
        
        query += " ORDER BY created_at DESC"
        
        cur.execute(query, params)
        purchases = cur.fetchall()
        
        # Summary
        if purchases:
            total_purchases = len(purchases)
            total_spent = sum(p['purchase_price'] * p['quantity'] for p in purchases)
            total_revenue = sum(p['selling_price'] * p['quantity'] for p in purchases)
            total_profit = sum(p['profit_amount'] for p in purchases)
            low_margin_count = sum(1 for p in purchases if p['profit_margin'] < 25)
            
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                st.metric("عدد العمليات", total_purchases)
            with col2:
                st.metric("إجمالي الشراء", f"${total_spent:,.2f}")
            with col3:
                st.metric("إجمالي البيع", f"${total_revenue:,.2f}")
            with col4:
                st.metric("صافي الربح", f"${total_profit:,.2f}")
            with col5:
                if low_margin_count > 0:
                    st.metric("⚠️ هامش منخفض", low_margin_count)
                else:
                    st.metric("✅ الحالة", "جيد")
            
            st.markdown("---")
            
            # Display purchases
            for purchase in purchases:
                margin_emoji = "🔴" if purchase['profit_margin'] < 25 else "🟡" if purchase['profit_margin'] < 35 else "🟢"
                
                with st.expander(f"{margin_emoji} #{purchase['id']} - {purchase['product_name']} - ${purchase['profit_amount']:.2f}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown("**📦 المنتج**")
                        st.write(f"الاسم: {purchase['product_name']}")
                        st.write(f"الكمية: {purchase['quantity']}")
                        if purchase['client_name']:
                            st.write(f"👤 العميل: {purchase['client_name']}")
                    
                    with col2:
                        st.markdown("**🏪 البائع**")
                        st.write(f"الاسم: {purchase['seller_name']}")
                        if purchase['seller_phone']:
                            st.write(f"📞 {purchase['seller_phone']}")
                        if purchase['seller_address']:
                            st.write(f"📍 {purchase['seller_address']}")
                    
                    with col3:
                        st.markdown("**💰 المالية**")
                        st.write(f"الشراء: ${purchase['purchase_price']:.2f}")
                        st.write(f"البيع: ${purchase['selling_price']:.2f}")
                        st.write(f"الربح: ${purchase['profit_amount']:.2f}")
                        
                        margin = purchase['profit_margin']
                        if margin < 25:
                            st.error(f"الهامش: {margin:.1f}%")
                        elif margin < 35:
                            st.warning(f"الهامش: {margin:.1f}%")
                        else:
                            st.success(f"الهامش: {margin:.1f}%")
                    
                    st.markdown("---")
                    col_d1, col_d2 = st.columns(2)
                    with col_d1:
                        st.caption(f"📅 تاريخ الشراء: {purchase['purchase_date']}")
                    with col_d2:
                        try:
                            created = datetime.fromisoformat(purchase['created_at'])
                            st.caption(f"⏰ وقت التسجيل: {created.strftime('%Y-%m-%d %H:%M:%S')}")
                        except:
                            pass
                    
                    if purchase['notes']:
                        st.info(f"📝 {purchase['notes']}")
        else:
            st.info("لا توجد عمليات شراء في هذه الفترة")
        
        conn.close()
    
    with tab3:
        st.markdown("### 📊 التقرير الأسبوعي")
        st.caption("تقرير شامل لجميع المشتريات خلال الأسبوع")
        
        conn = db.get_connection()
        cur = conn.cursor()
        
        # Get date range
        col1, col2 = st.columns(2)
        with col1:
            weeks_ago = st.selectbox("الفترة", [1, 2, 3, 4], format_func=lambda x: f"آخر {x} أسبوع")
        with col2:
            if st.button("📊 توليد التقرير", use_container_width=True):
                st.success("تم توليد التقرير!")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(weeks=weeks_ago)
        
        st.info(f"📅 من {start_date.strftime('%Y-%m-%d')} إلى {end_date.strftime('%Y-%m-%d')}")
        
        # Get purchases in range
        cur.execute("""
            SELECT * FROM purchase_orders
            WHERE DATE(purchase_date) BETWEEN ? AND ?
            ORDER BY purchase_date DESC
        """, (start_date.date().isoformat(), end_date.date().isoformat()))
        
        purchases = cur.fetchall()
        
        if purchases:
            # Summary statistics
            total_operations = len(purchases)
            total_spent = sum(p['purchase_price'] * p['quantity'] for p in purchases)
            total_revenue = sum(p['selling_price'] * p['quantity'] for p in purchases)
            total_profit = sum(p['profit_amount'] for p in purchases)
            avg_margin = sum(p['profit_margin'] for p in purchases) / len(purchases)
            
            low_margin_items = [p for p in purchases if p['profit_margin'] < 25]
            good_margin_items = [p for p in purchases if p['profit_margin'] >= 35]
            
            st.markdown("---")
            st.markdown("### 📈 ملخص الأداء")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("عدد العمليات", total_operations)
            with col2:
                st.metric("إجمالي الشراء", f"${total_spent:,.2f}")
            with col3:
                st.metric("إجمالي البيع", f"${total_revenue:,.2f}")
            with col4:
                st.metric("صافي الربح", f"${total_profit:,.2f}", delta=f"{avg_margin:.1f}% متوسط الهامش")
            
            st.markdown("---")
            
            # Profit analysis
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("### 🔴 هامش منخفض (<25%)")
                st.metric("عدد العمليات", len(low_margin_items))
                if low_margin_items:
                    for item in low_margin_items[:5]:
                        st.write(f"• {item['product_name']}: {item['profit_margin']:.1f}%")
            
            with col2:
                medium_margin = [p for p in purchases if 25 <= p['profit_margin'] < 35]
                st.markdown("### 🟡 هامش متوسط (25-35%)")
                st.metric("عدد العمليات", len(medium_margin))
            
            with col3:
                st.markdown("### 🟢 هامش ممتاز (≥35%)")
                st.metric("عدد العمليات", len(good_margin_items))
                if good_margin_items:
                    for item in good_margin_items[:5]:
                        st.write(f"• {item['product_name']}: {item['profit_margin']:.1f}%")
            
            st.markdown("---")
            
            # Top sellers and products
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🏆 أكثر البائعين")
                sellers = {}
                for p in purchases:
                    seller = p['seller_name']
                    if seller not in sellers:
                        sellers[seller] = {'count': 0, 'total': 0}
                    sellers[seller]['count'] += 1
                    sellers[seller]['total'] += p['profit_amount']
                
                sorted_sellers = sorted(sellers.items(), key=lambda x: x[1]['total'], reverse=True)
                for seller, data in sorted_sellers[:5]:
                    st.write(f"• **{seller}**: {data['count']} عملية - ${data['total']:.2f}")
            
            with col2:
                st.markdown("### 📦 أكثر المنتجات")
                products = {}
                for p in purchases:
                    prod = p['product_name']
                    if prod not in products:
                        products[prod] = {'count': 0, 'quantity': 0}
                    products[prod]['count'] += 1
                    products[prod]['quantity'] += p['quantity']
                
                sorted_products = sorted(products.items(), key=lambda x: x[1]['count'], reverse=True)
                for prod, data in sorted_products[:5]:
                    st.write(f"• **{prod}**: {data['count']} مرة - {data['quantity']} وحدة")
            
            st.markdown("---")
            
            # Send weekly report button
            st.markdown("### 📱 إرسال التقرير عبر WhatsApp")
            if st.button("📨 إرسال التقرير الأسبوعي", use_container_width=True):
                try:
                    report_message = f"""📊 التقرير الأسبوعي - المشتريات من السوق

📅 الفترة: {start_date.strftime('%Y-%m-%d')} → {end_date.strftime('%Y-%m-%d')}

📈 الإحصائيات:
├─ عدد العمليات: {total_operations}
├─ إجمالي الشراء: ${total_spent:,.2f}
├─ إجمالي البيع: ${total_revenue:,.2f}
└─ صافي الربح: ${total_profit:,.2f}

💹 تحليل الهامش:
├─ متوسط الهامش: {avg_margin:.1f}%
├─ هامش منخفض (<25%): {len(low_margin_items)} عملية
├─ هامش متوسط (25-35%): {len([p for p in purchases if 25 <= p['profit_margin'] < 35])} عملية
└─ هامش ممتاز (≥35%): {len(good_margin_items)} عملية

🏢 EL HEKMA ENGINEERING OFFICE Co.
📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
                    
                    # Get active numbers for weekly reports
                    cur.execute("""
                        SELECT phone_number, name 
                        FROM whatsapp_numbers 
                        WHERE is_active = 1 
                        AND (notification_type = 'DAILY_REPORT' OR notification_type = 'ALL')
                    """)
                    numbers = cur.fetchall()
                    
                    if numbers:
                        for num in numbers:
                            try:
                                db.send_whatsapp_notification(report_message, num['phone_number'])
                                st.success(f"✅ تم إرسال التقرير إلى {num['name']}")
                            except Exception as e:
                                st.error(f"❌ فشل الإرسال إلى {num['name']}: {str(e)}")
                    else:
                        st.warning("⚠️ لا توجد أرقام واتساب مفعلة. يرجى إضافة أرقام في صفحة Stock Reports")
                    
                except Exception as e:
                    st.error(f"❌ خطأ في إرسال التقرير: {str(e)}")
        
        else:
            st.info("لا توجد عمليات شراء في هذه الفترة")
        
        conn.close()
