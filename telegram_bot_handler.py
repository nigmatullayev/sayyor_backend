"""
Telegram Bot Handler - Foydalanuvchilar bilan muloqot
========================================================

Bu bot foydalanuvchilarning telegram_id va telefon raqamini bog'laydi
"""

import asyncio
import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from sqlalchemy.orm import Session
from app.database import SessionLocal, User
from app.config import settings

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /start buyrug'i - Bot bilan tanishuv
    """
    user = update.effective_user
    
    # Telefon raqami yuborish tugmasi
    contact_keyboard = ReplyKeyboardMarkup(
        [[KeyboardButton("📱 Telefon raqamimni yuborish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    welcome_message = f"""
👋 <b>Assalomu alaykum, {user.first_name}!</b>

<b>🛠️ Xizmat Bozori</b> telegram botiga xush kelibsiz!

<b>🤖 Men nima qilaman?</b>
• OTP kodlarini yuboraman 🔐
• Tizimga kirish uchun xavfsiz kod taqdim etaman 
• Har safar kirganingizda yangi kod beraman

<b>📱 Qanday ishlaydi?</b>

<b>1-qadam:</b> Telefon raqamingizni ulang
   ↳ Pastdagi "📱 Telefon raqamimni yuborish" tugmasini bosing
   ↳ Yoki qo'lda kiriting: /phone +998901234567

<b>2-qadam:</b> Mobil ilovani oching
   ↳ Telefon raqamingizni kiriting
   ↳ "OTP yuborish" tugmasini bosing

<b>3-qadam:</b> OTP kodni oling
   ↳ Men sizga 6 raqamli kodni yuboraman
   ↳ Kod 5 minut amal qiladi ⏰

<b>4-qadam:</b> Tizimga kiring
   ↳ Kodni ilovaga kiriting
   ↳ Tayyor! Tizimdasiz ✅

━━━━━━━━━━━━━━━━━━━━━

⚡️ <b>Sizning Telegram ID:</b> <code>{user.id}</code>

💡 <b>Muhim:</b> Bu ID'ni saqlang! Mobil ilovada OTP olish uchun kerak bo'lishi mumkin.

━━━━━━━━━━━━━━━━━━━━━

