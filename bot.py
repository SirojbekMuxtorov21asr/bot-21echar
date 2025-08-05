from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    CallbackQueryHandler,
)
import os
import json
import logging
from dotenv import load_dotenv

# .env faylini yuklash
load_dotenv()

# Sozlamalar
BOT_TOKEN = os.getenv("8166179552:AAE9Qrwp_P9vivDiCZ11FpgCWEePFUXusPs")
ADMIN_ID = int(os.getenv("8029747425"))
CHANNEL_ID = os.getenv("@asrxizmatlari")
UPLOADS_DIR = "uploads"
DATA_FILE = "data/applications.json"

# Papkalar yaratish
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs("data", exist_ok=True)

if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump([], f, ensure_ascii=False, indent=2)

# Logging
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# 🌍 KO'P TIL
languages = {
    "uz": {
        "start": "Salom, {}!\nBotga xush kelibsiz!",
        "not_subscribed": "Botdan foydalanish uchun {} kanaliga obuna bo'ling.",
        "subscribe_button": "✅ Obuna bo'ldim",
        "send_message": "📤 Xabar yuborish",
        "share_contact": "📞 Kontakt ulashish",
        "share_email": "✉️ Email ulashish",
        "contact_received": "Rahmat! Raqamingiz: {} qabul qilindi.",
        "email_received": "Rahmat! Emailingiz: {} qabul qilindi.",
        "application_sent": "✅ Arizangiz adminga yuborildi!",
        "my_applications": "📂 Mening arizalarim",
        "no_applications": "Siz hali ariza topshirmadingiz.",
        "admin_panel": "👮 Admin panel",
        "stats": "📊 Statistika",
        "back": "🔙 Orqaga",
        "reply_sent": "✅ Javob yuborildi.",
        "reply_failed": "❌ Javob yuborib bo'lmadi.",
        "file_saved": "Fayl saqlandi: {}",
        "info": "Bu bot orqali xabar yuboring. Barcha fayllar saqlanadi."
    },
    "en": {
        "start": "Hello, {}!\nWelcome to the bot!",
        "not_subscribed": "To use the bot, subscribe to {}.",
        "subscribe_button": "✅ I subscribed",
        "send_message": "📤 Send Message",
        "share_contact": "📞 Share Contact",
        "share_email": "✉️ Share Email",
        "contact_received": "Thank you! Your phone: {} received.",
        "email_received": "Thank you! Your email: {} received.",
        "application_sent": "✅ Your application has been sent to admin!",
        "my_applications": "📂 My Applications",
        "no_applications": "You haven't applied yet.",
        "admin_panel": "👮 Admin Panel",
        "stats": "📊 Statistics",
        "back": "🔙 Back",
        "reply_sent": "✅ Reply sent.",
        "reply_failed": "❌ Failed to send.",
        "file_saved": "File saved: {}",
        "info": "Send messages. All files are saved."
    },
    "ru": {
        "start": "Привет, {}!\nДобро пожаловать!",
        "not_subscribed": "Подпишитесь на {}, чтобы использовать бота.",
        "subscribe_button": "✅ Я подписался",
        "send_message": "📤 Отправить сообщение",
        "share_contact": "📞 Поделиться контактом",
        "share_email": "✉️ Указать email",
        "contact_received": "Спасибо! Ваш номер: {} получен.",
        "email_received": "Спасибо! Ваш email: {} получен.",
        "application_sent": "✅ Ваша заявка отправлена админу!",
        "my_applications": "📂 Мои заявки",
        "no_applications": "Вы ещё не подавали заявки.",
        "admin_panel": "👮 Панель админа",
        "stats": "📊 Статистика",
        "back": "🔙 Назад",
        "reply_sent": "✅ Ответ отправлен.",
        "reply_failed": "❌ Не удалось отправить.",
        "file_saved": "Файл сохранён: {}",
        "info": "Отправляйте сообщения. Все файлы сохраняются."
    }
}

