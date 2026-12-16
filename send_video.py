import os
import sys
import requests

token = os.environ["TELEGRAM_BOT_TOKEN"]
api = f"https://api.telegram.org/bot{token}"

updates_response = requests.get(f"{api}/getUpdates", params={"limit": 50, "timeout": 0}, timeout=30)
updates_response.raise_for_status()
updates = updates_response.json().get("result", [])
messages = [u.get("message") or u.get("edited_message") for u in updates if u.get("message") or u.get("edited_message")]
if not messages:
    raise RuntimeError("No encuentro el chat de Telegram. Abre el bot y envíale /start.")
chat_id = messages[-1]["chat"]["id"]

video_path = "out/tiktok-demo.mp4"
if not os.path.exists(video_path):
    raise FileNotFoundError(video_path)
size = os.path.getsize(video_path)
if size > 50 * 1024 * 1024:
    requests.post(f"{api}/sendMessage", json={"chat_id": chat_id, "text": "El vídeo se ha generado, pero supera el límite de 50 MB de Telegram. Puedes descargarlo desde el artefacto de GitHub Actions."}, timeout=30).raise_for_status()
    sys.exit(0)

with open(video_path, "rb") as video:
    response = requests.post(
        f"{api}/sendVideo",
        data={"chat_id": chat_id, "caption": "🎬 Tu primer vídeo de prueba de TikTok Autopilot (30 s)."},
        files={"video": ("tiktok-demo.mp4", video, "video/mp4")},
        timeout=120,
    )
response.raise_for_status()
if not response.json().get("ok"):
    raise RuntimeError("Telegram no pudo enviar el vídeo.")
print("Vídeo enviado correctamente a Telegram.")
