import os
import requests
import logging
import time
import argparse

# --- 1. PORTABILITY SETUP ---
# This finds the folder where this script lives, so it works on any computer.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(BASE_DIR, "Monitor.log")
URLS_PATH = os.path.join(BASE_DIR, "urls.txt")

# --- 2. LOGGING SETUP ---
logging.basicConfig(
    level=logging.INFO,
    filename=LOG_PATH,
    format="%(asctime)s %(levelname)s %(message)s"
)

# --- 3. ENVIRONMENT VARIABLES ---
# These must be set in your terminal or Crontab
TG_TOKEN = os.getenv("TG_BOT_TOKEN")
CHAT_ID = os.getenv("TG_CHAT_ID")

# --- 4. THE TELEGRAM SPECIALIST ---
def send_telegram_alert(message: str) -> None:
    if not TG_TOKEN or not CHAT_ID:
        logging.error("Missing TG Token or Chat ID in Environment Variables.")
        return
    
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    
    try:
        # Fixed the comma and added timeout to prevent hanging
        r = requests.post(url, data=payload, timeout=10)
        if r.status_code != 200:
            logging.error(f"Telegram API Error: {r.status_code} {r.text}")
    except Exception as e:
        logging.error(f"Failed to reach Telegram: {e}")

# --- 5. THE MONITOR SPECIALIST ---
def check_website(url, timeout_val=5):
    try:
        start = time.time()
        # allow_redirects=True ensures we follow the site if it moves
        response = requests.get(url, timeout=timeout_val, allow_redirects=True)
        duration = time.time() - start
        status = response.status_code

        if status >= 500:
            msg = f"🔥 SERVER DOWN: {url} (Status: {status})"
            logging.error(msg)
            send_telegram_alert(msg)
        elif status >= 400:
            msg = f"⚠️ ALERT: {url} returned {status}"
            logging.warning(msg)
            send_telegram_alert(msg)
        else:
            # Everything is fine
            logging.info(f"✅ OK: {url} | {status} | {duration:.2f}s")
            
    except requests.exceptions.Timeout:
        msg = f"⏳ TIMEOUT: {url} failed to respond within {timeout_val}s"
        logging.error(msg)
        send_telegram_alert(msg)
    except Exception as e:
        # Catches DNS issues, SSL issues, or total connection failures
        msg = f"❌ CRASH: {url} is unreachable. Reason: {type(e).__name__}"
        logging.error(msg)
        send_telegram_alert(msg)

# --- 6. THE MANAGER (MAIN) ---
def main():
    parser = argparse.ArgumentParser(description="Hasan's Professional Website Monitor")
    
    # CLI Options
    parser.add_argument("--url", help="Check a single URL immediately")
    parser.add_argument("--urls", default=URLS_PATH, help="Path to your URLs list file")
    parser.add_argument("--timeout", type=int, default=5, help="Seconds to wait before timing out")
    
    args = parser.parse_args()

    # Decision Logic
    if args.url:
        print(f"🎯 Manual Mode: Testing single target: {args.url}")
        check_website(args.url, timeout_val=args.timeout)
        print("Done. Check logs or Telegram for results.")
    else:
        if os.path.exists(args.urls):
            print(f"🤖 Monitor Active: Using {args.urls}")
            with open(args.urls, "r") as f:
                targets = [line.strip() for line in f if line.strip()]
            
            print(f"🔍 Checking {len(targets)} targets...")
            for target in targets:
                check_website(target, timeout_val=args.timeout)
            print("🏁 All checks finished.")
        else:
            print(f"❌ Error: The file '{args.urls}' was not found.")

# --- 7. THE SECURITY GATE ---
if __name__ == "__main__":
    main()
