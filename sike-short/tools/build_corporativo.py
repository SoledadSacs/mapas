"""Short vertical (1080×1920) del gancho de «Los 5 indicadores…» de SIKE.
Usa la voz del gancho (assets/vo/gancho.wav) y sus tiempos (tools/gancho_timing.json).
Uso: python3 tools/build_short.py  → compositions/short.html e index.html
"""
import json, os, re, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(f"{ROOT}/tools/gancho_timing.json"))
L = G["lines"]
FONTS = open(f"{ROOT}/tools/fonts.css").read()
W, HH = 1080, 1920
VO_END = G["duration"]          # 45.48
DUR = 49.0                      # voz + cierre con llamado al video completo

NAVY, CARD, EDGE = "#0B132B", "#121C3B", "#22305A"
WHITE, SOFT, MUTED = "#FFFFFF", "#C7D0E0", "#7D89A6"
TEAL, GREEN, RED, YEL = "#00A69C", "#00A651", "#E30613", "#FFA400"

s = lambda lid, off=0: round(L[lid]["start"] + off, 2)
e = lambda lid, off=0: round(L[lid]["end"] + off, 2)
p = lambda lid, f: round(L[lid]["start"] + (L[lid]["end"] - L[lid]["start"]) * f, 2)

CSS = f"""
{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;background:{NAVY};font-family:'Noto Sans',sans-serif;color:{WHITE}}}
#root .bg{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.028) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.028) 1px,transparent 1px);background-size:90px 90px}}
#root .layer{{position:absolute;inset:0;overflow:hidden}}
#root .a{{position:absolute;margin:0}}
#root .card{{position:absolute;background:{CARD};border:2px solid {EDGE};border-radius:22px}}
#root .k{{position:absolute;margin:0;font-weight:700;font-size:30px;letter-spacing:.12em;text-transform:uppercase;color:{TEAL};white-space:nowrap}}
#root .h1{{position:absolute;margin:0;font-weight:900;line-height:1.06;letter-spacing:-.01em}}
#root .h2{{position:absolute;margin:0;font-weight:800;font-size:72px;line-height:1.1}}
#root .h3{{position:absolute;margin:0;font-weight:700;font-size:44px;line-height:1.2}}
#root .b{{position:absolute;margin:0;font-weight:500;font-size:38px;line-height:1.3;color:{SOFT}}}
#root .s{{position:absolute;margin:0;font-weight:700;font-size:30px;letter-spacing:.08em;line-height:1.3;color:{MUTED}}}
#root .num{{position:absolute;margin:0;font-weight:900;line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums}}
#root .pill{{position:absolute;margin:0;padding:14px 28px;border-radius:999px;font-weight:700;font-size:32px;white-space:nowrap;border:2px solid {EDGE};background:{CARD}}}
#root .ok{{color:{GREEN}}} #root .bad{{color:{RED}}} #root .yel{{color:{YEL}}} #root .teal{{color:{TEAL}}}
#root .c{{text-align:center}} #root .r{{text-align:right}}
#root .wm{{position:absolute;left:120px;top:190px;width:170px;opacity:.85}}
#root .cap{{position:absolute;left:120px;top:1092px;width:768px;height:150px;display:flex;align-items:center;justify-content:center}}
#root .cap span{{display:block;text-align:center;font-weight:900;font-size:48px;line-height:1.14;color:{WHITE};letter-spacing:-.005em}}
#root .cap b{{color:{YEL};font-weight:900}}
"""

JS = """
const tl = gsap.timeline({ paused: true });
const IN = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, y: o.y ?? 30, x: o.x ?? 0 }, { opacity: 1, y: 0, x: 0, duration: o.d ?? .6, ease: 'power3.out', stagger: o.st ?? 0 }, t);
const POP = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, scale: o.from ?? .8 }, { opacity: 1, scale: 1, duration: o.d ?? .5, ease: 'back.out(1.7)', stagger: o.st ?? 0 }, t);
const OUT = (s, t, d = .4) => tl.to(s, { opacity: 0, duration: d, ease: 'power2.in' }, t);
const TO = (s, t, v, d = .6) => tl.to(s, { ...v, duration: d, ease: 'power2.inOut' }, t);
const COUNT = (s, t, a, b, d, fmt) => { const el = document.querySelector(s), o = { v: a }; el.textContent = fmt(a);
  tl.fromTo(o, { v: a }, { v: b, duration: d, ease: 'power2.out', onUpdate: () => { el.textContent = fmt(o.v); } }, t); };
"""

