# Monitor Bot (Website Uptime + Telegram Alerts)

A simple Python monitoring script that checks a list of URLs, logs results, and sends Telegram alerts when a site is down or returns an error status.

## Features
- Reads URLs from `urls.txt`
- Checks HTTP status code + response time
- Logs to `Monitor.log`
- Telegram alerts for:
  - DOWN (request failed)
  - Alert statuses (>= 400)
  - Rate limited (429) logged as warning

## Requirements
- Python 3.x

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
Telegram configuration (environment variables)

Set these before running:

export TG_BOT_TOKEN="YOUR_BOT_TOKEN"
export TG_CHAT_ID="YOUR_CHAT_ID"
Usage
python3 check.py
Notes

Do NOT commit your bot token to GitHub.

Add your target sites to urls.txt (one URL per line).
