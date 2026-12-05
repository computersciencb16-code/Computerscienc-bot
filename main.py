import sys, os, glob, asyncio
for p in glob.glob(os.path.join(os.path.dirname(__file__), ".local", "lib", "*", "site-packages")):
    sys.path.insert(0, p)
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
CHANNELS = {
    "admin": "https://t.me/+1wyWcGzbQGAzMjg8",
    "communication": "https://t.me/+d1bV1h3Gezc0MzZk",
    "english": "https://t.me/+09ksA--5J30zODg0",
}
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📖 مبادئ الإدارة", url=CHANNELS["admin"])],
        [InlineKeyboardButton("🗣️ مهارات الاتصال", url=CHANNELS["communication"])],
        [InlineKeyboardButton("🇬🇧 اللغة الإنجليزية", url=CHANNELS["english"])],
    ]
    await update.message.reply_text("اهلا بيك في بوت علوم الحاسوب 🎓\n\n📚 قنوات المحاضرات - اختار المادة:", reply_markup=InlineKeyboardMarkup(keyboard))
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
async def main():
    token = os.getenv("BOT_TOKEN")
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is running...")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()
if __name__ == "__main__":
    asyncio.run(main())
