"""
Test WhatsApp notification system
"""
import sys
sys.path.append('.')

from heo import db

print("=" * 60)
print("WhatsApp Notification Test")
print("=" * 60)

# Check database
print("\n1. Checking WhatsApp numbers in database...")
conn = db.get_connection()
cur = conn.cursor()
cur.execute("SELECT name, phone_number, notification_type, is_active FROM whatsapp_numbers")
numbers = cur.fetchall()

if numbers:
    print(f"   ✓ Found {len(numbers)} number(s):")
    for num in numbers:
        print(f"     - {num['name']}: {num['phone_number']}")
        print(f"       Type: {num['notification_type']}, Active: {'Yes' if num['is_active'] else 'No'}")
else:
    print("   ✗ No numbers found in database!")
    conn.close()
    sys.exit(1)

conn.close()

# Test pywhatkit import
print("\n2. Testing pywhatkit library...")
try:
    import pywhatkit as kit
    print("   ✓ pywhatkit is installed")
except ImportError:
    print("   ✗ pywhatkit is NOT installed")
    print("   Run: pip install pywhatkit")
    sys.exit(1)

# Ask user if they want to send test message
print("\n3. Ready to send test message")
print("   This will open WhatsApp Web in your browser.")
print("   Make sure you are logged in to WhatsApp Web!")

response = input("\n   Send test message? (yes/no): ").strip().lower()

if response in ['yes', 'y']:
    print("\n   Sending test message...")
    print("   (Browser will open in 5 seconds...)")
    
    test_message = """🧪 TEST MESSAGE - HEO System

✅ WhatsApp notifications are working!

This is a test message from your HEO Management System.

📱 System: Purchase Orders
🏢 EL HEKMA ENGINEERING OFFICE Co.
📅 2025-11-30"""
    
    try:
        success = db.send_whatsapp_notification(test_message, numbers[0]['phone_number'])
        if success:
            print("\n   ✓ Message sent successfully!")
            print("   Check your WhatsApp to confirm.")
        else:
            print("\n   ✗ Failed to send message")
    except Exception as e:
        print(f"\n   ✗ Error: {e}")
else:
    print("\n   Test cancelled.")

print("\n" + "=" * 60)
print("Test Complete")
print("=" * 60)
