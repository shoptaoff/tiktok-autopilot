import math
import os
import wave
import struct

os.makedirs("public", exist_ok=True)
sample_rate = 44100
duration = 30
notes = [(110.00, 164.81, 220.00), (98.00, 146.83, 196.00), (130.81, 196.00, 261.63)]
frames = bytearray()
for i in range(sample_rate * duration):
    t = i / sample_rate
    chord = notes[int(t // 7.5) % len(notes)]
    fade_in = min(1.0, t / 2.5)
    fade_out = min(1.0, (duration - t) / 2.5)
    envelope = max(0.0, min(fade_in, fade_out))
    value = sum(math.sin(2 * math.pi * f * t + 0.12 * math.sin(t * 0.4)) for f in chord) / 3
    shimmer = 0.18 * math.sin(2 * math.pi * 440 * t) * (0.5 + 0.5 * math.sin(t * 0.7))
    sample = int(max(-1, min(1, (value * 0.22 + shimmer * 0.08) * envelope)) * 32767)
    frames.extend(struct.pack("<h", sample))
with wave.open("public/music.wav", "wb") as audio:
    audio.setnchannels(1)
    audio.setsampwidth(2)
    audio.setframerate(sample_rate)
    audio.writeframes(frames)
print("Banda sonora ambiental original generada.")