❓ Yordam kerakmi? /help buyrug'ini yuboring
    """
    
    await update.message.reply_text(
        welcome_message,
        parse_mode='HTML',
        reply_markup=contact_keyboard
    )


async def phone_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /phone buyrug'i - Telefon raqamini bog'lash
    
    Foydalanish: /phone +998901234567
    """
    user = update.effective_user
    
    # Telefon raqami berilganmi?
    if not context.args or len(context.args) == 0:
        await update.message.reply_text(
            "❌ Telefon raqamini kiriting!\n\n"
            "Misol: /phone +998901234567",
            parse_mode='HTML'
        )
        return
    
    phone = context.args[0]
    
    # Telefon format tekshirish
    if not phone.startswith('+998') or len(phone) != 13:
        await update.message.reply_text(
            "❌ Noto'g'ri format!\n\n"
            "To'g'ri format: +998901234567",
            parse_mode='HTML'
        )
        return
    
    # Database'ga saqlash
    try:
        db = SessionLocal()
        
        # Foydalanuvchini topish
        db_user = db.query(User).filter(User.phone == phone).first()
        
        if db_user:
            # Telegram ID ni yangilash
            db_user.telegram_id = str(user.id)
            db.commit()
            
            await update.message.reply_text(
                f"✅ <b>Muvaffaqiyatli!</b>\n\n"
                f"Telefon: <code>{phone}</code>\n"
                f"Telegram ID: <code>{user.id}</code>\n\n"
                f"Endi OTP kodlarni bu yerda olasiz! 🎉",
                parse_mode='HTML'
            )
        else:
            await update.message.reply_text(
                f"⚠️ <b>Telefon topilmadi!</b>\n\n"
                f"Avval mobil ilovada ro'yxatdan o'ting:\n"
                f"📱 Telefon: <code>{phone}</code>\n\n"
                f"Keyin qaytadan /phone buyrug'ini yuboring.",
                parse_mode='HTML'
            )
        
        db.close()
        
    except Exception as e:
        logger.error(f"Database xato: {e}")
        await update.message.reply_text(
            f"❌ Xatolik yuz berdi: {str(e)}",
            parse_mode='HTML'
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /help buyrug'i - Yordam
    """
    help_text = """
📚 <b>BUYRUQLAR RO'YXATI</b>
━━━━━━━━━━━━━━━━━━━━━

/start - 🚀 Botni boshlash va telefon ulash
/phone +998XX... - 📱 Telefon raqamini qo'lda kiritish
/myid - 🆔 Telegram ID'mni ko'rish
/help - ❓ Yordam va ko'rsatmalar

━━━━━━━━━━━━━━━━━━━━━

<b>❓ KO'P SO'RALADIGAN SAVOLLAR</b>

<b>1️⃣ OTP kod nima va nima uchun kerak?</b>
OTP (One-Time Password) - bu bir martalik parol. Bu sizning telefon raqamingizni tasdiqlash va tizimga xavfsiz kirish uchun ishlatiladi. Har safar yangi kod beriladi va 5 minut amal qiladi.

<b>2️⃣ OTP kodni qanday olaman?</b>
• Telefon raqamingizni telegram botga ulang
• Mobil ilovani oching
• Telefon raqamingizni kiriting
• "OTP yuborish" tugmasini bosing
• Men sizga 6 raqamli kodni yuboraman
• Kodni ilovaga kiriting

<b>3️⃣ Telegram ID nima va nima uchun kerak?</b>
Telegram ID - bu sizning Telegram'dagi noyob raqamingiz (masalan: 123456789). Bu ID orqali men sizni tanib olaman va OTP kodlarni to'g'ri odamga yuboraman. /myid buyrug'i bilan bilib olishingiz mumkin.

<b>4️⃣ Telefon raqamini qanday ulashim mumkin?</b>
Ikki yo'l mavjud:
• /start buyrug'ida "📱 Telefon raqamimni yuborish" tugmasini bosing (avtomatik)
• Yoki qo'lda: /phone +998901234567 (masalan)

<b>5️⃣ Telefon ulash majburiyatmi?</b>
Ha! OTP kodlarni olish uchun telefon raqamingizni telegram bot bilan bog'lashingiz shart. Aks holda men sizga kod yubora olmayman.

<b>6️⃣ Telefon raqami xavfsizmi?</b>
Albatta! Sizning telefon raqamingiz faqat OTP kod yuborish uchun ishlatiladi va xavfsiz saqlanadi. Hech kimga berilmaydi.

<b>7️⃣ OTP kod kelmasa nima qilish kerak?</b>
• Telefon raqamingiz to'g'ri ulanganligini tekshiring (/myid)
• Mobil ilovada to'g'ri telefon kiritilganligini tasdiqlang
• 1-2 daqiqa kuting (ba'zan kechikishi mumkin)
• Yana bir bor "OTP yuborish" tugmasini bosing

<b>8️⃣ OTP kod necha marta ishlatish mumkin?</b>
Faqat bir marta! Kod kiritilgandan keyin avtomatik o'chiriladi. Yana kirish uchun yangi kod olishingiz kerak.

━━━━━━━━━━━━━━━━━━━━━

💬 <b>Yana savol bormi?</b>
Yordam kerak bo'lsa, yana /help yuboring yoki to'g'ridan to'g'ri xabar yozing!
    """
    
    await update.message.reply_text(help_text, parse_mode='HTML')


async def myid_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /myid buyrug'i - Mening Telegram ID'm
    """
    user = update.effective_user
    
    # Foydalanuvchi database'da bormi?
    db = SessionLocal()
    db_user = db.query(User).filter(User.telegram_id == str(user.id)).first()
    db.close()
    
    status_message = ""
    if db_user:
        status_message = f"\n✅ <b>Status:</b> Telefon ulangan ({db_user.phone})"
    else:
        status_message = "\n⚠️ <b>Status:</b> Telefon hali ulanmagan"
    
    await update.message.reply_text(
        f"🆔 <b>TELEGRAM ID MA'LUMOTLARI</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>Sizning Telegram ID'ingiz:</b>\n"
        f"<code>{user.id}</code>\n"
        f"{status_message}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💡 <b>Bu ID nima uchun kerak?</b>\n"
        f"• OTP kodlarni yuborish uchun\n"
        f"• Sizni tizimda aniqlash uchun\n"
        f"• Xavfsizlikni ta'minlash uchun\n\n"
        f"📱 Telefon ulanmagan bo'lsa, /start ni bosing!",
        parse_mode='HTML'
    )


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Telefon raqami yuborilganda
    """
    user = update.effective_user
    contact = update.message.contact
    
    logger.info(f"📱 Telefon raqam qabul qilindi: {contact.phone_number} (User: {user.id})")
    
    # Faqat o'z telefon raqamini yuborgan bo'lsa
    if contact.user_id != user.id:
        logger.warning(f"⚠️ Boshqa odamning telefon raqami yuborildi: {contact.user_id} != {user.id}")
        await update.message.reply_text(
            "❌ <b>Xatolik!</b>\n\n"
            "Iltimos, <b>o'zingizning</b> telefon raqamingizni yuboring.\n"
            "Boshqa odamning telefon raqami qabul qilinmaydi!",
            parse_mode='HTML'
        )
        return
    
    phone = contact.phone_number
    
    # Telefon formatini to'g'rilash (+998 bilan)
    if not phone.startswith('+'):
        phone = '+' + phone
    
    logger.info(f"📞 Format to'g'rilandi: {phone}")
    
    # Database'ga saqlash
    try:
        db = SessionLocal()
        
        # Foydalanuvchini topish
        db_user = db.query(User).filter(User.phone == phone).first()
        
        if not db_user:
            logger.info(f"🆕 Yangi foydalanuvchi yaratilmoqda: {phone}")
            # Yangi foydalanuvchi yaratish (roli vaqtinchalik client, login vaqtida tanlanadi)
            db_user = User(
                phone=phone,
                telegram_id=str(user.id),
                name=f"{user.first_name} {user.last_name}" if user.last_name else user.first_name,
                is_client=True,
                is_master=False
            )
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            
            await update.message.reply_text(
                f"✨ <b>Xush kelibsiz!</b>\n\n"
                f"Raqamingiz tizimga muvaffaqiyatli ulandi: <code>{phone}</code>\n"
                f"Sizning Telegram ID: <code>{user.id}</code>\n\n"
                f"Endi ilovaga kirib, ushbu raqamni kiritishingiz mumkin. "
                f"Men sizga tasdiqlash kodini yuboraman! 🔐",
                parse_mode='HTML'
            )
        else:
            logger.info(f"✅ User topildi: {db_user.name} ({db_user.phone})")
            # Telegram ID ni yangilash
            db_user.telegram_id = str(user.id)
            db.commit()
            logger.info(f"💾 Telegram ID yangilandi: {user.id}")
            
            await update.message.reply_text(
                f"✅ <b>MUVAFFAQIYATLI!</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"📱 <b>Telefon:</b> <code>{phone}</code>\n"
                f"🆔 <b>Telegram ID:</b> <code>{user.id}</code>\n"
                f"👤 <b>Ism:</b> {db_user.name or 'Kiritilmagan'}\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"🎉 <b>Tayyor!</b> Endi OTP kodlarni bu yerda olasiz.\n\n"
                f"<b>Keyingi qadamlar:</b>\n"
                f"1. Mobil ilovada raqamingizni kiriting\n"
                f"2. \"OTP yuborish\" tugmasini bosing\n"
                f"3. Men sizga 6 raqamli kod yuboraman\n"
                f"4. Kodni ilovaga kiriting\n\n"
                f"✨ Muvaffaqiyatli kirish tilaymiz!",
                parse_mode='HTML'
            )
        
        db.close()
        
    except Exception as e:
        logger.error(f"❌ Database xato: {e}")
        await update.message.reply_text(
            f"❌ <b>XATOLIK YUZ BERDI!</b>\n\n"
            f"Iltimos, qaytadan urinib ko'ring yoki /help dan yordam oling.\n\n"
            f"<i>Texnik xatolik: {str(e)}</i>",
            parse_mode='HTML'
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Barcha boshqa xabarlar
    """
    await update.message.reply_text(
        "💬 <b>Tushunmadim...</b>\n\n"
        "Men faqat buyruqlarni tushunaman. Buyruqlarni ko'rish uchun:\n\n"
        "• Klaviaturada <b>/</b> belgisini bosing - barcha buyruqlar ko'rinadi\n"
        "• Yoki /help buyrug'ini yuboring - to'liq yo'riqnoma\n\n"
        "📱 Telefon ulash uchun: /start\n"
        "🆔 ID ko'rish uchun: /myid",
        parse_mode='HTML'
    )


def run_telegram_bot():
    """
    Telegram botni ishga tushirish
    """
    logger.info("🤖 Telegram bot ishga tushmoqda...")

    if not settings.TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN sozlanmagan")
    
    # Application yaratish
    application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()
    
    # Handler'larni qo'shish (tartib muhim!)
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("phone", phone_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("myid", myid_command))
    application.add_handler(MessageHandler(filters.CONTACT, handle_contact))  # Telefon raqami
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Bot'ni ishga tushirish
    logger.info("✅ Bot tayyor! Polling boshlanmoqda...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


# Agar to'g'ridan-to'g'ri ishga tushirilsa
if __name__ == "__main__":
    token_preview = (
        f"{settings.TELEGRAM_BOT_TOKEN[:20]}..."
        if settings.TELEGRAM_BOT_TOKEN
        else "<not set>"
    )
    print("""
    🤖 Telegram Bot - Xizmat Bozori
    ================================
    
    Bot token: {}
    
    Botni to'xtatish uchun Ctrl+C bosing
    """.format(token_preview))
    
    try:
        run_telegram_bot()
    except KeyboardInterrupt:
        print("\n⏹️  Bot to'xtatildi")
    except Exception as e:
        print(f"\n❌ Xatolik: {e}")
