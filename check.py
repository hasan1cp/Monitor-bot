import os
import requests
import logging
import time
import argparse

# --- PATH SETUP ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(BASE_DIR, "Monitor.log")
URLS_PATH = os.path.join(BASE_DIR, "urls.txt")

logging.basicConfig(
    level=logging.INFO,
    filename=LOG_PATH,
    format="%(asctime)s %(levelname)s %(message)s"
)

tg_token = os.getenv("TG_BOT_TOKEN")
chat_id = os.getenv("TG_CHAT_ID")

# --- SPECIALISTS ---
def send(message: str) -> None:
    if not tg_token or not chat_id:
        logging.error("Missing TG Token or Chat id")
        return
    url = f"https://api.telegram.org/bot{tg_token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    try:
       
        r = requests.post(url, data=payload, timeout=10) 
        if r.status_code != 200:
            logging.error(f"Telegram failed: {r.status_code} {r.text}")
    except Exception as e:
        logging.error(f"Telegram exception as {e}")

def check_website(url, timeout_val=5): 
    try:
        start = time.time()
        response = requests.get(url, timeout=timeout_val)
        status = response.status_code
        duration = time.time() - start
        
        if status == 429:
            msg = f" Warning Rate limited: {url} status: {status}"
            logging.warning(msg)
        elif status >= 400:
            msg = f"Alert : {url} returned: {status}"
            logging.warning(msg)
            send(msg)
        else:
            msg = f"ok {url}-{status} - {duration:.2f}s"
            logging.info(msg) 
    except Exception as e:
        msg = f"the site seems down: {url} and reason: {e}"
        logging.error(msg)
        send(msg)

# --- MANAGER ---
def main():
    parser = argparse.ArgumentParser(description="Monitor Pro")
    parser.add_argument("--url", help="Check one url only")
    parser.add_argument("--urls", default=URLS_PATH, help="Path to urls file")
    parser.add_argument("--timeout", type=int, default=5, help="Timeout in seconds")
    
    args = parser.parse_args()

    if args.url:
        print(f"Manual mode: Checking {args.url}")
        check_website(args.url, timeout_val=args.timeout)
    else:
        if os.path.exists(args.urls):
            print(f"Automatic mode: Checking {args.urls}")
            with open(args.urls, "r") as f:
                urls = [line.strip() for line in f if line.strip()]
            for url in urls:
                check_website(url, timeout_val=args.timeout)
        else:
            print(f"Error: {args.urls} file is missing")

if __name__ == "__main__":
    main()
