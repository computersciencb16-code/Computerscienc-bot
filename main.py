import os
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ChannelPostHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
DB = "lectures.db"

def get_subject_from_title(title):
    if not title:
        return "admin"
    t = title.lower()
    if "ادارة" in t or "إدارة" in t or "اداره" in t:
        return "admin"
    if "اتصال" in t:
        return "communication"
    if "انجليزي" in t or "english" in t:
        return "english"
    return "admin"

SUBJECT_NAMES = {
    "admin": "مبادئ الإدارة",
    "communication": "مهارات الاتصال",
    "english": "اللغة الإنجليزية"
}

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS lectures (id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, title TEXT, file_id TEXT)")
    conn.commit()
    conn.close()

def save_lecture(subject, title, file_id):
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO lectures (subject, title, file_id) VALUES (?,?,?)", (subject, title, file_id))
    conn.commit()
    conn.close()

def get_lectures(subject):
    conn = sqlite3.connect(DB)
    cur = conn.execute("SELECT id, title, file_id FROM lectures WHERE subject=? ORDER BY id", (subject,))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_lecture(lec_id):
    conn = sqlite3.connect(DB)
    cur = conn.execute("SELECT title, file_id FROM lectures WHERE id=?", (lec_id,))
    row = cur.fetchone()
    conn.close()
    return row

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📚 المواد الدراسية", callback_data="materials")]]
    await update.message.reply_text("أهلا بيك في بوت كلية علوم الحاسوب 💻\nاختر:", reply_markup=InlineKeyboardMarkup(keyboard))

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "materials":
        keyboard = [
            [InlineKeyboardButton("📘 مبادئ الإدارة", callback_data="subject_admin")],
            [InlineKeyboardButton("📗 مهارات الاتصال", callback_data="subject_communication")],
            [InlineKeyboardButton("📙 اللغة الإنجليزية", callback_data="subject_english")],
        ]
        await query.edit_message_text("اختر المادة:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data.startswith("subject_"):
        subject = data.replace("subject_", "")
        lectures = get_lectures(subject)
        if not lectures:
            await query.edit_message_text(f"📚 {SUBJECT_NAMES[subject]}\n\nلسه ما في محاضرات.")
            return
        keyboard = []
        for i, (lec_id, title, file_id) in enumerate(lectures, 1):
            keyboard.append([InlineKeyboardButton(f"{i}/ {title}", callback_data=f"lec_{lec_id}")])
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="materials")])
        await query.edit_message_text(f"📚 {SUBJECT_NAMES[subject]}:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data.startswith("lec_"):
        lec_id = int(data.replace("lec_", ""))
        lec = get_lecture(lec_id)
        if lec:
            title, file_id = lec
            await context.bot.send_video(chat_id=query.message.chat_id, video=file_id, caption=f"🎬 {title}")
        return

async def on_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    post = update.channel_post
    print(f"📩 وصل منشور من القناة")
    if not post:
        print("post فاضي")
        return
    print(f"اسم القناة: {post.chat.title}")
    print(f"فيهو فيديو؟ {bool(post.video)} - فيهو ملف؟ {bool(post.document)}")
    if not post.video and not post.document:
        print("المنشور ما فيهو فيديو")
        return
    channel_title = post.chat.title or ""
    subject = get_subject_from_title(channel_title)
    caption = post.caption or "محاضرة بدون اسم"
    title = caption.split("\n")[0].strip()
    file_id = post.video.file_id if post.video else post.document.file_id
    save_lecture(subject, title, file_id)
    print(f"✅ محاضرة جديدة في {subject}: {title}")

def main():
    init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(ChannelPostHandler(on_channel_post))
    print("Bot Auto is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
