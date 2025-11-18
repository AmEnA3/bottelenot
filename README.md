Telegram bot for University of El Oued faculties

Overview

This is a Telegram bot built with pyTelegramBotAPI (telebot) that lets users:
1. Choose their faculty from the University of El Oued using an inline keyboard.
2. Request the latest announcements from that faculty's page on-demand using the `/news` command.

The bot uses requests and BeautifulSoup to scrape faculty pages for announcements, displaying title, link, and date when available.

Quick start

1. Install dependencies (PowerShell):

```powershell
python -m pip install -r requirements.txt
```

2. Set your bot token as an environment variable in PowerShell (replace TOKEN):

```powershell
$env:TELEGRAM_TOKEN = 'TOKEN'
```

Or create a `config.json` next to `bot.py` with a `TELEGRAM_TOKEN` field:

```json
{"TELEGRAM_TOKEN": "YOUR_TOKEN"}
```

3. Update faculty URLs in `bot.py` under the `FACULTIES` mapping to point to the actual faculty announcement pages on https://www.univ-eloued.dz/ar/

4. Run the bot:

```powershell
python bot.py
```

## Commands

- `/start` — Choose your faculty from an inline keyboard (اختر كليتك)
- `/اعلانات` — Fetch and display the latest 4 announcements (Arabic command)
- `/news` — Fetch and display the latest 4 announcements (English command)
- `/myfaculty` — Show which faculty you have selected (اعرض كليتك)
- `/help` — Display available commands (اعرض المساعدة)

How it works

- When a user sends `/start`, an inline keyboard shows all 8 faculties (in Arabic).
- Clicking a faculty saves the choice in JSON storage (`data.json`).
- When a user sends `/news`, the bot fetches the faculty's announcement page, parses it with BeautifulSoup, and sends back a formatted list of recent announcements (title, link, date).
- All fetches are on-demand; no background polling occurs.

Customization

Faculty URLs and parsing

Edit the `FACULTIES` mapping in `bot.py`:

```python
FACULTIES = {
    "tech": {"name": "كلية التكنولوجيا", "url": "https://..."},
    ...
}
```

Replace the placeholder URLs with the real faculty announcement pages.

Parser tuning

The heuristic parser in `checker.py` looks for links on the page and attempts to extract dates. If the website has a stable HTML structure, you can customize `parse_announcements()` to use specific CSS selectors for more accuracy.

Error handling

- Network errors (timeout, connection failure) are caught and logged; users see a friendly message.
- Invalid or missing faculties are handled gracefully.
- JSON storage is atomic (uses temp file + rename) to prevent corruption.

Files

- `bot.py` — main bot logic, handlers for /start, /news, /myfaculty, /help
- `checker.py` — on-demand fetcher and parser (no background thread)
- `storage.py` — thread-safe JSON storage for user subscriptions
- `config.json` — bot token (created manually or via env var)
- `data.json` — runtime storage for user selections (auto-created)
- `requirements.txt` — dependencies
- `README.md` — this file

Notes

- The placeholder URLs are placeholders only. Update them to the real faculty announcement pages for the bot to work properly.
- Storage is local JSON; for large-scale deployments, consider a database.
- The parser is heuristic; if the site changes structure, update `parse_announcements()`.

