import math, os, wave, struct
os.makedirs("public", exist_ok=True)
sr=44100
duration=30
bpm=120
total=sr*duration
with wave.open("public/music.wav","wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    chunk=bytearray()
    for i in range(total):
        t=i/sr
        beat=(t*bpm/60)%1
        bar=int(t*bpm/60)
        kick=math.exp(-beat*22)*math.sin(2*math.pi*(48+70*math.exp(-beat*18))*t)*0.7
        snare=0.0
        if beat>0.48 and beat<0.58:
            snare=(math.sin(2*math.pi*185*t)+math.sin(2*math.pi*240*t))*0.13*math.exp(-(beat-.48)*65)
        hat_phase=(t*bpm/60*2)%1
        hat=0.025*math.sin(2*math.pi*7800*t)*math.exp(-hat_phase*18)
        bass=0.12*math.sin(2*math.pi*(55 if bar%4<2 else 65.4)*t)
        pulse=0.07*math.sin(2*math.pi*440*t)*math.sin(2*math.pi*2*t)
        fade=min(1,t/0.4,(duration-t)/1.2)
        sample=max(-1,min(1,(kick+snare+hat+bass+pulse)*fade))
        val=int(sample*32767)
        chunk.extend(struct.pack("<hh",val,val))
        if len(chunk)>=sr*4:
            w.writeframes(chunk); chunk.clear()
    if chunk:w.writeframes(chunk)
print("Beat original 120 BPM generado.")
