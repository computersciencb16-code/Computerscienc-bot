import os
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, TypeHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
DB = "lectures.db"

def get_subject_from_title(title):
    if not title:
        return "admin"
    t = title.lower()
    if "ادارة" in t or "إدارة" in t:
        return "admin"
    if "اتصال" in t:
        return "communication"
    if "انجليزي" in t or "english" in t:
        return "english"
    return "admin"

SUBJECT_NAMES = {"admin": "مبادئ الإدارة", "communication": "مهارات الاتصال", "english": "اللغة الإنجليزية"}

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS lectures (id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, title TEXT, file_id TEXT, file_type TEXT DEFAULT 'video')")
    try:
        conn.execute("ALTER TABLE lectures ADD COLUMN file_type TEXT DEFAULT 'video'")
    except:
        pass
    conn.commit()
    conn.close()

def save_lecture(subject, title, file_id, file_type="video"):
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO lectures (subject, title, file_id, file_type) VALUES (?,?,?,?)", (subject, title, file_id, file_type))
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
    cur = conn.execute("SELECT title, file_id, file_type FROM lectures WHERE id=?", (lec_id,))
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
        keyboard = [[InlineKeyboardButton("📘 مبادئ الإدارة", callback_data="subject_admin")],[InlineKeyboardButton("📗 مهارات الاتصال", callback_data="subject_communication")],[InlineKeyboardButton("📙 اللغة الإنجليزية", callback_data="subject_english")]]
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
            title, file_id, file_type = lec
            try:
                if file_type == "animation":
                    await context.bot.send_animation(chat_id=query.message.chat_id, animation=file_id, caption=f"🎬 {title}")
                elif file_type == "document":
                    await context.bot.send_document(chat_id=query.message.chat_id, document=file_id, caption=f"🎬 {title}")
                else:
                    await context.bot.send_video(chat_id=query.message.chat_id, video=file_id, caption=f"🎬 {title}")
            except:
                await context.bot.send_document(chat_id=query.message.chat_id, document=file_id, caption=f"🎬 {title}")
        return

def extract_file(msg):
    if msg.video:
        return msg.video.file_id, "video"
    if msg.document:
        return msg.document.file_id, "document"
    if msg.animation:
        return msg.animation.file_id, "animation"
    if msg.video_note:
        return msg.video_note.file_id, "video"
    return None, None

async def on_any_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 1 - منشور قناة
    msg = None
    is_channel = False
    if update.channel_post:
        msg = update.channel_post
        is_channel = True
    elif update.message:
        msg = update.message
    else:
        return
    if msg.from_user and msg.from_user.is_bot:
        return
    file_id, file_type = extract_file(msg)
    if not file_id:
        return
    print(f"📩 وصل فيديو من {'قناة' if is_channel else msg.chat.type} - {msg.chat.title}")
    if msg.chat.type == "private":
        subject = "admin"
    else:
        subject = get_subject_from_title(msg.chat.title or "")
    title = (msg.caption or "محاضرة بدون اسم").split("\n")[0].strip()
    save_lecture(subject, title, file_id, file_type)
    print(f"✅ اتحفظت: {title} في {subject}")
    if not is_channel:
        try:
            await msg.reply_text(f"✅ اتحفظت في {SUBJECT_NAMES[subject]}: {title}")
        except:
            pass

def main():
    init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(TypeHandler(Update, on_any_update))
    print("Bot Auto is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
