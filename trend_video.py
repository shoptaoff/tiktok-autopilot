import json, os, re, sys, time, hashlib, unicodedata, xml.etree.ElementTree as ET
from datetime import datetime, timezone
import requests
from telegram_review import send_for_review

GEMINI_API_KEY=os.environ["GEMINI_API_KEY"]
GROQ_API_KEY=os.environ.get("GROQ_API_KEY","").strip()
TELEGRAM_BOT_TOKEN=os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_API=f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
GEMINI_MODELS=["gemini-3.5-flash-lite","gemini-3.1-flash-lite"]
TRENDS_RSS="https://trends.google.com/trending/rss?geo=ES"
PALETTE=["#58e8ff","#ffbd55","#a78bfa","#68f0bd","#ff648f","#ff8755"]
ALLOWED={"svg","g","path","circle","rect","ellipse","line","polyline","polygon","defs","linearGradient","radialGradient","stop","clipPath","mask","filter","feGaussianBlur","feDropShadow","text","tspan"}
def telegram(method,payload=None):
 r=requests.post(f"{TELEGRAM_API}/{method}",json=payload or {},timeout=30); r.raise_for_status()
 d=r.json()
 if not d.get("ok"): raise RuntimeError(f"Telegram API error: {method}")
 return d["result"]
def get_chat_id():
 saved=os.environ.get("TELEGRAM_CHAT_ID","").strip()
 if saved:
  return int(saved)
 u=telegram("getUpdates",{"limit":50,"timeout":0})
 m=[x.get("message") or x.get("edited_message") for x in u if x.get("message") or x.get("edited_message")]
 if not m: raise RuntimeError("Falta TELEGRAM_CHAT_ID en GitHub Secrets. Añade tu ID de chat para no depender de mensajes pendientes.")
 return m[-1]["chat"]["id"]
def get_trends():
 r=requests.get(TRENDS_RSS,headers={"User-Agent":"Mozilla/5.0 TikTokAutopilot/1.0"},timeout=30); r.raise_for_status()
 root=ET.fromstring(r.content); rows=[]
 for item in root.findall("./channel/item")[:25]:
  title=(item.findtext("title") or "").strip(); traffic=""
  for child in item:
   if child.tag.endswith("approx_traffic"): traffic=(child.text or "").strip()
  if title: rows.append({"topic":title,"approx_traffic":traffic or "no indicado"})
 if not rows: raise RuntimeError("Google Trends España no ha devuelto temas.")
 return rows
def clean_svg(raw,index):
 raw=raw.strip()
 raw=re.sub(r"^\`\`\`(?:svg|xml)?\\s*|\`\`\`$","",raw,flags=re.I)
 raw=raw[raw.find("<svg"):] if "<svg" in raw else raw
 if "</svg>" in raw: raw=raw[:raw.rfind("</svg>")+6]
 root=ET.fromstring(raw)
 if root.tag.split("}")[-1]!="svg": raise ValueError(f"Escena {index}: el recurso no es SVG.")
 for parent in list(root.iter()):
  for child in list(parent):
   tag=child.tag.split("}")[-1]
   if tag not in ALLOWED: parent.remove(child)
 for el in root.iter():
  for attr in list(el.attrib):
   val=el.attrib[attr]
   if attr.lower().startswith("on") or "javascript:" in val.lower() or "http://" in val.lower() or "https://" in val.lower() or "data:" in val.lower():
    del el.attrib[attr]
 root.set("viewBox",root.attrib.get("viewBox","0 0 1080 1000"))
 root.set("width","1080"); root.set("height","1000")
 return ET.tostring(root,encoding="unicode")
HISTORY_PATH="used_concepts.json"
def normalize_concept(value):
 value=unicodedata.normalize("NFKD",str(value).lower())
 value="".join(ch for ch in value if not unicodedata.combining(ch))
 return re.sub(r"[^a-z0-9]+"," ",value).strip()
def load_history():
 if not os.path.exists(HISTORY_PATH): return {"used":[]}
 with open(HISTORY_PATH,encoding="utf-8") as f: data=json.load(f)
 if not isinstance(data,dict) or not isinstance(data.get("used"),list): raise RuntimeError("Historial de conceptos inválido.")
 return data
