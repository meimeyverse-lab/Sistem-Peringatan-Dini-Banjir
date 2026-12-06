import requests
from getpass import getpass

token = getpass("Masukkan token bot Telegram: ")

url = f"https://api.telegram.org/bot{token}/getUpdates"

hasil = requests.get(url).json()

if hasil.get("ok") and hasil.get("result"):
    pesan = hasil["result"][-1]
    chat_id = pesan["message"]["chat"]["id"]

    print("Chat ID kamu:", chat_id)
else:
    print("Belum ada pesan yang terbaca.")
    print("Pastikan kamu sudah mengirim pesan ke bot.")