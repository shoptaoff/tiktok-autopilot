import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import requests
from telegram_review import send_for_review

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
TRENDS_RSS = "https://trends.google.com/trending/rss?geo=ES"


def telegram(method, payload=None):
    response = requests.post(f"{TELEGRAM_API}/{method}", json=payload or {}, timeout=30)
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram API error in {method}")
    return data["result"]


def get_chat_id():
    saved = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if saved:
        return int(saved)
    updates = telegram("getUpdates", {"limit": 50, "timeout": 0})
    messages = [
        item.get("message") or item.get("edited_message")
        for item in updates
        if item.get("message") or item.get("edited_message")
    ]
    if not messages:
        raise RuntimeError("Falta TELEGRAM_CHAT_ID en GitHub Secrets. Añade tu ID de chat para no depender de mensajes pendientes.")
    return messages[-1]["chat"]["id"]


def get_trends():
    response = requests.get(
        TRENDS_RSS,
        headers={"User-Agent": "Mozilla/5.0 TikTokAutopilot/1.0"},
        timeout=30,
    )
    response.raise_for_status()
    root = ET.fromstring(response.content)
    items = root.findall("./channel/item")
    trends = []
    for item in items[:25]:
        title = (item.findtext("title") or "").strip()
        traffic = ""
        for child in item:
            if child.tag.endswith("approx_traffic"):
                traffic = (child.text or "").strip()
                break
        if title:
            trends.append({"topic": title, "approx_traffic": traffic or "no indicado"})
    if not trends:
        raise RuntimeError("Google Trends no ha devuelto tendencias en este momento.")
    return trends


def ask_gemini(trends, rejected=None):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    prompt = f"""
Eres el responsable editorial de una cuenta española de TikTok que publica vídeos cortos
100% creados con IA. Fecha UTC: {today}.
Analiza esta lista de tendencias de Google Trends España como señales de actualidad
(no afirmes que son tendencias internas de TikTok ni inventes métricas):
{trends}
PROPUESTAS QUE EL USUARIO YA HA RECHAZADO EN ESTA SESIÓN (NO REPETIR):
{rejected or []}
Si el usuario rechazó una idea, elige otra de un contexto completamente distinto.

Elige la oportunidad más adecuada para un vídeo de TikTok de 30-45 segundos.
Prioriza: interés amplio, posibilidad de contarlo visualmente con escenas generadas por IA,
gancho inmediato, potencial de retención y seguridad factual. Descarta tragedias recientes,
desinformación, consejos médicos/financieros y temas que requieran especulación.
Adapta el estilo visual a la tendencia: elige entre cinematográfico realista, animación 3D
o surrealista; no uses siempre el mismo estilo.

Responde en español con esta estructura clara:
TENDENCIA ELEGIDA:
POR QUÉ AHORA:
FORMATO VISUAL:
GANCHO (primeros 2 segundos):
GUION DE VOZ (30-45 segundos):
PLAN DE 6 ESCENAS: para cada escena indica qué se ve y un prompt visual detallado
para generar esa escena con IA. Mantén coherencia de personajes y estética.
TEXTO EN PANTALLA:
DESCRIPCIÓN:
5-7 HASHTAGS:
FUENTES/VERIFICACIONES NECESARIAS:
No inventes hechos, cifras ni fuentes. Si la tendencia es ambigua, dilo y propón una alternativa.
"""
    response = requests.post(
        GEMINI_URL,
        params={"key": GEMINI_API_KEY},
        headers={"Content-Type": "application/json"},
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=90,
    )
    if response.ok:
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()

    print(f"Gemini no disponible (HTTP {response.status_code}); probando Groq...", flush=True)
    if not GROQ_API_KEY:
        raise RuntimeError(f"Gemini devolvió HTTP {response.status_code} y falta GROQ_API_KEY.")
    groq_response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
        json={
            "model": "openai/gpt-oss-20b",
            "messages": [{"role": "user", "content": prompt}],
            "max_completion_tokens": 5000,
        },
        timeout=180,
    )
    if not groq_response.ok:
        raise RuntimeError(
            f"Gemini HTTP {response.status_code}; Groq HTTP {groq_response.status_code}: "
            f"{groq_response.text[:500]}"
        )
    return groq_response.json()["choices"][0]["message"]["content"].strip()


def send_long_message(chat_id, text):
    # Telegram messages have a 4096-character limit.
    for start in range(0, len(text), 3900):
        telegram("sendMessage", {"chat_id": chat_id, "text": text[start:start + 3900]})


def main():
    chat_id = get_chat_id()
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": "📈 TikTok Autopilot está analizando las tendencias de España y preparando una idea de vídeo con IA..."
    })
    trends = get_trends()
    rejected = []
    for attempt in range(3):
        idea = ask_gemini(trends, rejected)
        send_long_message(chat_id, "🎬 PROPUESTA DE VÍDEO IA\\n\\n" + idea)
        choice = send_for_review(
            TELEGRAM_BOT_TOKEN,
            chat_id,
            "¿Qué hacemos con esta propuesta?",
        )
        if choice == "yes":
            telegram("sendMessage", {"chat_id": chat_id, "text": "✅ Perfecto, aceptas esta propuesta. Este workflow solo presenta ideas; para producir un vídeo, ejecuta «Generate trend-based video», que volverá a proponerte un concepto y te pedirá confirmación antes del render."})
            break
        if choice == "cancel":
            telegram("sendMessage", {"chat_id": chat_id, "text": "🛑 Propuesta cancelada. No se ha generado ningún vídeo."})
            break
        if choice == "timeout":
            break
        rejected.append(idea[:1200])
    else:
        telegram("sendMessage", {"chat_id": chat_id, "text": "No he encontrado otra propuesta suficientemente diferente. Lo dejamos aquí."})
    print(f"Análisis completado. Tendencias recibidas: {len(trends)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
