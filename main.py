import os
import telebot

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "اهلا بيك في بوت علوم الحاسوب! 💻\nاكتب /help عشان تشوف الاوامر")

@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.reply_to(message, "الاوامر المتاحة:\n/start - البداية\n/help - المساعدة\n/quiz - سؤال")

@bot.message_handler(commands=['quiz'])
def quiz(message):
    bot.reply_to(message, "سؤال: ما هي لغة البرمجة المستخدمة في الذكاء الاصطناعي؟\nA) Python\nB) HTML\nC) CSS")

@bot.message_handler(func=lambda m: True)
def echo(message):
    bot.reply_to(message, f"وصلتني رسالتك: {message.text}")

print("Bot is running...")
bot.infinity_polling()
