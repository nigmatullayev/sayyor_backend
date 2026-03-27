"""
Telegram Bot - Oddiy Test
==========================

HTTP API orqali bot'ni test qilish
"""

import asyncio
import aiohttp
import os

# Bot token (env'dan oling)
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}" if BOT_TOKEN else ""


async def get_bot_info():
    """Bot haqida ma'lumot"""
    if not BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN sozlanmagan")
        return False
    try:
        async with aiohttp.ClientSession() as session:
            url = f"{TELEGRAM_API}/getMe"
            
            async with session.get(url) as response:
                data = await response.json()
                
                if data.get("ok"):
                    result = data["result"]
                    print("✅ Bot ishlayapti!\n")
                    print(f"   Bot username: @{result.get('username')}")
                    print(f"   Bot ID: {result.get('id')}")
                    print(f"   Bot nomi: {result.get('first_name')}")
                    print(f"\n📱 Bot linki: https://t.me/{result.get('username')}")
                    return True
                else:
                    print(f"❌ Xato: {data.get('description')}")
                    return False
    
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False


async def send_test_otp(chat_id: int):
    """Test OTP yuborish"""
    if not BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN sozlanmagan")
        return False
    message = """
🔐 <b>Xizmat Bozori - Kirish Kodi</b>

Sizning OTP kodingiz: <code>123456</code>

⏰ Kod 5 daqiqa davomida amal qiladi
⚠️ Hech kimga bermang!

<i>Bu test xabar</i>
    """
    
    try:
        async with aiohttp.ClientSession() as session:
            url = f"{TELEGRAM_API}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            
            async with session.post(url, json=payload) as response:
                data = await response.json()
                
                if data.get("ok"):
                    print(f"✅ Test OTP yuborildi! (Chat ID: {chat_id})")
                    return True
                else:
                    print(f"❌ Xato: {data.get('description')}")
                    return False
    
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False


async def main():
    print("🤖 Telegram Bot Test\n")
    print("=" * 50)
    
    # Bot ma'lumotlari
    print("\n1️⃣  Bot ma'lumotlarini tekshirish...")
    success = await get_bot_info()
    
    if success:
        print("\n" + "=" * 50)
        print("\n2️⃣  Test OTP yuborish")
        print("\nTest OTP yuborish uchun:")
        print("1. Telegram'da botni toping va /start bosing")
        print("2. Chat ID'ngizni oling (/myid yoki @userinfobot)")
        print("3. Chat ID'ni kiriting:\n")
        
        try:
            chat_id = input("Chat ID: ").strip()
            if chat_id:
                chat_id = int(chat_id)
                await send_test_otp(chat_id)
        except ValueError:
            print("❌ Noto'g'ri Chat ID")
        except KeyboardInterrupt:
            print("\n\n⏹️  To'xtatildi")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⏹️  Test to'xtatildi")
