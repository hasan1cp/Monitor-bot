import os
import requests
import logging
import time


logging.basicConfig(
level= logging.INFO,
filename= "Monitor.log",
format="%(asctime)s %(levelname)s %(message)s"
)

tg_token = os.getenv("TG_BOT_TOKEN")
chat_id  = os.getenv("TG_CHAT_ID")

def send(message: str) -> None:
	if  not tg_token or not chat_id:
		logging.error("Missing TG Token or Chat  id")
		return
	url = f"https://api.telegram.org/bot{tg_token}/sendMessage"
	payload ={"chat_id": chat_id, "text": message}
	try:
		r = requests.post(url, data=payload)
		if r.status_code != 200:
			logging.error(f"Telegram failed: {r.status_code} {r.txt}")
	except Exception as e:
		logging.error(f"Telegram exception as {e}")




urls = []
with open("urls.txt", "r") as f:
	urls = [line.strip() for line in f if line.strip()]



for url in urls:
	try:
		start = time.time()
		response = requests.get(url, timeout=10)
		status = response.status_code
		end = time.time()
		duration = end - start
		if  status  == 429:
			msg = f" Warning Rate limited: {url} status: {status}"
			logging.warning(msg)
		elif status >= 400:
			msg = f"Alert  : {url}  returned: {status}"
			logging.warning(msg)
			send(msg)

		else:
			msg = f"ok {url}-{status} - {duration:.2f}s"
			logging.info(msg) 
	except Exception as e:
		msg = f"the site seems down: {url} and  reason: {e}"
		logging.error(msg)
		send(msg)

