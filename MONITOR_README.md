# Announcement Monitor

This script automatically monitors all faculty pages from University of El Oued and sends you Telegram notifications when new announcements appear.

## Features

- ✅ Monitors 8 faculty pages automatically
- ✅ Detects announcements containing "اعلان" or "إعلان"
- ✅ Sends Telegram notifications for new announcements
- ✅ Stores last seen announcements to avoid duplicates
- ✅ Configurable check interval
- ✅ Clean, structured code

## Setup

### 1. Get Your Telegram User ID

1. Open Telegram and search for `@userinfobot`
2. Start a conversation with the bot
3. It will send you your user ID (a number like `123456789`)
4. Copy this ID

### 2. Configure the Script

Edit `config.json` and add your Telegram user ID:

```json
{
  "TELEGRAM_TOKEN": "your_bot_token_here",
  "TELEGRAM_USER_ID": "123456789"
}
```

Or set environment variables:

```bash
export TELEGRAM_TOKEN="your_bot_token_here"
export TELEGRAM_USER_ID="123456789"
```

### 3. Optional: Configure Check Interval

By default, the script checks every 5 minutes (300 seconds).

To change this, set the `CHECK_INTERVAL` environment variable (in seconds):

```bash
export CHECK_INTERVAL=600  # Check every 10 minutes
```

Or edit `monitor.py` and change the default value.

## Usage

### Run Locally

```bash
python monitor.py
```

The script will:
1. Send you a startup notification
2. Check all 8 faculty pages
3. Send notifications for any new announcements
4. Wait for the check interval
5. Repeat indefinitely

### Stop the Monitor

Press `Ctrl+C` to stop the monitor gracefully.

## How It Works

1. **Initial Check**: On first run, it stores the latest announcement from each faculty as "last seen"
2. **Periodic Checks**: Every N minutes (default: 5), it checks all faculty pages
3. **Comparison**: Compares the latest announcement title with the stored "last seen" title
4. **Notification**: If different, sends a Telegram message with:
   - Faculty name
   - Announcement title
   - Date
   - Link
5. **Storage**: Updates the "last seen" announcement for that faculty

## Storage

The script creates a `monitor_storage.json` file to track last seen announcements:

```json
{
  "ft": "Last seen announcement title",
  "fse": "Another announcement title",
  ...
}
```

## Monitored Faculties

- FT - كلية التكنولوجيا
- FSNV - كلية علوم الطبيعة والحياة
- FLL - كلية الآداب واللغات
- FSECG - كلية العلوم الاقتصادية والتجارية والتسيير
- FSSH - كلية العلوم الاجتماعية والإنسانية
- FDSP - كلية الحقوق والعلوم السياسية
- FSE - كلية العلوم الدقيقة
- ISI - كلية العلوم الإسلامية

## Deployment

### For Local Development

Just run:
```bash
python monitor.py
```

### For Server Deployment (e.g., Render, Heroku)

1. Set environment variables in your hosting platform
2. Use a process manager like `systemd`, `supervisor`, or `pm2`
3. Or use the platform's built-in process management

Example with `systemd` (Linux):

```ini
[Unit]
Description=Telegram Announcement Monitor
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/bottelenot
ExecStart=/usr/bin/python3 /path/to/bottelenot/monitor.py
Restart=always
RestartSec=10
Environment="TELEGRAM_TOKEN=your_token"
Environment="TELEGRAM_USER_ID=your_user_id"
Environment="CHECK_INTERVAL=300"

[Install]
WantedBy=multi-user.target
```

## Troubleshooting

### No notifications received

1. Check that `TELEGRAM_USER_ID` is correct
2. Make sure your bot token is valid
3. Check the logs for errors

### Too many notifications

- The script only sends notifications when the **latest** announcement changes
- If a faculty updates multiple announcements, you'll only get notified about the newest one

### Script stops running

- Check network connectivity
- Check if the faculty websites are accessible
- Review the error logs

## Notes

- The script checks announcements containing "اعلان" or "إعلان" in the title
- Only the **latest** (first) announcement is compared
- The script waits 2 seconds between checking each faculty to avoid overwhelming the server
- All times are in seconds for the check interval


