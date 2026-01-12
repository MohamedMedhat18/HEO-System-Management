"""
Test Telegram notification
"""
import sys
sys.path.append('.')

from heo import db

print("=" * 60)
print("🚀 Telegram Notification Test")
print("=" * 60)

test_message = """🧪 TEST - HEO System

✅ Telegram notifications are working!

This is a test message from your HEO Management System.

📱 System: Purchase Orders
🏢 EL HEKMA ENGINEERING OFFICE Co.
📅 2025-11-30

💡 Notifications will now be sent instantly without opening any browser!"""

print("\n📤 Sending test message via Telegram...")

success = db.send_telegram_notification(test_message)

if success:
    print("\n✅ SUCCESS! Check your Telegram app!")
    print("\n🎉 Your system is now configured for:")
    print("   ✓ Instant notifications")
    print("   ✓ No browser required")
    print("   ✓ 100% FREE forever")
else:
    print("\n❌ Failed to send. Please check:")
    print("   1. Bot token is correct")
    print("   2. Chat ID is correct")
    print("   3. You sent /start to your bot")
    print("\n   Run: python setup_telegram.py")

print("\n" + "=" * 60)