layers, js = [], []
def layer(lid, t0, t1, body):
    layers.append(f'<div id="{lid}" class="clip layer" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" '
                  f'data-track-index="1" style="z-index:1">{body}</div>')

# ---------- escena 1: tablero en verde → utilidad −33 % (0 – 26.3) ----------
# Zona segura común Shorts/Reels: x 120–888, y 288–1248. Subtítulos en y 1090–1240.
X0, CW = 120, 768
CARDS = [("OEE", "90%", "Meta alcanzada", "g02"), ("PRODUCTIVIDAD", "105%", "Meta superada", "g03"),
         ("FALLAS DE EQUIPOS", "↓", "A la baja", "g04")]
b = f'<p id="g-k" class="k" style="left:{X0}px;top:300px;">Reunión de resultados</p>'
for i, (lab, val, badge, lid) in enumerate(CARDS):
    y = 352 + i * 160
    b += (f'<div id="g-c{i}" class="card" style="left:{X0}px;top:{y}px;width:{CW}px;height:148px;"></div>'
          f'<p id="g-cl{i}" class="s" style="left:{X0 + 32}px;top:{y + 22}px;">{lab}</p>'
          f'<p id="g-cb{i}" class="pill" style="left:{X0 + 32}px;top:{y + 76}px;font-size:28px;padding:4px 18px;color:{GREEN};border-color:{GREEN}">'
          f'<span style="font-weight:900">✓</span>&nbsp; {badge}</p>'
          f'<p id="g-cv{i}" class="num ok r" style="left:{X0 + 400}px;top:{y + 30}px;width:336px;font-size:96px">{val}</p>')
b += f'<p id="g-all" class="h3 ok" style="left:{X0}px;top:860px;">Todos en verde.</p>'
b += (f'<div id="g-pl" class="card" style="left:{X0}px;top:840px;width:{CW}px;height:236px;border-color:{RED}"></div>'
      f'<p id="g-plk" class="k" style="left:{X0 + 32}px;top:862px;color:{RED}">Estado de resultados</p>'
      f'<p id="g-mbl" class="s" style="left:{X0 + 32}px;top:914px;">MARGEN BRUTO</p>'
      f'<p id="g-mbv" class="num" style="left:{X0 + 32}px;top:956px;font-size:76px">20%</p>'
      f'<p id="g-mbd" class="h3 bad" style="left:{X0 + 32}px;top:1030px;font-size:30px">−10 pp</p>'
      f'<p id="g-ubl" class="s r" style="left:{X0 + 380}px;top:914px;width:356px">UTILIDAD BRUTA</p>'
      f'<p id="g-ubv" class="num bad r" style="left:{X0 + 336}px;top:950px;width:400px;font-size:116px">−33%</p>')
layer("L1", 0, s("g07"), b)
js += ["IN('#g-k', .2);"]
for i, (_, val, _, lid) in enumerate(CARDS):
    js.append(f"IN('#g-c{i},#g-cl{i}', {0.45 + i * .25:.2f});IN('#g-cv{i}', {p(lid, .07)});POP('#g-cb{i}', {p(lid, .75)});")
