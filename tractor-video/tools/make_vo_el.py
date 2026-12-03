"""Narración con ElevenLabs (la clave la inserta el proxy del entorno; nunca va en el código).
Uso: python3 -I tools/make_vo_el.py <proyecto> <voice_id> [model_id]
Escribe assets/vo/<capitulo>.wav y vo_timing.json, igual que make_vo.py."""
import json, os, subprocess, sys, time
import numpy as np, soundfile as sf
root, voice = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else "eleven_v3"
cfg = json.load(open(f"{root}/narration.json"))
cache = f"{root}/.hyperframes/vo-cache/{voice}-{model}"
os.makedirs(cache, exist_ok=True)
SR, LEAD, TAIL = 44100, 0.6, 0.8

def tts(lid, text):
    mp3 = f"{cache}/{lid}.mp3"
    if not os.path.exists(mp3) or os.path.getsize(mp3) < 1000:
        body = json.dumps({"text": text, "model_id": model, "language_code": "es"})
        for k in range(4):
            r = subprocess.run(["curl", "-s", "-o", mp3, "-w", "%{http_code}", "-X", "POST",
                                f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
                                "-H", "xi-api-key: proxy-injected", "-H", "Content-Type: application/json", "--data-binary", body],
                               capture_output=True, text=True)
            if r.stdout == "200" and os.path.getsize(mp3) > 1000:
                break
            print("retry", lid, r.stdout, open(mp3, "rb").read(200), flush=True); time.sleep(2 ** k)
        else:
            sys.exit(f"ElevenLabs falló en {lid}")
    wav = mp3[:-4] + ".wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ar", str(SR), "-ac", "1", wav], check=True)
    a, _ = sf.read(wav, dtype="float32")
    nz = np.where(np.abs(a) > 0.01)[0]
    return a[max(nz[0] - 441, 0): nz[-1] + 882] if len(nz) else a

timing = {}
for ch in cfg["chapters"]:
    parts, t, lines = [np.zeros(int(LEAD * SR), dtype="float32")], LEAD, {}
    for lid, text in ch["lines"]:
        a = tts(lid, text); d = len(a) / SR
        lines[lid] = {"start": round(t, 3), "end": round(t + d, 3), "text": text}
        parts.append(a); t += d
        gap = cfg["gap"] + (0.35 if text.rstrip().endswith(("?", ":")) else 0)
        parts.append(np.zeros(int(gap * SR), dtype="float32")); t += gap
        print(ch["id"], lid, round(d, 2), flush=True)
    parts.append(np.zeros(int(TAIL * SR), dtype="float32"))
    audio = np.concatenate(parts)
    sf.write(f"{root}/assets/vo/{ch['id']}.wav", audio, SR)
    timing[ch["id"]] = {"duration": round(len(audio) / SR, 3), "lines": lines}
json.dump(timing, open(f"{root}/vo_timing.json", "w"), ensure_ascii=False, indent=1)
print({c: v["duration"] for c, v in timing.items()}, round(sum(v["duration"] for v in timing.values()), 2))
