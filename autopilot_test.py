import os
import sys
import requests

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]

TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"


def telegram(method, payload=None):
    response = requests.post(f"{TELEGRAM_API}/{method}", json=payload or {}, timeout=30)
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram API error in {method}")
    return data["result"]


def main():
    # Use the latest message sent to the bot to discover the destination chat.
    updates = telegram("getUpdates", {"limit": 20, "timeout": 0})
    messages = [
        item.get("message") or item.get("edited_message")
        for item in updates
        if item.get("message") or item.get("edited_message")
    ]
    if not messages:
        raise RuntimeError("No encuentro ningún mensaje. Abre tu bot en Telegram y pulsa Start o envíale /start.")

    chat_id = messages[-1]["chat"]["id"]
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": "🤖 TikTok Autopilot: estoy comprobando la conexión con Gemini..."
    })

    headers = {"Content-Type": "application/json"}
    params = {"key": GEMINI_API_KEY}
    body = {
        "contents": [{
            "parts": [{
                "text": "Responde en español con una frase breve: confirma que Gemini está conectado y que TikTok Autopilot puede empezar a preparar guiones."
            }]
        }]
    }

    response = requests.post(GEMINI_URL, params=params, headers=headers, json=body, timeout=60)
    if not response.ok:
        raise RuntimeError(f"Gemini devolvió HTTP {response.status_code}: {response.text[:500]}")
    data = response.json()
    answer = data["candidates"][0]["content"]["parts"][0]["text"].strip()

    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": "✅ Conexión con Gemini correcta.\n\n" + answer
    })
    print("Prueba completada correctamente.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # Never print credentials; only the error message is logged.
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