js += [f"COUNT('#g-cv0', {p('g02', .07)}, 0, 90, 1.2, v => Math.round(v) + '%');",
       f"COUNT('#g-cv1', {p('g03', .07)}, 0, 105, 1.2, v => Math.round(v) + '%');",
       f"IN('#g-all', {s('g05')});TO('#g-c0,#g-c1,#g-c2', {s('g05', .2)}, {{borderColor:'{GREEN}'}}, .5);",
       f"OUT('#g-all', {s('g06')});TO('#g-c0,#g-c1,#g-c2', {s('g06')}, {{borderColor:'{EDGE}'}}, .4);",
       f"IN('#g-pl,#g-plk', {p('g06', .25)});IN('#g-mbl,#g-mbv', {p('g06', .35)});IN('#g-mbd', {p('g06', .45)});",
       f"IN('#g-ubl', {p('g06', .62)});POP('#g-ubv', {p('g06', .78)}, {{from:1.3, d:.45}});",
       f"COUNT('#g-ubv', {p('g06', .78)}, 0, -33, .9, v => '−' + Math.abs(Math.round(v)) + '%');",
       f"TO('#g-cv0,#g-cv1,#g-cv2', {p('g06', .9)}, {{color:'{MUTED}'}}, .6);"]
T_HIT = p("g06", .78)

# ---------- escena 2: ¿Cómo es posible? ----------
layer("L2", s("g07"), s("g08"), f'<p id="g-q" class="h1 c" style="left:{X0}px;top:520px;width:{CW}px;font-size:128px">¿Cómo es<br>posible?</p>')
js.append(f"POP('#g-q', {s('g07')}, {{from:.9}});")

# ---------- escena 3: eficiente ≠ rentable ----------
b = (f'<div id="g-e1" class="card" style="left:{X0}px;top:320px;width:{CW}px;height:250px;"></div>'
     f'<p id="g-e1k" class="k" style="left:{X0 + 44}px;top:356px;">Procesos</p>'
     f'<p id="g-e1t" class="h2" style="left:{X0 + 44}px;top:400px;font-size:66px">Eficientes</p>'
     f'<p id="g-e1s" class="b" style="left:{X0 + 44}px;top:492px;font-size:34px">Indicadores en verde</p>'
     f'<p id="g-ne" class="num yel c" style="left:{X0}px;top:600px;width:{CW}px;font-size:150px">≠</p>'
     f'<div id="g-e2" class="card" style="left:{X0}px;top:790px;width:{CW}px;height:250px;border-color:{YEL}"></div>'
     f'<p id="g-e2k" class="k" style="left:{X0 + 44}px;top:826px;color:{YEL}">Operación</p>'
     f'<p id="g-e2t" class="h2" style="left:{X0 + 44}px;top:870px;font-size:66px">Rentable</p>'
     f'<p id="g-e2s" class="b" style="left:{X0 + 44}px;top:962px;font-size:34px">Genera valor económico</p>')
layer("L3", s("g08"), s("g09"), b)
js += [f"IN('#g-e1,#g-e1k,#g-e1t,#g-e1s', {s('g08')}, {{st:.08}});POP('#g-ne', {p('g08', .45)});"
       f"IN('#g-e2,#g-e2k,#g-e2t,#g-e2s', {p('g08', .6)}, {{st:.08}});"]

# ---------- escena 4: título + 5 indicadores + llamado ----------
NAMES = ["Cumplimiento comercial", "Demanda y capacidad", "Recuperación de valor", "Costo de bienes vendidos", "Rentabilidad"]
b = (f'<img id="g-lg" src="assets/brand/logo-vertical-neg.png" alt="SIKE" class="a" style="left:{X0 + CW // 2 - 75}px;top:300px;width:150px" />'
     f'<p id="g-tt" class="h1 c" style="left:{X0}px;top:500px;width:{CW}px;font-size:54px">Los 5 indicadores que todo Director de Operaciones debe dominar</p>')
for i, n in enumerate(NAMES):
    b += (f'<p id="g-n{i}" class="pill" style="left:{X0}px;top:{724 + i * 70}px;font-size:28px;padding:8px 22px">'
          f'<span class="teal">0{i + 1}</span>&nbsp; {n}</p>')
b += (f'<p id="g-cta" class="pill c" style="left:{X0}px;top:1110px;width:{CW}px;font-size:36px;padding:20px 0;'
      f'color:{NAVY};background:{YEL};border-color:{YEL}">Míralo completo en el canal</p>')
layer("L4", s("g09"), DUR, b)
js += [f"POP('#g-lg', {s('g09')});IN('#g-tt', {s('g09', .4)}, {{d:.8}});",
       f"IN('#g-n0,#g-n1,#g-n2,#g-n3,#g-n4', {p('g09', .5)}, {{st:.25, x:-30, y:0}});",
       f"POP('#g-cta', {VO_END - .4:.2f}, {{from:.85}});"]