def create_concept(trends,history):
 today=datetime.now(timezone.utc).strftime("%Y-%m-%d")
 used=[{"trend":x.get("trend",""),"concept":x.get("concept",""),"date":x.get("date","")} for x in history.get("used",[])[-250:]]
 prompt=f"""
Fecha {today}. Eres director creativo y editor de vídeos verticales de TikTok en español.
Feed público de Google Trends España (no son métricas internas de TikTok):
{json.dumps(trends,ensure_ascii=False)}
HISTORIAL OBLIGATORIO DE CONCEPTOS YA UTILIZADOS (NO REPETIR NI REFORMULAR):
{json.dumps(used,ensure_ascii=False)}
Elige UNA tendencia para un vídeo de 30 segundos, verificable y visual. REGLA ABSOLUTA DE NOVEDAD:
- No elijas ningún tema del historial ni un sinónimo, secuela, actualización superficial o cambio de enfoque del mismo asunto.
- Cada concepto se utiliza una sola vez para siempre. Cambiar el título, el gancho, el guion o el personaje NO convierte una idea repetida en una idea nueva.
- Si una tendencia pertenece al mismo evento, franquicia, persona, producto, polémica o historia que una entrada previa, descártala.
- Prioriza un asunto independiente de otro contexto. Si no existe un tema realmente nuevo, devuelve {{"NO_NEW_CONCEPT":true}}.
Evita tragedias,
desinformación y consejos médicos/financieros. Explica hechos confirmados, no inventes.
El vídeo debe ser inequívocamente SOBRE la tendencia elegida. No reutilices temas ni imágenes
de vídeos anteriores. Escribe 65-75 palabras de narración y seis escenas distintas de 5 s.
CRÍTICO: para CADA escena crea una ilustración vectorial SVG COMPLETA, original y detallada,
que represente literalmente lo que se está contando en ESA escena. No hagas círculos abstractos,
orbes, fondos genéricos, gráficos decorativos ni la misma composición repetida. Si el tema es
fútbol, dibuja el estadio, balón, jugadores/camiseta sin logos; si es una noticia, dibuja los
objetos/lugares relevantes; si es cine, representa elementos visuales de esa película sin copiar
fotogramas ni personajes protegidos exactos; adapta la ilustración al asunto concreto.
Cada SVG debe tener viewBox="0 0 1080 1000", fondo transparente, estética editorial premium,
composición clara, profundidad, iluminación y varios elementos concretos. Sin palabras ni letras
dentro de la ilustración. SVG autocontenido, sin imágenes externas, sin scripts, sin filtros pesados.
Usa gradientes y paths, que parezca una ilustración profesional y no un icono simple.
El ritmo debe ser elegante: no pongas textos nuevos cada 0,3 s. Crea solo 10 rótulos breves
en los momentos importantes del relato. Añade 4 momentos de sonido/impacto como máximo.
Devuelve SOLO JSON válido con:
{{
"trend":"tendencia exacta","why":"motivo","hook":"gancho","narration":"65-75 palabras",
"description":"descripción TikTok","hashtags":["#..."],
"scenes":[
{{"eyebrow":"etiqueta","title":"TÍTULO\nEN DOS LÍNEAS","sub":"frase breve","visual":"qué representa la ilustración","svg":"<svg ...>...</svg>"}},
... seis escenas ...
],
"callouts":["10 rótulos cortos, uno por momento clave"]
}}
Los seis SVG deben ser distintos entre sí y directamente reconocibles como escenas de la tendencia.
"""
 payload={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","temperature":0.8}}
 # Si el modelo principal está saturado, probamos un segundo modelo
 # Flash-Lite compatible antes de cancelar el workflow.
 retry_delays=[5,15]
 r=None
 failures=[]
 for model in GEMINI_MODELS:
  model_url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
  model_ok=False
  for attempt in range(len(retry_delays)+1):
   try:
    candidate=requests.post(model_url,params={"key":GEMINI_API_KEY},json=payload,timeout=180)
    if candidate.ok:
     r=candidate
     model_ok=True
     print(f"Gemini disponible: {model}",flush=True)
     break
    if candidate.status_code not in (429,500,502,503,504):
     raise RuntimeError(f"Gemini HTTP {candidate.status_code}: {candidate.text[:700]}")
    detail=f"HTTP {candidate.status_code}: {candidate.text[:250]}"
   except requests.RequestException as exc:
    detail=f"error de conexión: {exc}"
   failures.append(f"{model}: {detail}")
   if attempt<len(retry_delays):
    wait=retry_delays[attempt]
    print(f"{model} temporalmente no disponible ({detail}). Reintento {attempt+2}/3 en {wait} segundos...",flush=True)
    time.sleep(wait)
  if model_ok:
   break
  print(f"{model} no responde; probando el siguiente modelo compatible...",flush=True)
 data=None
 if r is not None:
  data=json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
 elif GROQ_API_KEY:
  print("Gemini no está disponible. Activando respaldo de Groq...",flush=True)
  groq_payload={
   "model":"openai/gpt-oss-120b",
   "messages":[{"role":"user","content":prompt}],
   "temperature":0.8,
   "max_completion_tokens":12000,
   "response_format":{"type":"json_object"}
  }
  try:
   gr=requests.post("https://api.groq.com/openai/v1/chat/completions",
    headers={"Authorization":f"Bearer {GROQ_API_KEY}","Content-Type":"application/json"},
    json=groq_payload,timeout=240)
   if not gr.ok:
    raise RuntimeError(f"Groq HTTP {gr.status_code}: {gr.text[:700]}")
   groq_text=gr.json()["choices"][0]["message"]["content"]
   data=json.loads(groq_text)
   print("Concepto generado con Groq (openai/gpt-oss-120b).",flush=True)
  except Exception as exc:
   raise RuntimeError("Gemini no está disponible y Groq tampoco ha podido generar el concepto: "+str(exc)+". No se ha guardado ningún concepto.")
 else:
  raise RuntimeError("Gemini no está disponible y falta el secreto GROQ_API_KEY en GitHub. "+ " | ".join(failures)+". No se ha generado ni guardado ningún concepto.")
 if data.get("NO_NEW_CONCEPT"): raise RuntimeError("No hay conceptos suficientemente nuevos. No se generará un vídeo repetido.")
 concept=normalize_concept(data.get("trend",""))
 if not concept: raise RuntimeError("Gemini no ha devuelto una tendencia válida.")
 for old in history.get("used",[]):
  old_norm=normalize_concept(old.get("trend","")+" "+old.get("concept",""))
  if concept and (concept==old_norm or concept in old_norm or old_norm in concept):
   raise RuntimeError("El concepto se parece demasiado a uno ya utilizado. Se cancela para evitar repeticiones.")
 if len(data.get("scenes",[]))!=6 or len(data.get("callouts",[]))<8: raise RuntimeError("Gemini no ha generado seis escenas y al menos ocho rótulos.")
 return data
def main():
 chat=get_chat_id()
 telegram("sendMessage",{"chat_id":chat,"text":"📈 Buscando una tendencia nueva. Antes de renderizar podrás aprobarla, pedir otra o cancelar."})
 trends=get_trends(); history=load_history()
 rejected=[]
 idea=None
 for attempt in range(3):
  idea=create_concept(trends,{"used":history.get("used",[])+rejected})
  preview=("🎬 PROPUESTA DE VÍDEO\\n\\n"
    f"**Tema:** {idea['trend']}\\n"
    f"**Por qué:** {idea.get('why','')}\\n"
    f"**Gancho:** {idea.get('hook','')}\\n\\n"
    f"**Narración:** {idea.get('narration','')}\\n\\n"
    "¿Qué hacemos con esta idea?")
  choice=send_for_review(TELEGRAM_BOT_TOKEN,chat,preview)
  if choice=="yes":
   break
  if choice=="cancel":
   telegram("sendMessage",{"chat_id":chat,"text":"🛑 De acuerdo. No se generará este vídeo y el concepto no se añadirá al historial."})
   return
  if choice=="timeout":
   return
  rejected.append({"trend":idea["trend"],"concept":idea.get("why","Idea propuesta y rechazada")})
  idea=None
 if idea is None:
  telegram("sendMessage",{"chat_id":chat,"text":"No he encontrado una idea nueva que encaje después de varias propuestas. No generaré ningún vídeo."})
  return
 telegram("sendMessage",{"chat_id":chat,"text":"✅ Idea aprobada. Ahora creo las seis ilustraciones y monto el vídeo."})
 os.makedirs("public/scenes",exist_ok=True)
 scenes=[]
 for i,s in enumerate(idea["scenes"]):
  svg=clean_svg(s.get("svg",""),i+1)
  path=f"public/scenes/scene-{i+1}.svg"
  with open(path,"w",encoding="utf-8") as f: f.write(svg)
  scenes.append({"eyebrow":str(s.get("eyebrow",""))[:40],"title":str(s.get("title",""))[:90],"sub":str(s.get("sub",""))[:140],"accent":PALETTE[i],"asset":f"scenes/scene-{i+1}.svg","visual":str(s.get("visual",""))[:250]})
 beats=[]
 for i,caption in enumerate(idea["callouts"][:10]):
  beats.append({"f":i*90+18,"t":str(caption).upper()[:48],"c":PALETTE[i%len(PALETTE)]})
 with open("src/generated-content.jsx","w",encoding="utf-8") as f:
  f.write("export const scenes = "+json.dumps(scenes,ensure_ascii=False)+";\n")
  f.write("export const beats = "+json.dumps(beats,ensure_ascii=False)+";\n")
 with open("assets/narration.txt","w",encoding="utf-8") as f: f.write(idea["narration"].strip()+"\n")
 history.setdefault("used",[]).append({"trend":idea["trend"],"concept":idea.get("why",""),"date":datetime.now(timezone.utc).strftime("%Y-%m-%d"),"fingerprint":hashlib.sha256(normalize_concept(idea["trend"]).encode()).hexdigest()})
 with open(HISTORY_PATH,"w",encoding="utf-8") as f: json.dump(history,f,ensure_ascii=False,indent=2)
 meta={"trend":idea["trend"],"why":idea.get("why",""),"description":idea.get("description",""),"hashtags":idea.get("hashtags",[]),"visuals":[s["visual"] for s in scenes]}
 with open("trend_metadata.json","w",encoding="utf-8") as f: json.dump(meta,f,ensure_ascii=False,indent=2)
 telegram("sendMessage",{"chat_id":chat,"text":f"🎬 TENDENCIA ELEGIDA: {idea['trend']}\n\n{idea.get('why','')}\n\nHe creado seis ilustraciones distintas sobre este tema. El vídeo se está montando."})
 print("Tendencia:",idea["trend"]); print("Ilustraciones temáticas:",len(scenes))
if __name__=="__main__":
 try: main()
 except Exception as e: print(f"ERROR: {e}",file=sys.stderr); raise
