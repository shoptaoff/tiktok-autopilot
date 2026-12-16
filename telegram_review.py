import time
import requests

def telegram_api(token, method, payload=None, timeout=30):
    response = requests.post(
        f"https://api.telegram.org/bot{token}/{method}",
        json=payload or {},
        timeout=timeout,
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram API error: {method}")
    return data["result"]

def send_for_review(token, chat_id, text, timeout_seconds=900):
    """Send inline approval buttons and wait for a callback from this chat."""
    api = f"https://api.telegram.org/bot{token}"
    initial = telegram_api(token, "getUpdates", {"limit": 100, "timeout": 0})
    offset = max((u["update_id"] for u in initial), default=0) + 1
    keyboard = {
        "inline_keyboard": [[
            {"text": "✅ Me gusta", "callback_data": "video:yes"},
            {"text": "🔄 Prefiero otra", "callback_data": "video:another"},
            {"text": "❌ Cancelar", "callback_data": "video:cancel"},
        ]]
    }
    message = telegram_api(token, "sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "reply_markup": keyboard,
    })
    message_id = message["message_id"]
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        updates = telegram_api(token, "getUpdates", {
            "offset": offset, "limit": 100, "timeout": 15,
            "allowed_updates": ["callback_query"],
        }, timeout=25)
        for update in updates:
            offset = max(offset, update["update_id"] + 1)
            query = update.get("callback_query")
            if not query:
                continue
            data = query.get("data", "")
            callback_message = query.get("message", {})
            if callback_message.get("chat", {}).get("id") != chat_id:
                continue
            if callback_message.get("message_id") != message_id:
                continue
            telegram_api(token, "answerCallbackQuery", {
                "callback_query_id": query["id"],
                "text": {
                    "video:yes": "¡Perfecto! Continúo con el vídeo.",
                    "video:another": "Buscando una idea diferente…",
                    "video:cancel": "Vídeo cancelado.",
                }.get(data, "Opción recibida."),
            })
            if data in ("video:yes", "video:another", "video:cancel"):
                return data.split(":")[1]
    telegram_api(token, "sendMessage", {
        "chat_id": chat_id,
        "text": "⌛ No he recibido tu elección en 15 minutos. He detenido esta ejecución; puedes lanzar otra cuando quieras.",
    })
    return "timeout"
