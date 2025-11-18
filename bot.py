import os
import logging
import telebot
from telebot import types
from checker import fetch_last_announcements

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load token from environment variable or config.json
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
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

bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode="Markdown")

# Faculties dictionary with full names
FACULTIES = {
    "FT": {
        "name": "كلية التكنولوجيا (FT)",
        "url": "https://faculty.univ-eloued.dz/faculty/ft"
    },
    "FSNV": {
        "name": "كلية علوم الطبيعة والحياة (FSNV)",
        "url": "https://faculty.univ-eloued.dz/faculty/fsnv"
    },
    "FLL": {
        "name": "كلية الآداب واللغات (FLL)",
        "url": "https://faculty.univ-eloued.dz/faculty/fll"
    },
    "FSECG": {
        "name": "كلية العلوم الاقتصادية والتجارية والتسيير (FSECG)",
        "url": "https://faculty.univ-eloued.dz/faculty/fsecg"
    },
    "FSSH": {
        "name": "كلية العلوم الاجتماعية والإنسانية (FSSH)",
        "url": "https://faculty.univ-eloued.dz/faculty/fssh"
    },
    "FDSP": {
        "name": "كلية الحقوق والعلوم السياسية (FDSP)",
        "url": "https://faculty.univ-eloued.dz/faculty/fdsp"
    },
    "FSE": {
        "name": "كلية العلوم الدقيقة (FSE)",
        "url": "https://faculty.univ-eloued.dz/faculty/fse"
    },
    "ISI": {
        "name": "كلية العلوم الإسلامية (ISI)",
        "url": "https://faculty.univ-eloued.dz/faculty/isi"
    },
}


def make_persistent_keyboard():
    """Create persistent keyboard with START button at the bottom."""
    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        one_time_keyboard=False,
        input_field_placeholder="Press START to return to main menu"
    )
    btn_start = types.KeyboardButton("START")
    markup.add(btn_start)
    return markup


def make_main_menu_keyboard():
    """Create main menu keyboard with View Announcements and Help."""
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_announcements = types.InlineKeyboardButton(
        text="View Announcements",
        callback_data="menu:announcements"
    )
    btn_help = types.InlineKeyboardButton(
        text="Help",
        callback_data="menu:help"
    )
    markup.add(btn_announcements, btn_help)
    return markup


def make_faculty_keyboard():
    """Create inline keyboard with faculty buttons showing full names."""
    markup = types.InlineKeyboardMarkup(row_width=1)
    buttons = []
    for faculty_code, faculty_info in FACULTIES.items():
        button = types.InlineKeyboardButton(
            text=faculty_info["name"],
            callback_data=f"faculty:{faculty_code}"
        )
        buttons.append(button)
    markup.add(*buttons)
    return markup


@bot.message_handler(commands=["start"])
def handle_start(message):
    """Show main menu."""
    text = "Welcome! Choose an option:"
    
    # Send main menu with inline keyboard AND persistent keyboard
    # Note: We send persistent keyboard first, then inline menu
    bot.send_message(
        message.chat.id,
        text,
        reply_markup=make_main_menu_keyboard()
    )
    
    # Send a message with persistent keyboard to ensure it's visible
    bot.send_message(
        message.chat.id,
        "💡 Press the START button below anytime to return to the main menu.",
        reply_markup=make_persistent_keyboard()
    )


@bot.message_handler(func=lambda message: message.text and message.text.upper() == "START")
def handle_start_button(message):
    """Handle START button press from persistent keyboard."""
    text = "Welcome! Choose an option:"
    
    # Send main menu with inline keyboard
    bot.send_message(
        message.chat.id,
        text,
        reply_markup=make_main_menu_keyboard()
    )


@bot.callback_query_handler(func=lambda call: call.data == "menu:announcements")
def handle_view_announcements(call):
    """Show faculty selection menu when user clicks View Announcements."""
    bot.answer_callback_query(call.id, "Select a faculty")
    
    text = "Choose your faculty:\n\n"
    text += "\n".join([f"- {info['name']}" for info in FACULTIES.values()])
    
    bot.edit_message_text(
        text,
        call.message.chat.id,
        call.message.message_id,
        reply_markup=make_faculty_keyboard()
    )


