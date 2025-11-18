import os
import time
import logging
import json
import telebot
from typing import Dict, Optional, List
from checker import fetch_announcements

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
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

# Load your Telegram user ID from environment or config
# You need to set this to your Telegram user ID (you can get it from @userinfobot on Telegram)
TELEGRAM_USER_ID = os.environ.get("TELEGRAM_USER_ID")
if not TELEGRAM_USER_ID:
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            cfg = json.load(f)
            TELEGRAM_USER_ID = cfg.get("TELEGRAM_USER_ID")
    except Exception:
        pass

if not TELEGRAM_USER_ID:
    logger.error("TELEGRAM_USER_ID not set. Set the TELEGRAM_USER_ID environment variable or put it in config.json")
    logger.info("You can get your user ID by messaging @userinfobot on Telegram")
    raise SystemExit("TELEGRAM_USER_ID not found")

# Initialize bot
bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode=None)

# Faculty URLs to monitor
FACULTIES = {
    "ft": {
        "name": "كلية التكنولوجيا (FT)",
        "url": "https://faculty.univ-eloued.dz/faculty/ft"
    },
    "fsnv": {
        "name": "كلية علوم الطبيعة والحياة (FSNV)",
        "url": "https://faculty.univ-eloued.dz/faculty/fsnv"
    },
    "fll": {
        "name": "كلية الآداب واللغات (FLL)",
        "url": "https://faculty.univ-eloued.dz/faculty/fll"
    },
    "fsecg": {
        "name": "كلية العلوم الاقتصادية والتجارية والتسيير (FSECG)",
        "url": "https://faculty.univ-eloued.dz/faculty/fsecg"
    },
    "fssh": {
        "name": "كلية العلوم الاجتماعية والإنسانية (FSSH)",
        "url": "https://faculty.univ-eloued.dz/faculty/fssh"
    },
    "fdsp": {
        "name": "كلية الحقوق والعلوم السياسية (FDSP)",
        "url": "https://faculty.univ-eloued.dz/faculty/fdsp"
    },
    "fse": {
        "name": "كلية العلوم الدقيقة (FSE)",
        "url": "https://faculty.univ-eloued.dz/faculty/fse"
    },
    "isi": {
        "name": "كلية العلوم الإسلامية (ISI)",
        "url": "https://faculty.univ-eloued.dz/faculty/isi"
    },
}

# Storage file for last seen announcements
STORAGE_FILE = "monitor_storage.json"

# Check interval in seconds (default: 5 minutes = 300 seconds)
CHECK_INTERVAL = int(os.environ.get("CHECK_INTERVAL", "300"))


class MonitorStorage:
    """Simple storage for last seen announcements per faculty."""
    
    def __init__(self, path: str = STORAGE_FILE):
        self.path = path
        self.data = {}
        self._load()
    
    def _load(self):
        """Load last seen announcements from file."""
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                logger.info(f"Loaded storage from {self.path}")
            except Exception as e:
                logger.error(f"Error loading storage: {e}")
                self.data = {}
        else:
            self.data = {}
            self._save()
    
    def _save(self):
        """Save last seen announcements to file."""
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving storage: {e}")
    
    def get_last_seen(self, faculty_key: str) -> Optional[str]:
        """Get the last seen announcement title for a faculty."""
        return self.data.get(faculty_key)
    
    def set_last_seen(self, faculty_key: str, title: str):
        """Set the last seen announcement title for a faculty."""
        self.data[faculty_key] = title
        self._save()


def get_latest_announcement(url: str) -> Optional[Dict]:
    """
    Get the latest announcement from a faculty page.
    
    Returns:
        Dict with 'title', 'link', 'date' or None if no announcement found.
    """
    announcements = fetch_announcements(url, max_items=1)
    if announcements:
        return announcements[0]
    return None


