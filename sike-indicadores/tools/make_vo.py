"""Genera la narración por línea con Kokoro y une cada capítulo en un wav con pausas.
Escribe assets/vo/<capitulo>.wav y vo_timing.json (inicio/fin de cada línea, local al capítulo)."""
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
root = sys.argv[1]
cfg = json.load(open(f"{root}/narration.json"))
k = Kokoro("/root/.cache/hyperframes/tts/models/kokoro-v1.0.onnx", "/root/.cache/hyperframes/tts/voices/voices-v1.0.bin")
LEAD, TAIL = 0.6, 0.8
# Pronunciación: {"palabra": "fonemas IPA"}; reemplaza los fonemas por defecto de esa palabra.
PRON = cfg.get("pron", {})
def phon(text):
    ph = k.tokenizer.phonemize(text, "es")
    if cfg.get("seseo"): ph = ph.replace("θ", "s")
    for w, ipa in PRON.items():
        ph = ph.replace(k.tokenizer.phonemize(w, "es"), ipa)
    return ph
timing = {}
for ch in cfg["chapters"]:
    parts, t, sr = [], LEAD, 24000
    lines = {}
    for lid, text in ch["lines"]:
        a, sr = k.create(phon(text), voice=cfg["voice"], speed=cfg["speed"], lang="es", is_phonemes=True)
        # recorta silencio al inicio y final
        nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(nz[0]-240,0): nz[-1]+480] if len(nz) else a
        d = len(a)/sr
        lines[lid] = {"start": round(t,3), "end": round(t+d,3), "text": text}
        parts.append(a); t += d
        gap = cfg["gap"] + (0.35 if text.rstrip().endswith(("?", ":")) else 0)
        parts.append(np.zeros(int(gap*sr), dtype=a.dtype)); t += gap
        print(ch["id"], lid, round(d,2), flush=True)
    audio = np.concatenate([np.zeros(int(LEAD*sr), dtype=parts[0].dtype)] + parts + [np.zeros(int(TAIL*sr), dtype=parts[0].dtype)])
    sf.write(f"{root}/assets/vo/{ch['id']}.wav", audio, sr)
    timing[ch["id"]] = {"duration": round(len(audio)/sr,3), "lines": lines}
json.dump(timing, open(f"{root}/vo_timing.json","w"), ensure_ascii=False, indent=1)
print({c: v["duration"] for c, v in timing.items()}, sum(v["duration"] for v in timing.values()))