# ---------- subtítulos (la voz, en bloques cortos) ----------
def chunks(text, lim=40):
    words, out, cur = text.split(), [], ""
    for w in words:
        nxt = (cur + " " + w).strip()
        if cur and len(nxt) > lim:
            out.append(cur); cur = w
        else:
            cur = nxt
        if cur and re.search(r"[,.:;?!]$", cur) and len(cur) >= 18:
            out.append(cur); cur = ""
    if cur: out.append(cur)
    # evita un último bloque de una sola palabra corta
    if len(out) > 1 and len(out[-1]) < 8:
        last = out.pop(); out[-1] += " " + last
    return out

EMPH = re.compile(r"(noventa por ciento|treinta y tres por ciento|cinco indicadores|en verde|cayó|rentable|eficientes)", re.I)
caps, cid = [], 0
for lid in sorted(L):
    a0, a1, txt = L[lid]["start"], L[lid]["end"], L[lid]["text"]
    parts = chunks(txt)
    tot = sum(len(x) for x in parts)
    t = a0
    for k, part in enumerate(parts):
        d = (a1 - a0) * len(part) / tot
        caps.append([t, t + d, part]); t += d
for i, c in enumerate(caps):  # cada bloque dura hasta el siguiente (si la pausa es corta)
    nxt = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .4
    c[1] = nxt if nxt - c[1] < .5 else c[1] + .25
cap_html = ""
for i, (t0, t1, txt) in enumerate(caps):
    body = EMPH.sub(lambda m: f"<b>{m.group(0)}</b>", H.escape(txt))
    cap_html += (f'<div id="cap{i:02d}" class="clip cap" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" '
                 f'data-track-index="2" style="z-index:5"><span id="capt{i:02d}">{body}</span></div>')
    js.append(f"tl.fromTo('#capt{i:02d}', {{scale:.94, opacity:.4}}, {{scale:1, opacity:1, duration:.14, ease:'power2.out'}}, {t0:.2f});")

js.append(f"tl.fromTo('#short-bg', {{backgroundPosition:'0px 0px'}}, {{backgroundPosition:'180px 270px', duration:{DUR}, ease:'none'}}, 0);")
js.append(f"tl.set({{}}, {{}}, {DUR});")

comp = f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="short" data-width="{W}" data-height="{HH}">
    <div class="bg" id="short-bg"></div><img class="wm" src="assets/brand/logo-horizontal-neg.png" alt="SIKE" />{''.join(layers)}{cap_html}
  </div>
  <script>
{JS}
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["short"] = tl;
  </script>
</template>
"""
open(f"{ROOT}/compositions/short.html", "w").write(comp)

index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={HH}" />
    <title>Short · Los 5 indicadores · SIKE</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {HH}px; overflow: hidden; background: {NAVY}; }}
      #root {{ position: relative; width: {W}px; height: {HH}px; }}
    </style>
  </head>
  <body>
    <!-- Generado por tools/build_short.py -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{HH}">
      <div id="short" class="clip" data-composition-id="short" data-composition-src="compositions/short.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{HH}"></div>
      <audio id="vo" class="clip" src="assets/vo/gancho.wav" data-start="0" data-duration="{VO_END}" data-track-index="3" data-volume="1"></audio>
      <audio id="sfx-caida" class="clip" src="assets/sfx/impact-bass-1.mp3" data-start="{T_HIT}" data-duration="2.12" data-track-index="4" data-volume="0.4"></audio>
      <audio id="sfx-cta" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{VO_END - .6:.2f}" data-duration="0.57" data-track-index="5" data-volume="0.22"></audio>
      <audio id="music" class="clip" src="assets/music/bed-short.mp3" data-start="0" data-duration="{DUR}" data-track-index="6" data-volume="0.18"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(f"{ROOT}/index.html", "w").write(index)
print(f"{len(caps)} subtítulos, {DUR}s")
for c in caps: print(f"{c[0]:6.2f}-{c[1]:6.2f} {c[2]}")
