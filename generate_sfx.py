import math, random, wave, struct, os
SR=44100; D=30; N=SR*D
events=[(0.35,"whoosh"),(5.2,"pop"),(9.8,"impact"),(14.5,"whoosh"),(19.2,"pop"),(24.1,"impact"),(28.0,"whoosh")]
buf=[0.0]*N
random.seed(8)
for start,kind in events:
 length=int(SR*(0.42 if kind=="whoosh" else 0.22))
 for j in range(length):
  t=j/SR; p=j/length
  if kind=="whoosh":
   noise=random.uniform(-1,1)
   tone=math.sin(2*math.pi*(180+900*p)*t)
   v=(noise*.25+tone*.2)*math.sin(math.pi*p)**2
  elif kind=="pop":
   v=(math.sin(2*math.pi*(160-90*p)*t)+.25*math.sin(2*math.pi*900*t))*math.exp(-p*8)*.45
  else:
   v=(math.sin(2*math.pi*(75-35*p)*t)+.35*math.sin(2*math.pi*52*t))*math.exp(-p*7)*.5
  idx=int(start*SR)+j
  if idx<N: buf[idx]+=v
os.makedirs("public",exist_ok=True)
with wave.open("public/sfx.wav","wb") as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
 frames=bytearray()
 for v in buf:
  q=int(max(-1,min(1,v))*32767);frames.extend(struct.pack("<hh",q,q))
 w.writeframes(frames)
print("SFX puntuales generados.")
