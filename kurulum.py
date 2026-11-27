"""Telegram botunu bağlar: anahtarı sorar, sohbet numaranı bulur, deneme mesajı yollar."""
import json
import sys
import time
from pathlib import Path

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

GIZLI = Path(__file__).resolve().parent / "gizli.json"

print("1) Telegram'da @BotFather'a /newbot yaz, isim ver. Sana uzun bir anahtar verecek.")
token = input("2) O anahtarı buraya yapıştır ve Enter'a bas: ").strip()
api = f"https://api.telegram.org/bot{token}"

r = requests.get(f"{api}/getMe", timeout=20).json()
if not r.get("ok"):
    sys.exit("Anahtar hatalı görünüyor. Tekrar dene.")
ad = r["result"]["username"]
print(f"\nBot bulundu: @{ad}")
print(f"3) Telefonda Telegram'da @{ad} botunu aç, Başlat'a bas ve 'merhaba' yaz.")
print("   Bekliyorum (en fazla 3 dakika)...")

sohbet = None
for _ in range(36):
    g = requests.get(f"{api}/getUpdates", timeout=20).json()
    for u in g.get("result", []):
        m = u.get("message") or {}
        if m.get("chat", {}).get("id"):
            sohbet = m["chat"]["id"]
    if sohbet:
        break
    time.sleep(5)
if not sohbet:
    sys.exit("Mesaj gelmedi. Bota yazdığından emin ol ve tekrar çalıştır.")

requests.post(f"{api}/sendMessage", timeout=20,
              data={"chat_id": sohbet, "text": "✅ SSD botu bağlandı. İndirim olunca buradan haber vereceğim."})
GIZLI.write_text(json.dumps({"TELEGRAM_TOKEN": token, "TELEGRAM_CHAT_ID": str(sohbet)}), encoding="utf-8")
print("\nTamam! Telefonuna deneme mesajı gitti.")
print("Bilgiler bu bilgisayarda gizli.json dosyasına kaydedildi (GitHub'a yüklenmez).")
print("\nGitHub'a eklemen gereken 2 değer:")
print(f"  TELEGRAM_TOKEN   = (az önce yapıştırdığın anahtar)")
print(f"  TELEGRAM_CHAT_ID = {sohbet}")
