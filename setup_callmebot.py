"""
Setup CallMeBot API for WhatsApp notifications
"""
import sqlite3

print("=" * 60)
print("CallMeBot API Setup for WhatsApp Notifications")
print("=" * 60)

print("\n📱 To get your CallMeBot API key:")
print("1. Add this number to your WhatsApp contacts: +34 644 44 45 60")
print("2. Send this message: I allow callmebot to send me messages")
print("3. You will receive your API key")
print("4. Enter your API key below")

print("\n" + "-" * 60)

api_key = input("\nEnter your CallMeBot API key (or press Enter to skip): ").strip()

if api_key:
    # Save to database
    conn = sqlite3.connect('heo.db')
    cur = conn.cursor()
    
    # Check if settings table exists
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            description TEXT
        )
    """)
    
    # Insert or update API key
    cur.execute("""
        INSERT OR REPLACE INTO settings (key, value, description)
        VALUES ('callmebot_api_key', ?, 'CallMeBot API key for WhatsApp notifications')
    """, (api_key,))
    
    conn.commit()
    conn.close()
    
    print("\n✓ API key saved successfully!")
    print("\nNow WhatsApp notifications will be sent directly without opening browser!")
else:
    print("\n⚠️ Skipped. System will use browser method (requires manual click).")

print("\n" + "=" * 60)
print("Setup Complete")
print("=" * 60)
