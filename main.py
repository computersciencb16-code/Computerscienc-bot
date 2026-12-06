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
    if "عام" in t or "general" in t:
        return "general"
    if "ادارة" in t or "إدارة" in t:
        return "admin"
    if "اتصال" in t:
        return "communication"
    if "انجليزي" in t or "english" in t:
        return "english"
    return "admin"

def get_category_from_title(title):
    if not title:
        return "lecture"
    t = title.lower()
    if "شيت" in t or "sheet" in t or "ملخص" in t or "سلايد" in t:
        return "sheet"
    if "مرجع" in t or "كتاب" in t or "reference" in t or "book" in t:
        return "reference"
    if "امتحان" in t or "إمتحان" in t or "اختبار" in t or "exam" in t or "test" in t or "quiz" in t:
        return "exam"
    return "lecture"

SUBJECT_NAMES = {"admin": "مبادئ الإدارة", "communication": "مهارات الاتصال", "english": "اللغة الإنجليزية", "general": "📂 عام"}
CATEGORY_NAMES = {"lecture": "🎬 محاضرات", "sheet": "📄 شيتات", "reference": "📚 مراجع", "exam": "📝 امتحانات"}
CATEGORY_EMOJI = {"lecture": "🎬", "sheet": "📄", "reference": "📚", "exam": "📝"}

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS lectures (id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, title TEXT, file_id TEXT, file_type TEXT DEFAULT 'video', category TEXT DEFAULT 'lecture')")
    try:
        conn.execute("ALTER TABLE lectures ADD COLUMN file_type TEXT DEFAULT 'video'")
    except:
        pass
    try:
        conn.execute("ALTER TABLE lectures ADD COLUMN category TEXT DEFAULT 'lecture'")
    except:
        pass
    conn.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT)")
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

def save_lecture(subject, title, file_id, file_type="video", category="lecture"):
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO lectures (subject, title, file_id, file_type, category) VALUES (?,?,?,?,?)", (subject, title, file_id, file_type, category))
    conn.commit()
    conn.close()

def get_lectures(subject, category=None):
    conn = sqlite3.connect(DB)
    if category:
        cur = conn.execute("SELECT id, title, file_id FROM lectures WHERE subject=? AND category=? ORDER BY id", (subject, category))
    else:
        cur = conn.execute("SELECT id, title, file_id FROM lectures WHERE subject=? ORDER BY id", (subject,))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_lecture(lec_id):
    conn = sqlite3.connect(DB)
    cur = conn.execute("SELECT title, file_id, file_type, category FROM lectures WHERE id=?", (lec_id,))
    row = cur.fetchone()
    conn.close()
    return row

def delete_lecture(lec_id):
    conn = sqlite3.connect(DB)
    conn.execute("DELETE FROM lectures WHERE id=?", (lec_id,))
    conn.commit()
    conn.close()

async def notify_new_lecture(context, subject, category, title):
    users = get_users()
    text = f"📢 ملف جديد!\n\n📚 {SUBJECT_NAMES[subject]} - {CATEGORY_NAMES[category]}\n📌 {title}\n\nافتح البوت عشان تشوفو 👇"
    keyboard = [[InlineKeyboardButton("📚 افتح البوت", callback_data="materials")]]
    for uid in users:
        if uid == ADMIN_ID:
            continue
        try:
            await context.bot.send_message(chat_id=uid, text=text, reply_markup=InlineKeyboardMarkup(keyboard))
        except:
            pass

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
        keyboard = [
            [InlineKeyboardButton("📘 مبادئ الإدارة", callback_data="subject_admin")],
            [InlineKeyboardButton("📗 مهارات الاتصال", callback_data="subject_communication")],
            [InlineKeyboardButton("📙 اللغة الإنجليزية", callback_data="subject_english")],
            [InlineKeyboardButton("📂 عام", callback_data="subject_general")],
        ]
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
        keyboard = [
            [InlineKeyboardButton("🎬 محاضرات", callback_data=f"cat_{subject}_lecture")],
            [InlineKeyboardButton("📄 شيتات", callback_data=f"cat_{subject}_sheet")],
            [InlineKeyboardButton("📚 مراجع", callback_data=f"cat_{subject}_reference")],
            [InlineKeyboardButton("📝 امتحانات", callback_data=f"cat_{subject}_exam")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="materials")]
        ]
        await query.edit_message_text(f"📚 {SUBJECT_NAMES[subject]}\n\nاختر القسم:", reply_markup=InlineKeyboardMarkup(keyboard))
        return
    if data.startswith("cat_"):
        parts = data.replace("cat_", "").rsplit("_", 1)
        subject, category = parts[0], parts[1]
        lectures = get_lectures(subject, category)
        if not lectures:
            keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data=f"subject_{subject}")]]
            await query.edit_message_text(f"📚 {SUBJECT_NAMES[subject]} - {CATEGORY_NAMES[category]}\n\nلسه ما في ملفات هنا.", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        keyboard = []
        for i, (lec_id, title, file_id) in enumerate(lectures, 1):
            row = [InlineKeyboardButton(f"{i}/ {title}", callback_data=f"lec_{lec_id}")]
            if query.from_user.id == ADMIN_ID:
                row.append(InlineKeyboardButton("🗑️", callback_data=f"del_{lec_id}"))
            keyboard.append(row)
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data=f"subject_{subject}")])
        await query.edit_message_text(f"📚 {SUBJECT_NAMES[subject]} - {CATEGORY_NAMES[category]}:", reply_markup=InlineKeyboardMarkup(keyboard))
        return
    if data.startswith("del_"):
        lec_id = int(data.replace("del_", ""))
        delete_lecture(lec_id)
        await query.edit_message_text("✅ اتمسحت.\n\nاكتب /start عشان ترجع تشوف القائمة.")
        return
    if data.startswith("lec_"):
        lec_id = int(data.replace("lec_", ""))
        lec = get_lecture(lec_id)
        if lec:
            title, file_id, file_type, category = lec
            emoji = CATEGORY_EMOJI.get(category, "🎬")
            try:
                if file_type == "animation":
                    await context.bot.send_animation(chat_id=query.message.chat_id, animation=file_id, caption=f"{emoji} {title}")
                elif file_type == "document":
                    await context.bot.send_document(chat_id=query.message.chat_id, document=file_id, caption=f"{emoji} {title}")
                else:
                    await context.bot.send_video(chat_id=query.message.chat_id, video=file_id, caption=f"{emoji} {title}")
            except:
                await context.bot.send_document(chat_id=query.message.chat_id, document=file_id, caption=f"{emoji} {title}")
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
    print(f"📩 وصل ملف من {'قناة' if is_channel else msg.chat.type} - {msg.chat.title}")
    title = (msg.caption or "محاضرة بدون اسم").split("\n")[0].strip()
    category = get_category_from_title(title)

    title_lower = title.lower()
    if "عام" in title_lower or "general" in title_lower:
        subject = "general"
        if category == "lecture":
            category = "sheet"
    elif msg.chat.type == "private":
        subject = "admin"
    else:
        subject = get_subject_from_title(msg.chat.title or "")

    if subject == "general" and category == "lecture":
        category = "sheet"

    save_lecture(subject, title, file_id, file_type, category)
    print(f"✅ اتحفظت: {title} في {subject} / {category}")

    # إشعار لكل المستخدمين
    await notify_new_lecture(context, subject, category, title)

    if not is_channel:
        try:
            await msg.reply_text(f"✅ اتحفظت في {SUBJECT_NAMES[subject]} - {CATEGORY_NAMES[category]}: {title}")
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