def get_lang(lang_code="en"):
    if lang_code.startswith("ru"):
        return languages["ru"]
    if lang_code.startswith("uz"):
        return languages["uz"]
    return languages["en"]

# Obuna tekshirish
async def is_subscribed(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        chat_member = await context.bot.get_chat_member(CHANNEL_ID, update.effective_user.id)
        return chat_member.status in ["member", "administrator", "creator"]
    except:
        return False

# Arizani saqlash
def save_application(data):
    with open(DATA_FILE, 'r+', encoding='utf-8') as f:
        apps = json.load(f)
        apps.append(data)
        f.seek(0)
        json.dump(apps, f, ensure_ascii=False, indent=2)

# Arizalarni olish
def get_applications(user_id):
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        apps = json.load(f)
        return [a for a in apps if a['userId'] == user_id]

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(update.effective_user.language_code)
    subscribed = await is_subscribed(update, context)

    if not subscribed:
        # Inline tugma: "Obuna bo'ldim"
        keyboard = [[InlineKeyboardButton(lang["subscribe_button"], callback_data="check_sub")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            lang["not_subscribed"].format(CHANNEL_ID),
            reply_markup=reply_markup
        )
        return

    # Asosiy menyudagi tugmalar
    menu = [
        [lang["send_message"]],
        [lang["share_contact"], lang["share_email"]],
        [lang["my_applications"]]
    ]
    if update.effective_user.id == ADMIN_ID:
        menu.append([lang["admin_panel"]])

    reply_markup = ReplyKeyboardMarkup(menu, resize_keyboard=True)
    await update.message.reply_text(
        lang["start"].format(update.effective_user.first_name),
        reply_markup=reply_markup
    )

# Xabar qaytarish (echo)
async def echo_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(update.effective_user.language_code)

    # Agar admin bo'lsa
    if update.effective_user.id == ADMIN_ID:
        if update.message.text == lang["admin_panel"]:
            menu = [[lang["stats"]], [lang["back"]]]
            reply_markup = ReplyKeyboardMarkup(menu, resize_keyboard=True)
            await update.message.reply_text("Admin menyusi", reply_markup=reply_markup)
            return

        if update.message.text == lang["stats"]:
            users = len([d for d in os.listdir(UPLOADS_DIR) if d.startswith("user_")])
            apps = len(get_applications(ADMIN_ID))
            await update.message.reply_text(f"📊 Foydalanuvchilar: {users} kishi\n📄 Arizalar: {apps} ta")
            return

        if update.message.text == lang["back"]:
            await update.message.reply_text("HomeAsiy menyuga", reply_markup=ReplyKeyboardRemove())
            return

        # Admin javob beradi
        if update.message.reply_to_message and update.message.reply_to_message.forward_from:
            try:
                await context.bot.copy_message(
                    chat_id=update.message.reply_to_message.forward_from.id,
                    from_chat_id=update.effective_chat.id,
                    message_id=update.effective_message.id
                )
                await update.message.reply_text(lang["reply_sent"])
            except Exception as e:
                logger.error(e)
                await update.message.reply_text(lang["reply_failed"])
            return

    # Oddiy foydalanuvchi
    subscribed = await is_subscribed(update, context)
    if not subscribed:
        return

    # Adminga forward
    await context.bot.forward_message(ADMIN_ID, update.effective_chat.id, update.effective_message.id)

    # Fayllarni saqlash
    user_dir = os.path.join(UPLOADS_DIR, f"user_{update.effective_user.id}")
    os.makedirs(user_dir, exist_ok=True)

    file_saved = False

    if update.message.photo:
        file = await update.message.photo[-1].get_file()
        file_path = os.path.join(user_dir, f"photo_{file.file_id}.jpg")
        await file.download_to_drive(file_path)
        await update.message.reply_text(lang["file_saved"].format(f"photo_{file.file_id}.jpg"))
        file_saved = True

    elif update.message.video:
        file = await update.message.video.get_file()
        file_path = os.path.join(user_dir, f"video_{file.file_id}.mp4")
        await file.download_to_drive(file_path)
        await update.message.reply_text(lang["file_saved"].format(f"video_{file.file_id}.mp4"))
        file_saved = True

    elif update.message.document:
        file = await update.message.document.get_file()
        file_name = update.message.document.file_name
        file_path = os.path.join(user_dir, file_name)
        await file.download_to_drive(file_path)
        await update.message.reply_text(lang["file_saved"].format(file_name))
        file_saved = True

    elif update.message.voice:
        file = await update.message.voice.get_file()
        file_path = os.path.join(user_dir, f"voice_{file.file_id}.ogg")
        await file.download_to_drive(file_path)
        await update.message.reply_text(lang["file_saved"].format(f"voice_{file.file_id}.ogg"))
        file_saved = True

    # Matn xabarlar uchun echo
    if not file_saved and update.message.text:
        await update.message.reply_text(lang["application_sent"])
        await update.message.copy(chat_id=update.effective_chat.id)

# Kontakt ulashish
async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(update.effective_user.language_code)
    if update.effective_user.id == ADMIN_ID:
        return
    phone = update.message.contact.phone_number
    await update.message.reply_text(lang["contact_received"].format(phone))
    save_application({
        "userId": update.effective_user.id,
        "type": "contact",
        "phone": phone,
        "date": update.message.date.isoformat()
    })
    await context.bot.send_message(ADMIN_ID, f"📞 Kontakt: {phone} ({update.effective_user.first_name})")

# Email ulashish
async def handle_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(update.effective_user.language_code)
    if update.effective_user.id == ADMIN_ID:
        return
    email = update.message.text
    if "@" not in email:
        await update.message.reply_text("Iltimos, to'g'ri email kiriting!")
        return
    await update.message.reply_text(lang["email_received"].format(email))
    save_application({
        "userId": update.effective_user.id,
        "type": "email",
        "email": email,
        "date": update.message.date.isoformat()
    })
    await context.bot.send_message(ADMIN_ID, f"✉️ Email: {email} ({update.effective_user.first_name})")

# Mening arizalarim
async def my_applications(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(update.effective_user.language_code)
    apps = get_applications(update.effective_user.id)
    if not apps:
        await update.message.reply_text(lang["no_applications"])
        return
    for app in apps:
        await update.message.reply_text(f"📄 {app['type'].title()}: {app.get('phone') or app.get('email')}")

# Obuna tekshirish (inline tugma)
async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    lang = get_lang(query.from_user.language_code)
    subscribed = await is_subscribed(update, context)
    if subscribed:
        await query.delete_message()
        menu = [
            ["📤 Xabar yuborish"],
            ["📞 Kontakt ulashish", "✉️ Email ulashish"],
            ["📂 Mening arizalarim"]
        ]
        if query.from_user.id == ADMIN_ID:
            menu.append(["👮 Admin panel"])
        reply_markup = ReplyKeyboardMarkup(menu, resize_keyboard=True)
        await query.message.reply_text("✅ Obuna bo'ldingiz!", reply_markup=reply_markup)
    else:
        await query.answer("Siz hali obuna bo'lmadingiz!")

# Asosiy funksiya
def main():
    if not BOT_TOKEN:
        print("Xatolik: BOT_TOKEN .env faylida yo'q!")
        return

    print("✅ Bot ishga tushmoqda...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_message))
    app.add_handler(MessageHandler(filters.CONTACT, handle_contact))
    app.add_handler(MessageHandler(filters.Regex("^✉️ Email ulashish$"), lambda u, c: c.bot.send_message(u.effective_chat.id, "Emailingizni kiriting:")))
    app.add_handler(MessageHandler(filters.Regex("^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"), handle_email))
    app.add_handler(MessageHandler(filters.Regex("^📂 Mening arizalarim$"), my_applications))
    app.add_handler(CallbackQueryHandler(check_subscription, pattern="^check_sub$"))

    app.run_polling()
    print("✅ Bot ishlayapti!")

if __name__ == "__main__":
    main()