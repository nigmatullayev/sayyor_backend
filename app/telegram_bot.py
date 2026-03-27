"""
Telegram Bot Service - OTP Yuborish
====================================

Bu modul Telegram bot orqali OTP kodlarini yuboradi
SMS o'rniga Telegram ishlatiladi

HTTP API ishlatiladi (python-telegram-bot o'rniga)
"""

import asyncio
import aiohttp
from app.config import settings

# Telegram Bot API URL (token bo'lsa)
TELEGRAM_API = (
    f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"
    if settings.TELEGRAM_BOT_TOKEN
    else ""
)


async def send_telegram_message(chat_id: int, text: str) -> dict:
    """
    Telegram'ga xabar yuborish (HTTP API orqali)
    
    Args:
        chat_id: Telegram chat ID
        text: Yuborish uchun matn
    
    Returns:
        dict: {"success": bool, "message": str}
    """
    if not settings.TELEGRAM_BOT_TOKEN:
        return {
            "success": False,
            "message": "TELEGRAM_BOT_TOKEN sozlanmagan"
        }
    try:
        async with aiohttp.ClientSession() as session:
            url = f"{TELEGRAM_API}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML"
            }
            
            async with session.post(url, json=payload) as response:
                data = await response.json()
                
                if data.get("ok"):
                    return {
                        "success": True,
                        "message": "Xabar yuborildi"
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Telegram xato: {data.get('description', 'Unknown')}"
                    }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Xato: {str(e)}"
        }


async def send_otp_telegram(phone: str, otp_code: str) -> dict:
    """
    Telegram orqali OTP kod yuborish
    
    DEMO MODE: Hozircha faqat console'ga chiqaramiz
    Real implementation uchun telegram_id kerak
    
    Args:
        phone: Telefon raqami (masalan: +998901234567)
        otp_code: 6 raqamli OTP kod
    
    Returns:
        dict: {"success": bool, "message": str}
    """
    message = f"""
🔐 <b>Xizmat Bozori - Kirish Kodi</b>

Sizning OTP kodingiz: <code>{otp_code}</code>

⏰ Kod 5 daqiqa davomida amal qiladi
⚠️ Hech kimga bermang!

Agar bu siz bo'lmasangiz, e'tibor bermang.
    """
    
    print(f"📱 Telegram: {phone} uchun OTP: {otp_code}")
    print(f"📨 Yuborilgan xabar:\n{message}")
    
    return {
        "success": True,
        "message": "OTP kod Telegram'ga yuborildi",
        "note": "DEMO MODE: Console'ga chiqarildi. Real mode uchun telegram_id kerak."
    }


async def send_otp_to_chat_id(chat_id: int, otp_code: str) -> dict:
    """
    To'g'ridan-to'g'ri telegram chat_id ga OTP yuborish
    
    Bu funksiya foydalanuvchi allaqachon bot'ga /start yuborganda ishlatiladi
    
    Args:
        chat_id: Telegram chat ID (raqam)
        otp_code: 6 raqamli OTP kod
    
    Returns:
        dict: {"success": bool, "message": str}
    """
    message = f"""
🔐 <b>Xizmat Bozori - Kirish Kodi</b>

Sizning OTP kodingiz: <code>{otp_code}</code>

⏰ Kod 5 daqiqa davomida amal qiladi
⚠️ Hech kimga bermang!

Agar bu siz bo'lmasangiz, e'tibor bermang.
    """
    
    result = await send_telegram_message(chat_id, message)
    
    if result["success"]:
        print(f"✅ Telegram'ga yuborildi: Chat ID {chat_id}")
    else:
        print(f"❌ Telegram xato: {result['message']}")
    
    return result


def send_otp_sync(phone: str, otp_code: str) -> dict:
    """
    Sinxron wrapper - FastAPI route'lardan chaqirish uchun
    
    Args:
        phone: Telefon raqami
        otp_code: OTP kod
    
    Returns:
        dict: Natija
    """
    try:
        # Yangi event loop yaratish (agar yo'q bo'lsa)
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        # Async funksiyani sinxron chaqirish
        result = loop.run_until_complete(send_otp_telegram(phone, otp_code))
        return result
        
    except Exception as e:
        print(f"❌ Xato: {e}")
        return {
            "success": False,
            "message": str(e)
        }


async def get_bot_info() -> dict:
    """
    Bot haqida ma'lumot olish
    
    Returns:
        dict: Bot ma'lumotlari
    """
    if not settings.TELEGRAM_BOT_TOKEN:
        return {
            "success": False,
            "message": "TELEGRAM_BOT_TOKEN sozlanmagan"
        }
    try:
        async with aiohttp.ClientSession() as session:
            url = f"{TELEGRAM_API}/getMe"
            
            async with session.get(url) as response:
                data = await response.json()
                
                if data.get("ok"):
                    result = data["result"]
                    return {
                        "success": True,
                        "bot_username": result.get("username"),
                        "bot_id": result.get("id"),
                        "bot_name": result.get("first_name")
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Xato: {data.get('description', 'Unknown')}"
                    }
    
    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


# Test funksiyasi
if __name__ == "__main__":
    print("🤖 Telegram Bot Test\n")
    
    # Test 1: OTP yuborish
    print("1. OTP yuborish testi:")
    result = send_otp_sync("+998901234567", "123456")
    print(f"   Natija: {result}\n")
    
    # Test 2: Bot ma'lumotlari
    print("2. Bot ma'lumotlari:")
    async def test_bot():
        info = await get_bot_info()
        if info["success"]:
            print(f"   ✅ Bot nomi: @{info['bot_username']}")
            print(f"   Bot ID: {info['bot_id']}")
            print(f"   Ism: {info['bot_name']}")
            print("\n📝 Bot'ga o'tish:")
            print(f"   https://t.me/{info['bot_username']}")
            return True
        else:
            print(f"   ❌ Xato: {info['message']}")
            return False
    
    try:
        loop = asyncio.get_event_loop()
        success = loop.run_until_complete(test_bot())
        
        if success:
            print("\n✅ Bot muvaffaqiyatli ishlayapti!")
            print("\n📱 Qanday ishlatish:")
            print("   1. Telegram'da botni toping")
            print("   2. /start buyrug'ini yuboring")
            print("   3. Chat ID'ngizni oling (/myid)")
            print("   4. OTP so'rashda chat ID'ni yuboring")
    except Exception as e:
        print(f"\n❌ Bot ishlamayapti: {e}")
        print("\n🔍 Token tekshiring:")
        print(f"   {settings.TELEGRAM_BOT_TOKEN[:20]}...")

