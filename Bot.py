import telebot
import sqlite3
from telebot.types import *

TOKEN = "8623721973:AAE2vHRqRYyfr7nyXkz2dHuP6RNNL_bWMWM"
ADMIN_ID = 7719685297

bot = telebot.TeleBot(TOKEN, threaded=True)

# ================= DB =================
conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    vip INTEGER DEFAULT 0
)
""")
conn.commit()


# ================= HELPERS =================
def add_user(uid):
    cursor.execute("INSERT OR IGNORE INTO users (id) VALUES (?)", (uid,))
    conn.commit()

def is_vip(uid):
    cursor.execute("SELECT vip FROM users WHERE id=?", (uid,))
    r = cursor.fetchone()
    return r and r[0] == 1


# ================= START =================
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    add_user(uid)

    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("🎬 Филмҳо", "📺 Сериалҳо")
    kb.add("💎 VIP", "💳 Харид")

    bot.send_message(message.chat.id, "👋 Хуш омадед ба SUPER BOT", reply_markup=kb)


# ================= FILMS =================
@bot.message_handler(func=lambda m: m.text == "🎬 Филмҳо")
def films(message):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton("🎥 Филм 1", callback_data="film1"),
        InlineKeyboardButton("🎥 Филм 2", callback_data="film2")
    )
    bot.send_message(message.chat.id, "Интихоб кунед:", reply_markup=kb)


# ================= SERIALS =================
@bot.message_handler(func=lambda m: m.text == "📺 Сериалҳо")
def serials(message):
    bot.send_message(message.chat.id, "📺 Ба зудӣ...")


# ================= VIP =================
@bot.message_handler(func=lambda m: m.text == "💎 VIP")
def vip(message):
    uid = message.from_user.id

    if is_vip(uid):
        try:
            bot.send_video(message.chat.id, open("vip.mp4", "rb"))
        except:
            bot.send_message(message.chat.id, "❌ VIP файл нест")
    else:
        bot.send_message(message.chat.id, "❌ Шумо VIP нестед\n💳 Харид кунед")


# ================= BUY =================
@bot.message_handler(func=lambda m: m.text == "💳 Харид")
def buy(message):
    bot.send_message(message.chat.id,
    "💳 Пардохт:\nSpitamen Pay\n20 сомонӣ\n\n📸 Чек фиристед")


# ================= CHECK (PHOTO) =================
@bot.message_handler(content_types=['photo'])
def check(message):
    uid = message.from_user.id

    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton("✅ OK", callback_data=f"ok_{uid}"),
        InlineKeyboardButton("❌ NO", callback_data=f"no_{uid}")
    )

    bot.send_message(ADMIN_ID, f"💰 Чек аз {uid}", reply_markup=kb)
    bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)


# ================= CALLBACKS =================
@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    uid = int(call.data.split("_")[-1]) if "_" in call.data else None

    # ADMIN APPROVE/REJECT
    if call.data.startswith("ok_"):
        if call.from_user.id == ADMIN_ID:
            cursor.execute("UPDATE users SET vip=1 WHERE id=?", (uid,))
            conn.commit()

            bot.send_message(uid, "✅ VIP фаъол шуд!")
            bot.edit_message_text("✔️ APPROVED", call.message.chat.id, call.message.message_id)

    elif call.data.startswith("no_"):
        if call.from_user.id == ADMIN_ID:
            bot.send_message(uid, "❌ Рад шуд")
            bot.edit_message_text("❌ REJECTED", call.message.chat.id, call.message.message_id)

    # FILMS
    elif call.data in ["film1", "film2"]:
        try:
            file = "movie.mp4" if call.data == "film1" else "movie2.mp4"
            bot.send_video(call.message.chat.id, open(file, "rb"))
        except:
            bot.send_message(call.message.chat.id, "❌ File нест")


# ================= STAT =================
@bot.message_handler(commands=['stat'])
def stat(message):
    if message.from_user.id != ADMIN_ID:
        return

    cursor.execute("SELECT COUNT(*) FROM users")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE vip=1")
    vip = cursor.fetchone()[0]

    bot.send_message(message.chat.id, f"👥 Users: {total}\n💎 VIP: {vip}")


# ================= RUN =================
print("SUPER BOT RUNNING")
bot.infinity_polling(timeout=60, long_polling_timeout=60)