def check_faculty(faculty_key: str, faculty_info: Dict, storage: MonitorStorage) -> bool:
    """
    Check a faculty for new announcements.
    
    Args:
        faculty_key: Faculty identifier (e.g., "ft", "fse")
        faculty_info: Dict with 'name' and 'url'
        storage: MonitorStorage instance
    
    Returns:
        True if a new announcement was found and sent, False otherwise.
    """
    url = faculty_info["url"]
    name = faculty_info["name"]
    
    try:
        logger.info(f"Checking {name} ({faculty_key})...")
        
        # Get the latest announcement
        latest = get_latest_announcement(url)
        
        if not latest:
            logger.debug(f"No announcements found for {faculty_key}")
            return False
        
        latest_title = latest.get("title", "").strip()
        last_seen_title = storage.get_last_seen(faculty_key)
        
        # Check if this is a new announcement
        if last_seen_title and latest_title == last_seen_title:
            logger.debug(f"No new announcement for {faculty_key} (same as last seen)")
            return False
        
        # New announcement found!
        logger.info(f"🆕 New announcement found for {faculty_key}: {latest_title[:50]}...")
        
        # Update last seen
        storage.set_last_seen(faculty_key, latest_title)
        
        # Send notification
        send_notification(faculty_key, name, latest)
        
        return True
        
    except Exception as e:
        logger.error(f"Error checking {faculty_key}: {e}", exc_info=True)
        return False


def send_notification(faculty_key: str, faculty_name: str, announcement: Dict):
    """
    Send a Telegram notification about a new announcement.
    
    Args:
        faculty_key: Faculty identifier
        faculty_name: Faculty display name
        announcement: Dict with 'title', 'link', 'date'
    """
    try:
        title = announcement.get("title", "N/A")
        link = announcement.get("link", "")
        date = announcement.get("date", "N/A")
        
        message = f"🆕 إعلان جديد من {faculty_name}\n\n"
        message += f"Title: {title}\n"
        message += f"Date: {date}\n"
        if link:
            message += f"Link: {link}\n"
        
        bot.send_message(
            int(TELEGRAM_USER_ID),
            message,
            disable_web_page_preview=False
        )
        
        logger.info(f"✅ Notification sent for {faculty_key}")
        
    except Exception as e:
        logger.error(f"Error sending notification for {faculty_key}: {e}", exc_info=True)


def main():
    """Main monitoring loop."""
    storage = MonitorStorage()
    
    logger.info("=" * 60)
    logger.info("Starting announcement monitor")
    logger.info(f"Monitoring {len(FACULTIES)} faculties")
    logger.info(f"Check interval: {CHECK_INTERVAL} seconds ({CHECK_INTERVAL // 60} minutes)")
    logger.info(f"Telegram user ID: {TELEGRAM_USER_ID}")
    logger.info("=" * 60)
    
    # Send startup notification
    try:
        bot.send_message(
            int(TELEGRAM_USER_ID),
            f"✅ Announcement monitor started!\n\n"
            f"Monitoring {len(FACULTIES)} faculties every {CHECK_INTERVAL // 60} minutes."
        )
    except Exception as e:
        logger.warning(f"Could not send startup notification: {e}")
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            logger.info(f"\n{'=' * 60}")
            logger.info(f"Check iteration #{iteration}")
            logger.info(f"{'=' * 60}\n")
            
            new_count = 0
            
            # Check each faculty
            for faculty_key, faculty_info in FACULTIES.items():
                if check_faculty(faculty_key, faculty_info, storage):
                    new_count += 1
                
                # Small delay between faculty checks to avoid overwhelming the server
                time.sleep(2)
            
            logger.info(f"\nIteration #{iteration} complete. Found {new_count} new announcement(s).")
            logger.info(f"Next check in {CHECK_INTERVAL // 60} minutes...\n")
            
            # Wait before next check
            time.sleep(CHECK_INTERVAL)
            
    except KeyboardInterrupt:
        logger.info("\nShutting down monitor (KeyboardInterrupt)...")
        try:
            bot.send_message(
                int(TELEGRAM_USER_ID),
                "⏹️ Announcement monitor stopped."
            )
        except:
            pass
    except Exception as e:
        logger.error(f"Fatal error in main loop: {e}", exc_info=True)
        try:
            bot.send_message(
                int(TELEGRAM_USER_ID),
                f"❌ Monitor error: {str(e)}"
            )
        except:
            pass
        raise


if __name__ == "__main__":
    main()

