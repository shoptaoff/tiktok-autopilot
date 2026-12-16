import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import requests

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
TRENDS_RSS = "https://trends.google.com/trending/rss?geo=ES"
PALETTE = ["#58e8ff", "#ffbd55", "#a78bfa", "#68f0bd", "#ff648f", "#ff8755"]
KINDS = ["earth", "sun", "light", "moon", "portal", "end"]

def telegram(method, payload=None):
    r = requests.post(f"{TELEGRAM_API}/{method}", json=payload or {}, timeout=30)
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram API error: {method}")
    return data["result"]

def get_chat_id():
    data = telegram("getUpdates", {"limit": 50, "timeout": 0})
    msgs = [x.get("message") or x.get("edited_message") for x in data if x.get("message") or x.get("edited_message")]
    if not msgs:
        raise RuntimeError("Envía /start al bot de Telegram y vuelve a ejecutar.")
    return msgs[-1]["chat"]["id"]

def get_trends():
    r = requests.get(TRENDS_RSS, headers={"User-Agent":"Mozilla/5.0 TikTokAutopilot/1.0"}, timeout=30)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    items = root.findall("./channel/item")
    rows = []
    for item in items[:25]:
        title = (item.findtext("title") or "").strip()
        traffic = ""
        for child in item:
            if child.tag.endswith("approx_traffic"):
                traffic = (child.text or "").strip()
        if title:
            rows.append({"topic":title, "approx_traffic":traffic or "no indicado"})
    if not rows:
        raise RuntimeError("Google Trends España no ha devuelto temas.")
    return rows

def create_concept(trends):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    prompt = f"""
Hoy es {today}. Eres director creativo y editor de TikTok en español.
Estas son tendencias reales del feed público Google Trends España; NO digas que son métricas internas de TikTok:
{json.dumps(trends, ensure_ascii=False)}

Selecciona la tendencia más apropiada para un vídeo vertical de 30 segundos.
Prioriza actualidad, interés, potencial visual y retención. Evita tragedias, desinformación,
consejos médicos/financieros y afirmaciones no verificables. Si la tendencia es una persona,
evento o noticia, céntrate en hechos confirmados y explica el contexto sin inventar.
No reutilices el tema de demostración anterior: el vídeo DEBE tratar sobre la tendencia elegida.
Escribe un guion hablado de unas 65-80 palabras, gancho fuerte en el primer segundo y cierre
que invite a comentar. Crea exactamente seis escenas de 5 segundos; cada escena debe ser
específica del tema seleccionado y tener una visualización diferente. Estilo dinámico, visual
y moderno. Genera exactamente 100 rótulos/captions muy cortos para aparecer cada 9 frames (0,3 s) durante
los 30 segundos, en orden narrativo. Deben corresponder al guion y no inventar hechos.
Devuelve exclusivamente JSON válido con esta estructura:
{{
 "trend":"tema elegido exacto",
 "why":"por qué es tendencia y por qué encaja",
 "hook":"gancho",
 "narration":"guion completo hablado en español",
 "description":"descripción TikTok",
 "hashtags":["#tag1","#tag2","#tag3","#tag4","#tag5"],
 "scenes":[
  {{"eyebrow":"etiqueta superior breve","title":"TÍTULO\nEN DOS LÍNEAS","sub":"frase breve","visual":"descripción visual específica","kind":"earth"}},
  ... exactamente 6 escenas ...
 ],
 "captions":["rótulo 1", ... exactamente 100 rótulos ...]
}}
Para kind usa una de estas opciones según convenga: earth, sun, light, moon, portal, end.
"""
    payload={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","temperature":0.85}}
    r=requests.post(GEMINI_URL,params={"key":GEMINI_API_KEY},json=payload,timeout=120)
    if not r.ok:
        raise RuntimeError(f"Gemini HTTP {r.status_code}: {r.text[:700]}")
    raw=r.json()["candidates"][0]["content"]["parts"][0]["text"]
    data=json.loads(raw)
    if len(data.get("scenes",[])) != 6 or len(data.get("captions",[])) < 95:
        raise RuntimeError("Gemini no ha devuelto seis escenas y al menos 45 rótulos.")
    return data

def main():
    chat_id=get_chat_id()
    telegram("sendMessage",{"chat_id":chat_id,"text":"📈 Buscando tendencias reales de España y creando un vídeo basado en la tendencia elegida..."})
    trends=get_trends()
    idea=create_concept(trends)
    scenes=[]
    for i,s in enumerate(idea["scenes"]):
        scenes.append({
            "eyebrow":str(s.get("eyebrow","AHORA"))[:38],
            "title":str(s.get("title",""))[:90],
            "sub":str(s.get("sub",""))[:130],
            "accent":PALETTE[i],
            "kind":s.get("kind") if s.get("kind") in KINDS else KINDS[i]
        })
    beats=[]
    for i,caption in enumerate(idea["captions"][:100]):
        beats.append({"f":i*9,"t":str(caption).upper()[:48],"c":PALETTE[(i//8)%len(PALETTE)]})
    if len(beats)<95:
        raise RuntimeError("Insuficientes rótulos para el montaje.")
    os.makedirs("src",exist_ok=True)
    with open("src/generated-content.jsx","w",encoding="utf-8") as f:
        f.write("export const scenes = "+json.dumps(scenes,ensure_ascii=False)+";\n")
        f.write("export const beats = "+json.dumps(beats,ensure_ascii=False)+";\n")
    os.makedirs("assets",exist_ok=True)
    with open("assets/narration.txt","w",encoding="utf-8") as f:
        f.write(idea["narration"].strip()+"\n")
    summary=("🎬 VÍDEO BASADO EN TENDENCIA\n\n"
      f"🔥 Tendencia: {idea['trend']}\n\n"
      f"💡 Por qué: {idea.get('why','')}\n\n"
      f"🎣 Gancho: {idea.get('hook','')}\n\n"
      f"📝 Descripción: {idea.get('description','')}\n"
      + " ".join(idea.get("hashtags",[])))
    telegram("sendMessage",{"chat_id":chat_id,"text":summary[:3900]})
    with open("trend_metadata.json","w",encoding="utf-8") as f:
        json.dump({"trend":idea["trend"],"description":idea.get("description",""),"hashtags":idea.get("hashtags",[])},f,ensure_ascii=False,indent=2)
    print("Tendencia seleccionada:",idea["trend"])
    print("Escenas:",len(scenes),"Rótulos:",len(beats))

if __name__=="__main__":
    try: main()
    except Exception as e:
        print(f"ERROR: {e}",file=sys.stderr)
        raise