@bot.callback_query_handler(func=lambda call: call.data == "menu:help")
def handle_help_menu(call):
    """Show help message from menu."""
    bot.answer_callback_query(call.id, "Help information")
    
    help_text = (
        "📋 *Available Commands:*\n\n"
        "/start - Show main menu\n"
        "/help - Show this help message\n\n"
        "*How to use:*\n"
        "1. Click 'View Announcements' from the main menu\n"
        "2. Select a faculty from the list\n"
        "3. The bot will fetch the latest 4 announcements\n\n"
        "Each announcement includes:\n"
        "• Title\n"
        "• Date\n"
        "• PDF link (if available)"
    )
    
    bot.edit_message_text(
        help_text,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=make_main_menu_keyboard()
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("faculty:"))
def handle_faculty_selection(call):
    """Handle faculty selection and fetch announcements."""
    # Extract faculty code from callback data
    faculty_code = call.data.split(":")[1]
    
    if faculty_code not in FACULTIES:
        bot.answer_callback_query(call.id, "Invalid faculty selection")
        return
    
    faculty_info = FACULTIES[faculty_code]
    faculty_name = faculty_info["name"]
    faculty_url = faculty_info["url"]
    
    # Answer the callback query
    bot.answer_callback_query(call.id, f"Fetching announcements for {faculty_name}...")
    
    # Show typing indicator
    bot.send_chat_action(call.message.chat.id, "typing")
    
    try:
        # Fetch last 4 announcements for this faculty
        announcements = fetch_last_announcements(faculty_url, limit=4)
        
        if not announcements:
            bot.send_message(
                call.message.chat.id,
                f"📭 No announcements found for {faculty_name}.\n\nTry again later.",
                reply_markup=make_persistent_keyboard()
            )
            return
        
        # Send header
        bot.send_message(
            call.message.chat.id,
            f"📢 *Latest announcements from {faculty_name}*\n" + "=" * 40,
            parse_mode="Markdown",
            reply_markup=make_persistent_keyboard()
        )
        
        # Send each announcement
        for ann in announcements:
            text = f"📌 *{ann['title']}*\n\n"
            
            if ann.get("date"):
                text += f"📅 Date: {ann['date']}\n"
            
            pdf = ann.get("pdf", "❌ No PDF available")
            text += f"📄 PDF: {pdf}\n"
            
            bot.send_message(
                call.message.chat.id,
                text,
                parse_mode="Markdown",
                disable_web_page_preview=False,
                reply_markup=make_persistent_keyboard()
            )
        
    except Exception as e:
        logger.error(f"Error fetching announcements for {faculty_name}: {e}")
        bot.send_message(
            call.message.chat.id,
            f"❌ Error fetching announcements for {faculty_name}.\n\nPlease try again later.",
            reply_markup=make_persistent_keyboard()
        )


@bot.message_handler(commands=["help"])
def handle_help(message):
    """Show help message."""
    help_text = (
        "📋 *Available Commands:*\n\n"
        "/start - Show main menu\n"
        "/help - Show this help message\n\n"
        "*How to use:*\n"
        "1. Click 'View Announcements' from the main menu\n"
        "2. Select a faculty from the list\n"
        "3. The bot will fetch the latest 4 announcements\n\n"
        "Each announcement includes:\n"
        "• Title\n"
        "• Date\n"
        "• PDF link (if available)"
    )
    
    bot.send_message(
        message.chat.id,
        help_text,
        parse_mode="Markdown",
        reply_markup=make_main_menu_keyboard()
    )
    # Keep persistent keyboard visible
    bot.send_message(
        message.chat.id,
        "💡 Press the START button below anytime to return to the main menu.",
        reply_markup=make_persistent_keyboard()
    )


@bot.message_handler(func=lambda message: True)
def handle_other_messages(message):
    """Handle any other text messages - ensure keyboard stays visible."""
    # If it's not START command, just show the keyboard
    if message.text and message.text.upper() != "START":
        bot.send_message(
            message.chat.id,
            "💡 Press the START button below to return to the main menu.",
            reply_markup=make_persistent_keyboard()
        )


def main():
    """Start the bot."""
    logger.info("Starting bot polling...")
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except KeyboardInterrupt:
        logger.info("Shutting down (KeyboardInterrupt)")
    except Exception:
        logger.exception("Bot polling failed")


if __name__ == "__main__":
    main()
