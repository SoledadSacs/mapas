"""Short vertical (1080×1920) del gancho de «Los 5 indicadores…» de SIKE, en estilo manga.
Papel, tinta negra, viñetas, tramas de puntos, líneas de acción, globos y onomatopeyas.
Color solo como acento: rojo SIKE para la caída, verde para «en verde», amarillo para el llamado.
Voz: assets/vo/gancho.wav con sus tiempos en tools/gancho_timing.json.
Uso: python3 tools/build_short.py  → compositions/short.html e index.html
"""
import json, os, re, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(f"{ROOT}/tools/gancho_timing.json"))
L = G["lines"]
FONTS = open(f"{ROOT}/tools/fonts.css").read()
W, HH = 1080, 1920
VO_END = G["duration"]          # 45.48
DUR = 49.0

PAPER, INK, WHITE = "#F4F1E8", "#111111", "#FFFFFF"
GREEN, RED, YEL = "#00A651", "#E30613", "#FFA400"
X0, CW = 120, 768               # zona segura Shorts/Reels: x 120–888, y 288–1248

s = lambda lid, off=0: round(L[lid]["start"] + off, 2)
e = lambda lid, off=0: round(L[lid]["end"] + off, 2)
p = lambda lid, f: round(L[lid]["start"] + (L[lid]["end"] - L[lid]["start"]) * f, 2)

COMIC = """
@font-face{font-family:'Bangers';font-style:normal;font-weight:400;font-display:block;src:url('assets/fonts/bangers-latin-ext-400-normal.woff2') format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Bangers';font-style:normal;font-weight:400;font-display:block;src:url('assets/fonts/bangers-latin-400-normal.woff2') format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Comic Neue';font-style:normal;font-weight:700;font-display:block;src:url('assets/fonts/comic-neue-latin-700-normal.woff2') format('woff2')}
"""

CSS = f"""
{FONTS}{COMIC}
#root{{position:absolute;inset:0;overflow:hidden;background:{PAPER};font-family:'Comic Neue','Noto Sans',sans-serif;color:{INK}}}
#root .grain{{position:absolute;left:0;right:0;bottom:0;height:640px;background-image:radial-gradient({INK} 22%,transparent 25%);background-size:12px 12px;opacity:.07}}
#root .layer{{position:absolute;inset:0;overflow:hidden}}
#root .a{{position:absolute;margin:0}}
#root .panel{{position:absolute;background:{WHITE};border:7px solid {INK};overflow:hidden}}
#root .tone{{position:absolute;inset:0;background-image:radial-gradient({INK} 30%,transparent 33%);background-size:13px 13px;opacity:.22}}
#root .tone.fine{{background-size:9px 9px;opacity:.16}}
#root .focus{{position:absolute;left:50%;top:50%;width:2200px;height:2200px;margin:-1100px 0 0 -1100px;
  background:repeating-conic-gradient(from 0deg,{INK} 0deg .9deg,transparent .9deg 4.6deg);
  -webkit-mask-image:radial-gradient(circle,transparent 17%,#000 36%);mask-image:radial-gradient(circle,transparent 17%,#000 36%)}}
#root .speed{{position:absolute;inset:0;background:repeating-linear-gradient(180deg,{INK} 0 3px,transparent 3px 19px);
  -webkit-mask-image:linear-gradient(90deg,#000 0%,transparent 38%,transparent 62%,#000 100%);mask-image:linear-gradient(90deg,#000 0%,transparent 38%,transparent 62%,#000 100%);opacity:.85}}
#root .bang{{position:absolute;margin:0;font-family:'Bangers','Noto Sans',sans-serif;font-weight:400;line-height:.95;letter-spacing:.02em;color:{INK}}}
#root .out{{color:{WHITE};-webkit-text-stroke:7px {INK};paint-order:stroke fill;text-shadow:7px 7px 0 {INK}}}
#root .tag{{position:absolute;margin:0;padding:6px 16px;background:{INK};color:{WHITE};font-family:'Comic Neue',sans-serif;font-weight:700;font-size:30px;letter-spacing:.04em;white-space:nowrap}}
#root .ball{{position:absolute;margin:0;padding:26px 34px;background:{WHITE};border:5px solid {INK};border-radius:50%;
  font-family:'Comic Neue',sans-serif;font-weight:700;font-size:40px;line-height:1.08;text-align:center;white-space:nowrap}}
#root .ball::after{{content:'';position:absolute;left:var(--tx,22%);bottom:-40px;border-left:16px solid transparent;border-right:16px solid transparent;border-top:40px solid {INK};}}
#root .ball::before{{content:'';position:absolute;left:calc(var(--tx,22%) + 5px);bottom:-23px;border-left:11px solid transparent;border-right:11px solid transparent;border-top:31px solid {WHITE};z-index:1}}
#root .sil{{position:absolute}}
#root .c{{text-align:center}} #root .r{{text-align:right}}
#root .wm{{position:absolute;left:120px;top:186px;width:170px}}
#root .cap{{position:absolute;left:{X0}px;top:1098px;width:{CW}px;height:146px;display:flex;align-items:center;justify-content:center}}
#root .cap span{{display:block;padding:10px 22px;background:{WHITE};border:5px solid {INK};font-family:'Comic Neue',sans-serif;font-weight:700;font-size:42px;line-height:1.12;text-align:center;color:{INK}}}
#root .cap b{{color:{RED};font-weight:700}}
"""

