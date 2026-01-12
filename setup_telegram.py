"""
Setup Telegram Bot for FREE instant notifications (NO BROWSER NEEDED!)
"""
import sqlite3

print("=" * 60)
print("🚀 Telegram Bot Setup - 100% FREE Instant Notifications")
print("=" * 60)

print("\n📱 Steps to setup Telegram Bot:")
print("\n1️⃣ Open Telegram app")
print("2️⃣ Search for: @BotFather")
print("3️⃣ Send: /newbot")
print("4️⃣ Choose a name (e.g., HEO Notifications)")
print("5️⃣ Choose a username (e.g., heo_notifications_bot)")
print("6️⃣ BotFather will give you a TOKEN")
print("\n7️⃣ Start your bot by clicking the link BotFather sends")
print("8️⃣ Send any message to your bot (e.g., /start)")
print("\n9️⃣ Get your Chat ID:")
print("   - Go to: https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates")
print("   - Find 'chat':{'id': YOUR_CHAT_ID}")

print("\n" + "-" * 60)

token = input("\n📝 Enter your Bot TOKEN (from BotFather): ").strip()

if not token:
    print("\n⚠️ Setup cancelled. Using WhatsApp instead.")
    exit()

chat_id = input("📝 Enter your Chat ID (from getUpdates): ").strip()

if not chat_id:
    print("\n⚠️ Setup cancelled. Using WhatsApp instead.")
    exit()

# Save to database
conn = sqlite3.connect('heo.db')
cur = conn.cursor()

# Create settings table if not exists
cur.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT,
        description TEXT
    )
""")

# Save Telegram credentials
cur.execute("""
    INSERT OR REPLACE INTO settings (key, value, description)
    VALUES ('telegram_bot_token', ?, 'Telegram bot token for notifications')
""", (token,))

cur.execute("""
    INSERT OR REPLACE INTO settings (key, value, description)
    VALUES ('telegram_chat_id', ?, 'Telegram chat ID for notifications')
""", (chat_id,))

conn.commit()
conn.close()

print("\n✅ Telegram setup complete!")
print("\n🎉 Benefits:")
print("   ✓ 100% FREE forever")
print("   ✓ Instant delivery (no delays)")
print("   ✓ No browser needed")
print("   ✓ Works even when computer is locked")
print("   ✓ Reliable and fast")

print("\n📱 Test your setup:")
print("   python test_telegram.py")

print("\n" + "=" * 60)
