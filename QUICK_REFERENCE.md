# Quick Reference - Telegram Bot Commands

## Available Commands

### 1. `/start` - Select Faculty
**Usage:** Send `/start` to see the faculty selection keyboard.
- Shows 8 faculties from University of El Oued
- All names in Arabic with faculty codes
- Click any faculty to select it
- Selection is saved automatically

**Faculties:**
- كلية التكنولوجيا (FT)
- كلية علوم الطبيعة والحياة (FSNV)
- كلية الآداب واللغات (FLL)
- كلية العلوم الاقتصادية والتجارية والتسيير (FSECG)
- كلية العلوم الاجتماعية والإنسانية (FSSH)
- كلية الحقوق والعلوم السياسية (FDSP)
- كلية العلوم الدقيقة (FSE)
- كلية العلوم الإسلامية (ISI)

---

### 2. `/اعلانات` - Get Latest Announcements (Arabic Command)
**Usage:** Send `/اعلانات` to fetch the latest 4 announcements.

**What it does:**
- Fetches last 4 announcements from your selected faculty
- Shows: Title, Link, Date
- Formatted with emojis for easy reading
- Each link is clickable in Telegram

**Example Output:**
```
📢 أحدث الإعلانات من كلية التكنولوجيا (FT)
(4 إعلانات)
─────────────────────────────────────────

1️⃣ عنوان الإعلان الأول
   📅 12/11/2025
   🔗 اضغط هنا

2️⃣ عنوان الإعلان الثاني
   📅 11/11/2025
   🔗 اضغط هنا

[3️⃣ و 4️⃣ تتبع...]
```

**Requirements:**
- Must have selected a faculty first (use `/start`)
- Will show error if faculty not selected

---

### 3. `/news` - Get Latest Announcements (English Command)
**Usage:** Send `/news` to fetch the latest 4 announcements.

**Identical to `/اعلانات`** but in English command name.

---

### 4. `/myfaculty` - View Selected Faculty
**Usage:** Send `/myfaculty` to see your current selection.

**Example Response:**
```
اختيارك الحالي: كلية التكنولوجيا (FT)
```

**If no faculty selected:**
```
❌ لم تحدد كلية بعد. استخدم /start لاختيار الكلية.
```

---

### 5. `/help` - Show All Commands
**Usage:** Send `/help` to display all available commands.

---

## Workflow Example

### Step 1: Select Faculty
```
User: /start
Bot: [Shows keyboard with 8 faculties]
User: [Clicks "كلية التكنولوجيا (FT)"]
Bot: ✅ تم تسجيل اختياراتك: كلية التكنولوجيا (FT)
```

### Step 2: View Announcements
```
User: /اعلانات
Bot: [Shows typing indicator]
Bot: [Sends 4 latest announcements with titles, links, dates]
```

### Step 3: Check Selection
```
User: /myfaculty
Bot: اختيارك الحالي: كلية التكنولوجيا (FT)
```

### Step 4: Change Faculty
```
User: /start
Bot: [Shows keyboard again]
User: [Clicks different faculty]
Bot: ✅ تم تسجيل اختياراتك: [New Faculty]
```

---

## Error Handling

### No Faculty Selected
```
User: /اعلانات
Bot: ❌ لم تحدد كلية بعد.
     استخدم /start لاختيار الكلية.
```

### Network Error
```
User: /اعلانات
Bot: [Shows typing...]
Bot: 📭 لم نجد إعلانات في [Faculty Name]
     حاول لاحقاً.
[Error logged: "Connection error fetching https://faculty.univ-eloued.dz/faculty/ft"]
```

### No Announcements Found
```
User: /اعلانات
Bot: [Shows typing...]
Bot: 📭 لم نجد إعلانات في [Faculty Name]
     حاول لاحقاً.
```

---

## Faculty URLs

| Faculty | Code | URL |
|---------|------|-----|
| كلية التكنولوجيا | FT | https://faculty.univ-eloued.dz/faculty/ft |
| كلية علوم الطبيعة والحياة | FSNV | https://faculty.univ-eloued.dz/faculty/fsnv |
| كلية الآداب واللغات | FLL | https://faculty.univ-eloued.dz/faculty/fll |
| كلية العلوم الاقتصادية والتجارية والتسيير | FSECG | https://faculty.univ-eloued.dz/faculty/fsecg |
| كلية العلوم الاجتماعية والإنسانية | FSSH | https://faculty.univ-eloued.dz/faculty/fssh |
| كلية الحقوق والعلوم السياسية | FDSP | https://faculty.univ-eloued.dz/faculty/fdsp |
| كلية العلوم الدقيقة | FSE | https://faculty.univ-eloued.dz/faculty/fse |
| كلية العلوم الإسلامية | ISI | https://faculty.univ-eloued.dz/faculty/isi |

---

## Features

✅ **On-Demand Fetching** — No background loops, fetch only when requested  
✅ **Arabic & English** — Commands in both languages  
✅ **Smart Parsing** — Multiple HTML selectors to find announcements  
✅ **Error Handling** — Graceful timeout and connection error handling  
✅ **UTF-8 Support** — Proper encoding for Arabic text  
✅ **Persistent Storage** — User choices saved in JSON  
✅ **Clickable Links** — Direct links to announcements  
✅ **Formatted Output** — Emojis and HTML formatting  

---

## Technical Notes

- **Language:** Python 3.8+
- **Dependencies:** telebot, requests, beautifulsoup4, lxml
- **Storage:** JSON file (`data.json`)
- **Update Frequency:** Real-time (fetched on-demand)
- **No Database:** File-based storage, suitable for small to medium deployments
- **Timeout:** 15 seconds per fetch
- **Max Announcements:** 4 per request

---

## Troubleshooting

**Q: Command not recognized?**
A: Make sure you're using the correct command. For announcements:
   - `/اعلانات` (Arabic) or `/news` (English)

**Q: No announcements showing?**
A: 
   1. Make sure you've selected a faculty (`/start`)
   2. Check your internet connection
   3. The faculty page might be down; try again later

**Q: Bot not responding?**
A: 
   1. Check your internet connection
   2. Verify TELEGRAM_TOKEN is set correctly
   3. Restart the bot: `python bot.py`

**Q: How to change faculty?**
A: Send `/start` again and select a different faculty.

---

## Support

For issues or feature requests, check:
- `bot.py` — Main bot logic
- `checker.py` — Web scraper and parser
- `storage.py` — User data storage
- Logs in terminal for error details