JS = """
const tl = gsap.timeline({ paused: true });
const IN = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, y: o.y ?? 30, x: o.x ?? 0 }, { opacity: 1, y: 0, x: 0, duration: o.d ?? .45, ease: 'power3.out', stagger: o.st ?? 0 }, t);
const POP = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, scale: o.from ?? .7, rotation: o.r ?? 0 }, { opacity: 1, scale: 1, rotation: o.r2 ?? 0, duration: o.d ?? .35, ease: 'back.out(2.2)', stagger: o.st ?? 0 }, t);
const SLAM = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, scale: o.from ?? 2.4, rotation: o.r ?? 0 }, { opacity: 1, scale: 1, rotation: o.r ?? 0, duration: o.d ?? .22, ease: 'power4.in' }, t);
const SHAKE = (s, t, a = 16) => tl.to(s, { keyframes: { x: [0, -a, a * .9, -a * .6, a * .4, -a * .2, 0], y: [0, a * .5, -a * .4, a * .3, -a * .2, 0, 0] }, duration: .42, ease: 'none' }, t);
const SPIN = (s, t, d, deg) => tl.fromTo(s, { rotation: 0 }, { rotation: deg, duration: d, ease: 'none' }, t);
const COUNT = (s, t, a, b, d, fmt) => { const el = document.querySelector(s), o = { v: a }; el.textContent = fmt(a);
  tl.fromTo(o, { v: a }, { v: b, duration: d, ease: 'power2.out', onUpdate: () => { el.textContent = fmt(o.v); } }, t); };
"""

# silueta de busto (tinta), con o sin corbata
def sil(id, x, y, w, tie=False, flip=False):
    tie_p = '<path d="M92 132 L108 132 L114 200 L100 222 L86 200 Z" fill="#FFFFFF"/>' if tie else ''
    fl = ' style="transform:scaleX(-1);transform-origin:center"' if flip else ''
    return (f'<svg id="{id}" class="sil" viewBox="0 0 200 240" style="left:{x}px;top:{y}px;width:{w}px;height:{w * 1.2:.0f}px">'
            f'<g{fl}><circle cx="100" cy="66" r="50" fill="#111"/><path d="M8 240 C10 158 48 126 100 126 C152 126 190 158 192 240 Z" fill="#111"/>{tie_p}'
            f'<path d="M62 40 C70 20 98 12 120 22" stroke="#FFFFFF" stroke-width="5" fill="none" stroke-linecap="round" opacity=".55"/></g></svg>')

layers, js = [], []
def layer(lid, t0, t1, body):
    layers.append(f'<div id="{lid}" class="clip layer" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" '
                  f'data-track-index="1" style="z-index:1">{body}</div>')

CUTS = []  # tiempos de corte de página (whoosh)

