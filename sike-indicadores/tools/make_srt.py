"""Subtítulos (.srt) y capítulos de YouTube a partir de vo_timing.json + tools/layout.json."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(f"{ROOT}/vo_timing.json")); L = json.load(open(f"{ROOT}/tools/layout.json"))
cfg = json.load(open(f"{ROOT}/narration.json"))
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
cues = []
for ch in cfg["chapters"]:
    st = L["starts"][ch["id"]]
    for lid, text in ch["lines"]:
        ln = T[ch["id"]]["lines"][lid]
        cues.append((st + ln["start"], st + ln["end"] + .25, text))
out = []
for i, (a, b, t) in enumerate(cues):
    if i + 1 < len(cues): b = min(b, cues[i + 1][0] - .02)
    out.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t}\n")
open(f"{ROOT}/subtitulos_es.srt", "w", encoding="utf-8").write("\n".join(out))
names = {"gancho": "La ilusión de una operación eficiente", "mentalidad": "El cambio de mentalidad", "ind1": "1. Cumplimiento de los compromisos comerciales (OTIF)",
         "ind2": "2. Balance entre demanda y capacidad efectiva", "ind3": "3. Recuperación económica de materia prima", "ind4": "4. Costo de los bienes vendidos (COGS)",
         "ind5": "5. Rentabilidad y generación de valor", "revelacion": "Cómo conectar los cinco indicadores", "cierre": "Tu próxima reunión de resultados"}
fmt = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
open(f"{ROOT}/capitulos_youtube.txt", "w", encoding="utf-8").write("\n".join(f"{fmt(L['starts'][c])} {n}" for c, n in names.items()) + "\n")
print(len(cues), "subtítulos"); print(open(f"{ROOT}/capitulos_youtube.txt").read())
