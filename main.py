import os
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, TypeHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
DB = "lectures.db"
ADMIN_ID = 7269956912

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
    conn.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT)")
    try:
        conn.execute("ALTER TABLE lectures ADD COLUMN file_type TEXT DEFAULT 'video'")
    except:
        pass
    conn.commit()
    conn.close()

def save_user(user_id, username, first_name):
    conn = sqlite3.connect(DB)
    conn.execute("INSERT OR REPLACE INTO users (user_id, username, first_name) VALUES (?,?,?)", (user_id, username or "", first_name or ""))
    conn.commit()
    conn.close()

def get_users():
    conn = sqlite3.connect(DB)
    cur = conn.execute("SELECT user_id FROM users")
    rows = cur.fetchall()
    conn.close()
    return [r[0] for r in rows]

def get_users_count():
    return len(get_users())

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

def delete_lecture(lec_id):
    conn = sqlite3.connect(DB)
    conn.execute("DELETE FROM lectures WHERE id=?", (lec_id,))
    conn.commit()
    conn.close()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    save_user(user.id, user.username, user.first_name)
    keyboard = [[InlineKeyboardButton("📚 المواد الدراسية", callback_data="materials")]]
    if user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("👥 عدد المستخدمين", callback_data="users_count")])
        keyboard.append([InlineKeyboardButton("📢 رسالة للكل", callback_data="broadcast_start")])
    await update.message.reply_text("أهلا بيك في بوت كلية علوم الحاسوب 💻\nاختر:", reply_markup=InlineKeyboardMarkup(keyboard))

async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"الـ ID حقك هو:\n`{update.message.from_user.id}`")

async def users_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    count = get_users_count()
    await update.message.reply_text(f"👥 عدد المستخدمين: {count} مستخدم")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data == "materials":
        keyboard = [[InlineKeyboardButton("📘 مبادئ الإدارة", callback_data="subject_admin")],[InlineKeyboardButton("📗 مهارات الاتصال", callback_data="subject_communication")],[InlineKeyboardButton("📙 اللغة الإنجليزية", callback_data="subject_english")]]
        await query.edit_message_text("اختر المادة:", reply_markup=InlineKeyboardMarkup(keyboard))
        return
    if data == "users_count":
        count = get_users_count()
        await query.edit_message_text(f"👥 عدد المستخدمين: {count} مستخدم\n\nاكتب /start للرجوع")
        return
    if data == "broadcast_start":
        context.user_data["waiting_broadcast"] = True
        await query.edit_message_text("📢 اكتب الرسالة الداير ترسلها لكل المستخدمين، وارسلها هسي:")
        return
    if data.startswith("subject_"):
        subject = data.replace("subject_", "")
        lectures = get_lectures(subject)
        if not lectures:
            await query.edit_message_text(f"📚 {SUBJECT_NAMES[subject]}\n\nلسه ما في محاضرات.")
            return
        keyboard = []
        for i, (lec_id, title, file_id) in enumerate(lectures, 1):
            keyboard.append([
                InlineKeyboardButton(f"{i}/ {title}", callback_data=f"lec_{lec_id}"),
                InlineKeyboardButton("🗑️", callback_data=f"del_{lec_id}")
            ])
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="materials")])
        await query.edit_message_text(f"📚 {SUBJECT_NAMES[subject]}:", reply_markup=InlineKeyboardMarkup(keyboard))
        return
    if data.startswith("del_"):
        lec_id = int(data.replace("del_", ""))
        delete_lecture(lec_id)
        await query.edit_message_text("✅ اتمسحت المحاضرة.\n\nاكتب /start عشان ترجع تشوف القائمة.")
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
    if not is_channel and msg.chat.type == "private" and msg.from_user.id == ADMIN_ID and context.user_data.get("waiting_broadcast"):
        if msg.text and not msg.text.startswith("/"):
            context.user_data["waiting_broadcast"] = False
            users = get_users()
            sent = 0
            for uid in users:
                try:
                    await context.bot.send_message(chat_id=uid, text=f"📢 رسالة من إدارة البوت:\n\n{msg.text}")
                    sent += 1
                except:
                    pass
            await msg.reply_text(f"✅ اترسلت لـ {sent} من {len(users)} مستخدم")
            return
    if msg.chat.type == "private" and msg.from_user:
        save_user(msg.from_user.id, msg.from_user.username, msg.from_user.first_name)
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
    app.add_handler(CommandHandler("id", id_command))
    app.add_handler(CommandHandler("users", users_command))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(TypeHandler(Update, on_any_update))
    print("Bot Auto is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