# ---------- 1. Portada de la escena: la reunión (0 – g02) ----------
T1 = s("g02") - .15
b = (f'<div id="p1" class="panel" style="left:40px;top:262px;width:1000px;height:800px">'
     f'<div class="tone fine"></div><div id="p1-f" class="focus"></div>'
     f'<p id="p1-t" class="bang out c" style="left:73px;top:150px;width:{CW}px;font-size:132px">REUNIÓN DE<br>RESULTADOS</p>'
     f'<p id="p1-s" class="tag" style="left:330px;top:440px;font-size:34px">FIN DE MES</p>'
     + sil("p1-a", 120, 560, 200) + sil("p1-b", 400, 540, 220, tie=True) + sil("p1-c", 700, 560, 200) +
     f'<div style="position:absolute;left:-10px;top:740px;width:1020px;height:80px;background:#111"></div></div>')
layer("S1", 0, T1, b)
js += ["POP('#p1', 0, {from:.94, d:.4});", f"SPIN('#p1-f', 0, {T1}, 8);",
       f"SLAM('#p1-t', {s('g01', .15)}, {{from:1.8}});", f"SHAKE('#p1', {s('g01', .37)}, 10);",
       f"POP('#p1-s', {p('g01', .55)});", f"IN('#p1-a,#p1-b,#p1-c', {s('g01')}, {{y:60, st:.12}});"]

# ---------- 2. Tres viñetas: todos reportan en verde (g02 – g05) ----------
T2 = s("g05") - .1
PAN = [("GERENTE DE PRODUCCIÓN", "¡OEE del 90 %!", "90%", "g02"),
       ("MEJORA CONTINUA", "¡Superamos<br>la meta!", "105%", "g03"),
       ("MANTENIMIENTO", "¡Menos fallas!", "↓", "g04")]
b = ""
for i, (who, say, num, lid) in enumerate(PAN):
    y = 262 + i * 272
    b += (f'<div id="p2-{i}" class="panel" style="left:40px;top:{y}px;width:1000px;height:254px">'
          f'<div class="tone fine"></div>' + sil(f"p2-s{i}", 40, 70, 160, tie=(i == 0)) +
          f'<p id="p2-w{i}" class="tag" style="left:80px;top:18px;">{who}</p>'
          f'<p id="p2-b{i}" class="ball" style="left:210px;top:{74 if i != 1 else 48}px;--tx:26%">{say}</p>'
          f'<p id="p2-n{i}" class="bang r" style="left:520px;top:{58 if num != "↓" else 40}px;width:320px;font-size:{150 if num != "↓" else 170}px;color:{GREEN};'
          f'{"font-family:Noto Sans;font-weight:900;" if num == "↓" else ""}">{num}</p></div>')
layer("S2", T1, T2, b)
for i, (_, _, _, lid) in enumerate(PAN):
    js += [f"IN('#p2-{i}', {s(lid, -.15)}, {{x:{-80 if i % 2 == 0 else 80}, y:0, d:.4}});",
           f"POP('#p2-b{i}', {p(lid, .12)}, {{r:-6}});", f"SLAM('#p2-n{i}', {p(lid, .45)}, {{from:1.9}});"]
js += [f"COUNT('#p2-n0', {p('g02', .45)}, 0, 90, .7, v => Math.round(v) + '%');",
       f"COUNT('#p2-n1', {p('g03', .45)}, 0, 105, .7, v => Math.round(v) + '%');"]
CUTS.append(T1)

# ---------- 3. ¡TODO EN VERDE! (g05) ----------
T3 = s("g06") - .1
b = (f'<div id="p3" class="panel" style="left:40px;top:262px;width:1000px;height:800px">'
     f'<div id="p3-f" class="focus" style="opacity:.55"></div>'
     f'<p id="p3-t" class="bang out c" style="left:73px;top:210px;width:{CW}px;font-size:150px;color:{GREEN}">¡TODO<br>EN VERDE!</p>'
     + "".join(f'<p id="p3-k{i}" class="bang c" style="left:{150 + i * 250}px;top:560px;width:150px;height:150px;line-height:150px;'
               f'font-size:110px;color:{WHITE};background:{GREEN};border:7px solid {INK};border-radius:50%;font-family:Noto Sans;font-weight:900">✓</p>'
               for i in range(3)) + '</div>')
