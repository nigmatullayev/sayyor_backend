import asyncio
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

async def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Token topilmadi!")
        return
    
    url = f"https://api.telegram.org/bot{token}/getMe"
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url)
            data = response.json()
            if data.get("ok"):
                bot = data["result"]
                print(f"✅ Bot topildi: @{bot['username']}")
                print(f"Ismi: {bot['first_name']}")
            else:
                print(f"❌ Xato: {data.get('description')}")
        except Exception as e:
            print(f"❌ Connection xatosi: {e}")

if __name__ == "__main__":
    asyncio.run(main())
