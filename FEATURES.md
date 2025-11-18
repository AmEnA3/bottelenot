# Telegram Bot Features - University of El Oued

## Overview
A clean, well-commented Telegram bot for the University of El Oued that allows users to:
1. Select their faculty via an inline keyboard
2. Fetch the latest 4 announcements on-demand
3. View formatted announcements with titles, links, and dates

---

## Features Implemented

### ✅ Faculty Selection (`/start`)
- Shows inline keyboard with 8 faculties from the University of El Oued
- All faculty names displayed in Arabic
- Each faculty linked to its official page URL
- User selection stored in JSON file (`data.json`)

**Faculties:**
1. كلية التكنولوجيا (FT) → https://faculty.univ-eloued.dz/faculty/ft
2. كلية علوم الطبيعة والحياة (FSNV) → https://faculty.univ-eloued.dz/faculty/fsnv
3. كلية الآداب واللغات (FLL) → https://faculty.univ-eloued.dz/faculty/fll
4. كلية العلوم الاقتصادية والتجارية والتسيير (FSECG) → https://faculty.univ-eloued.dz/faculty/fsecg
5. كلية العلوم الاجتماعية والإنسانية (FSSH) → https://faculty.univ-eloued.dz/faculty/fssh
6. كلية الحقوق والعلوم السياسية (FDSP) → https://faculty.univ-eloued.dz/faculty/fdsp
7. كلية العلوم الدقيقة (FSE) → https://faculty.univ-eloued.dz/faculty/fse
8. كلية العلوم الإسلامية (ISI) → https://faculty.univ-eloued.dz/faculty/isi

### ✅ Announcements Fetcher (`/news`)
- Fetches exactly **4 latest announcements** from selected faculty
- On-demand fetching (no background loops)
- Extracts:
  - **Title** of announcement
  - **Link** to announcement (clickable in Telegram)
  - **Date** if available
- Beautiful formatting with emojis and HTML tags
- Handles all error cases gracefully

### ✅ Web Scraping (`checker.py`)
**`fetch_announcements(url, max_items=4)`**
- Uses `requests` with realistic User-Agent header
- Proper UTF-8 encoding for Arabic text
- Timeout handling (15 seconds)
- Connection error handling
- HTTP error handling

**`parse_announcements(html, base_url)`**
- Multiple selector strategies (semantic HTML, common class names, ARIA roles)
- Fallback to generic link extraction
- URL normalization (relative → absolute)
- Duplicate removal

**`extract_announcement_from_item(item, base_url)`**
- Extracts title, link, and date from individual HTML elements
- Smart title filtering (min 5 chars)
- Date extraction from multiple sources (time elements, data-attributes, regex patterns)

**`extract_date(element)`**
- Looks for `<time>` elements
- Checks for `data-date` attributes
- Regex pattern matching: DD/MM/YYYY, DD-MM-YYYY, etc.

### ✅ Storage (`storage.py`)
- Thread-safe JSON storage with RLock
- Atomic file operations (temp file + rename)
- User → Faculty mapping
- Auto-creation of `data.json`
- Corruption prevention with `.bak` fallback

### ✅ Bot Handlers (`bot.py`)
- `/start` — Select faculty
- `/news` — Fetch 4 latest announcements
- `/myfaculty` — Show current selection
- `/help` — List commands
- Callback handlers for inline keyboard buttons
- Error handling with user-friendly messages

### ✅ Error Handling
- Network timeouts → logged, user informed
- Connection errors → logged, user informed
- HTTP errors (404, 500, etc.) → handled gracefully
- Malformed HTML → fallback parsing
- Invalid user selection → error message
- Telegram API errors → fallback to plain text format

---

## Code Quality

### Documentation
- Every function has docstrings
- Inline comments explaining logic
- Clear variable names
- Logging at INFO and DEBUG levels

### Error Handling
```python
# Network errors handled individually
try:
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
except requests.exceptions.Timeout:
    # Handle timeout
except requests.exceptions.ConnectionError:
    # Handle connection error
except requests.exceptions.HTTPError:
    # Handle HTTP error
except Exception:
    # Handle unexpected errors
```

### Robustness
- Multiple selector strategies for parsing
- Fallback parsing if primary selectors fail
- URL normalization with `urljoin`
- Limit on fallback link extraction (prevent spam)
- Encoding explicitly set to UTF-8

---

## Files Structure

```
bottelenot/
├── bot.py                 # Main bot logic (120 lines)
├── checker.py             # Web scraper & parser (230 lines)
├── storage.py             # JSON storage (60 lines)
├── config.json            # Bot token (created by user)
├── data.json              # User data (auto-created)
├── requirements.txt       # Dependencies
├── README.md              # Setup instructions
└── FEATURES.md            # This file
```

---

## Usage Examples

### 1. User selects faculty
```
User: /start
Bot: Shows inline keyboard with 8 faculties
User: Clicks "كلية التكنولوجيا (FT)"
Bot: ✅ تم تسجيل اختياراتك: كلية التكنولوجيا (FT)
```

### 2. User requests announcements
```
User: /news
Bot: [Shows typing indicator]
Bot: 📢 أحدث الإعلانات من كلية التكنولوجيا (FT)
     (4 إعلانات)
     ─────────────────────────────────
     
     1️⃣ عنوان الإعلان الأول
        📅 12/11/2025
        🔗 اضغط هنا
     
     [2️⃣, 3️⃣, 4️⃣ follow...]
```

### 3. Connection error
```
User: /news
Bot: [Shows typing indicator]
Bot: 📭 لم نجد إعلانات في كلية التكنولوجيا (FT)
     حاول لاحقاً.
[Error logged: "Connection error fetching https://faculty.univ-eloued.dz/faculty/ft"]
```

---

## Configuration

### Environment Setup
```powershell
$env:TELEGRAM_TOKEN = 'YOUR_BOT_TOKEN'
python bot.py
```

Or use `config.json`:
```json
{"TELEGRAM_TOKEN": "YOUR_BOT_TOKEN"}
```

### Customization
Edit `FACULTIES` in `bot.py` to:
- Change faculty URLs
- Add/remove faculties
- Update faculty names

---

## Dependencies
- `pyTelegramBotAPI==4.12.0` — Telegram bot API
- `requests>=2.28.0` — HTTP client
- `beautifulsoup4>=4.12.2` — HTML parser
- `lxml>=4.9.0` — XML/HTML parser backend

---

## Testing Checklist
- ✅ Bot starts without errors
- ✅ `/start` displays faculty keyboard
- ✅ Faculty selection saves to storage
- ✅ `/news` fetches and displays 4 announcements
- ✅ `/myfaculty` shows saved selection
- ✅ `/help` displays commands
- ✅ Network errors handled gracefully
- ✅ HTML parsing works for multiple faculty page structures

---

## Future Enhancements (Optional)
- Add `/news 8` to fetch 8 announcements (customizable count)
- Database instead of JSON for scalability
- Caching to avoid re-fetching same page within 5 minutes
- Admin command to set custom scraping selectors per faculty
- Scheduled daily digest emails
- Keyword filtering ("exam", "deadline", etc.)
- Search functionality across all faculties