layer("S3", T2, T3, b)
js += [f"IN('#p3', {T2}, {{y:0, d:.2}});", f"SPIN('#p3-f', {T2}, {T3 - T2}, -6);",
       f"SLAM('#p3-t', {s('g05', .05)}, {{from:2, r:-3}});",
       f"POP('#p3-k0,#p3-k1,#p3-k2', {p('g05', .55)}, {{from:1.8, st:.12, r:-20}});"]
CUTS.append(T2)

# ---------- 4. El director financiero: −33 % (g06) ----------
T4 = s("g07") - .05
HIT = p("g06", .78)
b = (f'<div id="p4a" class="panel" style="left:40px;top:262px;width:1000px;height:380px">'
     f'<div class="tone"></div>' + sil("p4-s", 700, 110, 230, tie=True, flip=True) +
     f'<p id="p4-w" class="tag" style="left:80px;top:22px;">DIRECTOR FINANCIERO</p>'
     f'<p id="p4-b" class="ball" style="left:80px;top:110px;--tx:66%">Los resultados<br>del mes…</p></div>'
     f'<div id="p4b" class="panel" style="left:40px;top:660px;width:1000px;height:404px;border-color:{RED}">'
     f'<div id="p4-f" class="focus" style="background:repeating-conic-gradient(from 0deg,{RED} 0deg .9deg,transparent .9deg 4.6deg)"></div>'
     f'<p id="p4-l" class="tag" style="left:80px;top:26px;background:{RED}">UTILIDAD BRUTA</p>'
     f'<p id="p4-n" class="bang out c" style="left:73px;top:90px;width:{CW}px;font-size:250px;color:{RED}">−33%</p>'
     f'<p id="p4-x" class="bang out" style="left:600px;top:20px;font-size:96px;color:{YEL}">¡CRASH!</p></div>')
layer("S4", T3, T4, b)
js += [f"IN('#p4a', {T3}, {{y:-60, d:.35}});", f"POP('#p4-b', {p('g06', .05)}, {{r:4}});",
       f"IN('#p4b', {p('g06', .55)}, {{y:60, d:.35}});", f"POP('#p4-l', {p('g06', .62)});",
       f"SLAM('#p4-n', {HIT}, {{from:3}});", f"SHAKE('#p4b', {HIT + .2:.2f}, 22);", f"SHAKE('#p4a', {HIT + .24:.2f}, 10);",
       f"POP('#p4-x', {HIT + .25:.2f}, {{from:2, r:-14, r2:-10}});",
       f"COUNT('#p4-n', {HIT}, 0, -33, .25, v => '−' + Math.abs(Math.round(v)) + '%');",
       f"SPIN('#p4-f', {p('g06', .55)}, {T4 - p('g06', .55):.2f}, 10);"]
CUTS.append(T3)

# ---------- 5. ¿¡Cómo es posible!? (g07) ----------
T5 = s("g08") - .1
b = (f'<div id="p5" class="panel" style="left:40px;top:262px;width:1000px;height:800px;background:{INK}">'
     f'<div id="p5-f" class="focus" style="background:repeating-conic-gradient(from 0deg,{WHITE} 0deg .7deg,transparent .7deg 3.4deg)"></div>'
     f'<p id="p5-t" class="bang c" style="left:73px;top:250px;width:{CW}px;font-size:168px;color:{WHITE}">¿¡CÓMO ES<br>POSIBLE!?</p></div>')
layer("S5", T4, T5, b)
js += [f"SLAM('#p5-t', {s('g07')}, {{from:2.2}});", f"SHAKE('#p5-t', {s('g07', .25)}, 14);", f"SPIN('#p5-f', {T4}, {T5 - T4:.2f}, 12);"]
CUTS.append(T4)

