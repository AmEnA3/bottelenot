import os
import logging
import telebot
from telebot import types
from storage import JSONStorage
from checker import fetch_announcements, format_announcements

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load token from environment variable or config.json
# Use a conventional key name so users can set TELEGRAM_TOKEN in env or config.json
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    # allow local config file as fallback
    try:
        import json

        with open("config.json", "r", encoding="utf-8") as f:
            cfg = json.load(f)
            TELEGRAM_TOKEN = cfg.get("TELEGRAM_TOKEN")
    except Exception:
        pass

if not TELEGRAM_TOKEN:
    logger.error("TELEGRAM_TOKEN not set. Set the TELEGRAM_TOKEN environment variable or put it in config.json")
    raise SystemExit("TELEGRAM_TOKEN not found")

bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode=None)
storage = JSONStorage("data.json")

# Faculties mapping with real URLs from the University of El Oued
# Each faculty has an Arabic name and a faculty page URL
FACULTIES = {
    "ft": {"name": "كلية التكنولوجيا (FT)", "url": "https://faculty.univ-eloued.dz/faculty/ft"},
    "fsnv": {"name": "كلية علوم الطبيعة والحياة (FSNV)", "url": "https://faculty.univ-eloued.dz/faculty/fsnv"},
    "fll": {"name": "كلية الآداب واللغات (FLL)", "url": "https://faculty.univ-eloued.dz/faculty/fll"},
    "fsecg": {"name": "كلية العلوم الاقتصادية والتجارية والتسيير (FSECG)", "url": "https://faculty.univ-eloued.dz/faculty/fsecg"},
    "fssh": {"name": "كلية العلوم الاجتماعية والإنسانية (FSSH)", "url": "https://faculty.univ-eloued.dz/faculty/fssh"},
    "fdsp": {"name": "كلية الحقوق والعلوم السياسية (FDSP)", "url": "https://faculty.univ-eloued.dz/faculty/fdsp"},
    "fse": {"name": "كلية العلوم الدقيقة (FSE)", "url": "https://faculty.univ-eloued.dz/faculty/fse"},
    "isi": {"name": "كلية العلوم الإسلامية (ISI)", "url": "https://faculty.univ-eloued.dz/faculty/isi"},
}


def make_faculty_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=1)
    buttons = []
    for key, info in FACULTIES.items():
        b = types.InlineKeyboardButton(text=info["name"], callback_data=f"select:{key}")
        buttons.append(b)
    markup.add(*buttons)
    return markup


def send_announcements_for_user(message):
    """Fetch live announcements for the user's selected faculty and send them."""
    user_id = message.from_user.id
    faculty_key = storage.get_user_faculty(user_id)

    if not faculty_key:
        bot.send_message(message.chat.id, "❌ لم تحدد كلية بعد.\n\nاستخدم /start لاختيار الكلية.")
        return

    faculty_info = FACULTIES.get(faculty_key)
    if not faculty_info:
        bot.send_message(message.chat.id, "❌ كلية غير معروفة.")
        return

    faculty_name = faculty_info["name"]
    faculty_url = faculty_info["url"]

    bot.send_chat_action(message.chat.id, "typing")
    announcements = fetch_announcements(faculty_url, max_items=4)
    formatted_msg = format_announcements(announcements, faculty_name)
    bot.send_message(message.chat.id, formatted_msg, disable_web_page_preview=False)


@bot.message_handler(commands=["start"])
def handle_start(message):
    """Show inline keyboard of faculties"""
    text = "اختر كليتك / Select your faculty:\n\n" + "\n".join([f"- {info['name']}" for info in FACULTIES.values()])
    bot.send_message(message.chat.id, text, reply_markup=make_faculty_keyboard())


@bot.callback_query_handler(func=lambda cq: cq.data and cq.data.startswith("select:"))
def handle_select(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    faculty_key = callback_query.data.split(":", 1)[1]
    if faculty_key not in FACULTIES:
        bot.answer_callback_query(callback_query.id, "اختيار غير صالح")
        return
    storage.set_user_faculty(user_id, faculty_key)
    bot.answer_callback_query(callback_query.id, "تم اختيارك.")
    bot.send_message(user_id, f"✅ تم تسجيل اختياراتك: {FACULTIES[faculty_key]['name']}")


@bot.message_handler(commands=["myfaculty"])
def handle_myfaculty(message):
    user_id = message.from_user.id
    faculty = storage.get_user_faculty(user_id)
    if faculty:
        bot.send_message(message.chat.id, f"اختيارك الحالي: {FACULTIES.get(faculty, {}).get('name','غير معروف')}")
    else:
        bot.send_message(message.chat.id, "لم تحدد كلية بعد. استخدم /start لاختيار الكلية.")


@bot.message_handler(commands=["news"])
def handle_news(message):
    """Fetch and display the latest 4 announcements for the user's selected faculty."""
    send_announcements_for_user(message)


@bot.message_handler(commands=["اعلانات"])
def handle_announcements_ar(message):
    """Arabic command: Fetch and display the latest 4 announcements for the user's selected faculty.
    
    This is the same as /news but with an Arabic command name.
    """
    send_announcements_for_user(message)


@bot.message_handler(commands=["announcements"])
def handle_announcements(message):
    """Fetch and display the latest 4 announcements for the user's selected faculty."""
    send_announcements_for_user(message)


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(
        message.chat.id,
        "**الأوامر:**\n"
        "/start - اختر كليتك\n"
        "/myfaculty - اعرض الكلية المختارة\n"
        "/news - اعرض أحدث الإعلانات من كليتك\n"
        "/announcements - أحدث الإعلانات من كليتك (باللغة الإنجليزية)\n"
        "/اعلانات - أحدث الإعلانات من كليتك (باللغة العربية)\n"
        "/help - عرض هذه المساعدة",
    )


def main():
    # Start polling (no background checker; fetches are on-demand via /news)
    logger.info("Starting bot polling...")
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except KeyboardInterrupt:
        logger.info("Shutting down (KeyboardInterrupt)")
    except Exception:
        logger.exception("Bot polling failed")


if __name__ == "__main__":
    main()
