import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".local", "lib", "python3.14", "site-packages"))
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# روابط القنوات - غيرها بروابطك الحقيقية بعدين
CHANNELS = {
    "admin": "https://t.me/xxxx_admin",
    "communication": "https://t.me/xxxx_communication",
    "english": "https://t.me/xxxx_english",
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📚 قنوات المحاضرات", callback_data="lectures")],
        [InlineKeyboardButton("📖 مبادئ الإدارة", url=CHANNELS["admin"])],
        [InlineKeyboardButton("🗣️ مهارات الاتصال", url=CHANNELS["communication"])],
        [InlineKeyboardButton("🇬🇧 لغة إنجليزية", url=CHANNELS["english"])],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "اهلا بيك في بوت علوم الحاسوب 🎓\n\nاختار المادة عشان تدخل قناة محاضراتها:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "lectures":
        keyboard = [
            [InlineKeyboardButton("📖 مبادئ الإدارة", url=CHANNELS["admin"])],
            [InlineKeyboardButton("🗣️ مهارات الاتصال", url=CHANNELS["communication"])],
            [InlineKeyboardButton("🇬🇧 لغة إنجليزية", url=CHANNELS["english"])],
            [InlineKeyboardButton("🔙 رجوع", callback_data="back")],
        ]
        await query.edit_message_text(
            "📚 قنوات المحاضرات - اختار المادة:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    elif query.data == "back":
        keyboard = [
            [InlineKeyboardButton("📚 قنوات المحاضرات", callback_data="lectures")],
        ]
        await query.edit_message_text(
            "اهلا بيك في بوت علوم الحاسوب 🎓",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

def main():
    token = os.getenv("BOT_TOKEN")
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