# ---------- 6. Eficiente ≠ rentable: viñetas en diagonal (g08) ----------
T6 = s("g09") - .1
b = (f'<svg id="p6-top" class="a" viewBox="0 0 1000 440" style="left:40px;top:262px;width:1000px;height:440px">'
     f'<polygon points="4,4 996,4 996,330 4,436" fill="#FFFFFF" stroke="#111" stroke-width="8"/></svg>'
     f'<p id="p6-k1" class="tag" style="left:{X0}px;top:300px">PROCESOS</p>'
     f'<p id="p6-t1" class="bang" style="left:{X0}px;top:356px;font-size:132px">EFICIENTES</p>'
     f'<p id="p6-c1" class="ball" style="left:{X0 + 230}px;top:500px;font-size:34px;padding:18px 26px;--tx:30%;bottom:auto">Todo en verde</p>'
     f'<svg id="p6-bot" class="a" viewBox="0 0 1000 440" style="left:40px;top:624px;width:1000px;height:440px">'
     f'<defs><pattern id="dots" width="13" height="13" patternUnits="userSpaceOnUse"><circle cx="6.5" cy="6.5" r="2.6" fill="#111" opacity=".3"/></pattern></defs>'
     f'<polygon points="4,110 996,4 996,436 4,436" fill="{YEL}" stroke="#111" stroke-width="8"/>'
     f'<polygon points="4,110 996,4 996,436 4,436" fill="url(#dots)"/></svg>'
     f'<p id="p6-k2" class="tag" style="left:{X0}px;top:790px">OPERACIÓN</p>'
     f'<p id="p6-t2" class="bang out" style="left:{X0}px;top:846px;font-size:132px;color:{WHITE}">RENTABLE</p>'
     f'<p id="p6-ne" class="bang out c" style="left:{X0 + 480}px;top:540px;width:280px;font-size:230px;color:{RED};font-family:Noto Sans;font-weight:900">≠</p>')
layer("S6", T5, T6, b)
js += [f"IN('#p6-top', {T5}, {{x:-120, y:0, d:.35}});", f"IN('#p6-k1,#p6-t1', {s('g08', .1)}, {{st:.1}});",
       f"POP('#p6-c1', {p('g08', .3)});",
       f"IN('#p6-bot', {p('g08', .5)}, {{x:120, y:0, d:.35}});", f"IN('#p6-k2,#p6-t2', {p('g08', .58)}, {{st:.1}});",
       f"SLAM('#p6-ne', {p('g08', .4)}, {{from:2.4, r:-8}});"]
CUTS.append(T5)

# ---------- 7. Portada: los 5 indicadores + llamado (g09 – fin) ----------
NAMES = ["Cumplimiento comercial", "Demanda y capacidad", "Recuperación de valor", "Costo de bienes vendidos", "Rentabilidad"]
b = (f'<div id="p7" class="panel" style="left:40px;top:262px;width:1000px;height:820px">'
     f'<div class="tone fine"></div><div id="p7-f" class="focus" style="opacity:.25"></div></div>'
     f'<img id="p7-lg" src="assets/brand/logo-vertical.png" alt="SIKE" class="a" style="left:{X0 + CW // 2 - 80}px;top:296px;width:160px" />'
     f'<p id="p7-t" class="bang out c" style="left:{X0}px;top:428px;width:{CW}px;font-size:122px;color:{WHITE}">LOS 5 INDICADORES</p>'
     f'<p id="p7-s" class="tag c" style="left:{X0 + 4}px;top:676px;width:{CW - 8}px;font-size:34px;white-space:normal;line-height:1.15">que todo Director de Operaciones debe dominar</p>')
for i, n in enumerate(NAMES):
    b += (f'<p id="p7-n{i}" class="a" style="left:{X0 + (0 if i % 2 == 0 else 40)}px;top:{786 + i * 56}px;font-family:Comic Neue;font-weight:700;font-size:34px;'
          f'white-space:nowrap;background:{WHITE};border:4px solid {INK};padding:0 16px 0 0">'
          f'<span style="display:inline-block;background:{INK};color:{WHITE};font-family:Bangers;font-weight:400;padding:0 14px;margin-right:12px">0{i + 1}</span>{n}</p>')
b += (f'<p id="p7-cta" class="bang c" style="left:{X0}px;top:1112px;width:{CW}px;font-size:64px;padding:16px 0 12px;'
      f'background:{YEL};border:7px solid {INK};box-shadow:9px 9px 0 {INK}">¡MÍRALO COMPLETO EN EL CANAL!</p>')
layer("S7", T6, DUR, b)
js += [f"IN('#p7', {T6}, {{y:0, d:.2}});", f"SPIN('#p7-f', {T6}, {DUR - T6:.2f}, 10);",
       f"POP('#p7-lg', {s('g09')});", f"SLAM('#p7-t', {s('g09', .5)}, {{from:2, r:-2}});", f"POP('#p7-s', {p('g09', .3)});",
       f"IN('#p7-n0,#p7-n1,#p7-n2,#p7-n3,#p7-n4', {p('g09', .45)}, {{st:.3, x:-40, y:0}});",
       f"SLAM('#p7-cta', {VO_END - .3:.2f}, {{from:1.8, r:-2}});", f"SHAKE('#p7-cta', {VO_END - .05:.2f}, 8);"]
CUTS.append(T6)

# ---------- subtítulos: cartelas de narración ----------
def chunks(text, lim=40):
    out, cur = [], ""
    for w in text.split():
        nxt = (cur + " " + w).strip()
        if cur and len(nxt) > lim:
            out.append(cur); cur = w
        else:
            cur = nxt
        if cur and re.search(r"[,.:;?!]$", cur) and len(cur) >= 18:
            out.append(cur); cur = ""
    if cur: out.append(cur)
    if len(out) > 1 and len(out[-1]) < 8:
        last = out.pop(); out[-1] += " " + last
    return out

EMPH = re.compile(r"(noventa por ciento|treinta y tres por ciento|cinco indicadores|en verde|cayó|rentable|eficientes)", re.I)
caps = []
for lid in sorted(L):
    a0, a1, txt = L[lid]["start"], L[lid]["end"], L[lid]["text"]
    parts = chunks(txt); tot = sum(len(x) for x in parts); t = a0
    for part in parts:
        d = (a1 - a0) * len(part) / tot
        caps.append([t, t + d, part]); t += d
for i, c in enumerate(caps):
    nxt = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .4
    c[1] = nxt if nxt - c[1] < .5 else c[1] + .25
cap_html = ""
for i, (t0, t1, txt) in enumerate(caps):
    body = EMPH.sub(lambda m: f"<b>{m.group(0)}</b>", H.escape(txt))
    cap_html += (f'<div id="cap{i:02d}" class="clip cap" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" '
                 f'data-track-index="2" style="z-index:5"><span id="capt{i:02d}">{body}</span></div>')
    js.append(f"tl.fromTo('#capt{i:02d}', {{scale:.9}}, {{scale:1, duration:.16, ease:'back.out(2)'}}, {t0:.2f});")

js.append(f"tl.set({{}}, {{}}, {DUR});")

comp = f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="short" data-width="{W}" data-height="{HH}">
    <div class="grain"></div><img class="wm" src="assets/brand/logo-horizontal.png" alt="SIKE" />{''.join(layers)}{cap_html}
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

whooshes = "".join(f'\n      <audio id="sfx-pag{i}" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{max(0, t - .25):.2f}" data-duration="0.57" data-track-index="{5 + i % 2}" data-volume="0.2"></audio>'
                   for i, t in enumerate(CUTS))
index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={HH}" />
    <title>Short manga · Los 5 indicadores · SIKE</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {HH}px; overflow: hidden; background: {PAPER}; }}
      #root {{ position: relative; width: {W}px; height: {HH}px; }}
    </style>
  </head>
  <body>
    <!-- Generado por tools/build_short.py -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{HH}">
      <div id="short" class="clip" data-composition-id="short" data-composition-src="compositions/short.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{HH}"></div>
      <audio id="vo" class="clip" src="assets/vo/gancho.wav" data-start="0" data-duration="{VO_END}" data-track-index="3" data-volume="1"></audio>
      <audio id="sfx-caida" class="clip" src="assets/sfx/impact-bass-1.mp3" data-start="{HIT}" data-duration="2.12" data-track-index="4" data-volume="0.5"></audio>{whooshes}
      <audio id="sfx-cta" class="clip" src="assets/sfx/impact-bass-1.mp3" data-start="{VO_END - .1:.2f}" data-duration="2.12" data-track-index="4" data-volume="0.25"></audio>
      <audio id="music" class="clip" src="assets/music/bed-short.mp3" data-start="0" data-duration="{DUR}" data-track-index="7" data-volume="0.18"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(f"{ROOT}/index.html", "w").write(index)
print(f"{len(caps)} cartelas, {DUR}s, cortes {CUTS}")
