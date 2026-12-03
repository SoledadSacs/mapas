"""Construye compositions/*.html e index.html a partir de tools/src/*.html.

Fichas en las plantillas:
  @{h1b}        inicio de la línea h1b (segundos, local al capítulo)
  @{h1b.e}      fin de la línea h1b
  @{h1b+1.2}    con desplazamiento
  {{expr}}      expresión de Python evaluada con los ayudantes de dibujo de abajo
Volver a ejecutar tras cambiar la voz: python3 tools/build.py
"""
import json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMING = json.load(open(f"{ROOT}/vo_timing.json"))
ORDER = ["intro", "hito1", "hito2", "hito3", "hito4", "cierre"]

INK = "#2A231D"
RUST = "#A2502A"


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


# ---------- primitivas de tinta ----------
def P(d, cls="d", extra=""):
    return f'<path d="{d}" pathLength="1" class="{cls}" {extra}/>'


def L(x1, y1, x2, y2, cls="d", extra=""):
    return P(f"M{f(x1)} {f(y1)} L{f(x2)} {f(y2)}", cls, extra)


def C(cx, cy, r, cls="d", extra=""):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" pathLength="1" class="{cls}" {extra}/>'


def bbox(cx, cy, r):
    """Rectángulo invisible centrado: fija el centro de giro de un grupo."""
    return f'<rect x="{f(cx-r)}" y="{f(cy-r)}" width="{f(2*r)}" height="{f(2*r)}" fill="none" stroke="none"/>'


def wheel(id, r, n=8, lug=0, tire=False, cls="d"):
    s = [f'<g id="{id}">', bbox(0, 0, r + lug + 6)]
    s.append(f'<circle r="{f(r)}" fill="#EEE7D8" stroke="none"' + (' class="pd"' if cls == "d" else '') + '/>')
    if tire:
        s.append(f'<circle r="{f(r-14)}" class="w" fill="#3b3631" opacity="0"/>')
        s.append(C(0, 0, r, cls, 'style="stroke-width:6"'))
        s.append(C(0, 0, r * 0.6, cls))
        for k in range(28):
            a = 2 * math.pi * k / 28
            a2 = a + (0.09 if k % 2 else -0.09)
            s.append(L(math.cos(a) * (r - 4), math.sin(a) * (r - 4), math.cos(a2) * (r * 0.74), math.sin(a2) * (r * 0.74), cls, 'style="stroke-width:3"'))
        rim = r * 0.6
    else:
        s.append(C(0, 0, r, cls, 'style="stroke-width:6"'))
        s.append(C(0, 0, r - 12, cls, 'style="stroke-width:2.5"'))
        rim = r - 12
    hub = max(10, r * 0.16)
    for k in range(n):
        a = 2 * math.pi * k / n + 0.2
        s.append(L(math.cos(a) * hub, math.sin(a) * hub, math.cos(a) * rim, math.sin(a) * rim, cls, 'style="stroke-width:3"'))
    if lug:
        m = 2 * n
        for k in range(m):
            a = 2 * math.pi * k / m
            w = 0.07
            pts = [(math.cos(a - w) * r, math.sin(a - w) * r), (math.cos(a - w * 0.5) * (r + lug), math.sin(a - w * 0.5) * (r + lug)),
                   (math.cos(a + w * 0.5) * (r + lug), math.sin(a + w * 0.5) * (r + lug)), (math.cos(a + w) * r, math.sin(a + w) * r)]
            s.append(P("M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts), cls, 'style="stroke-width:3"'))
    s.append(C(0, 0, hub, cls))
    s.append("</g>")
    return "".join(s)


def at(x, y, inner, extra=""):
    return f'<g transform="translate({f(x)},{f(y)})" {extra}>{inner}</g>'


def tractor(p, lugs=True, driver=True, plowbar=False, cls="d"):
    """Tractor primitivo de perfil, mira a la derecha. Suelo en y=0, eje trasero en (0,-150).
    Ids: {p}-body (grupo que vuelca, centro de bbox = eje trasero), {p}-rw, {p}-fw ruedas."""
    s = [f'<g id="{p}-body">', bbox(0, -150, 520)]
    s.append(f'<path d="M40 -170 L40 -245 L390 -245 L410 -225 L410 -170 Z" class="w" fill="#6F7378" opacity="0"/>')
    s.append(P("M40 -170 L40 -245 L390 -245 L410 -225 L410 -170 Z", cls))
    s.append(P("M60 -170 L380 -170 L370 -120 L80 -120 Z", cls))
    s.append(P("M395 -268 L428 -268 L428 -150 L395 -150 Z", cls))
    for y in range(-258, -155, 14):
        s.append(L(400, y, 423, y, cls, 'style="stroke-width:2"'))
    s.append(P("M300 -245 L300 -318 M290 -318 L310 -318", cls))
    s.append(P("M60 -245 L-8 -298", cls))
    s.append(P("M-40 -304 Q-10 -316 22 -304 Q-10 -292 -40 -304 Z", cls))
    s.append(P("M-20 -170 L-58 -222 M-92 -232 L-40 -222 L-36 -212", cls))
    s.append(P("M-30 -120 L-70 -118", cls))
    if driver:
        s.append(C(-62, -338, 20, cls))
        s.append(P("M-64 -318 L-70 -236 M-66 -296 L-14 -300 M-70 -236 L4 -212 L12 -176", cls))
    s.append(at(330, -75, wheel(f"{p}-fw", 75, 6, 7 if lugs else 0, cls=cls)))
    s.append(at(0, -150, wheel(f"{p}-rw", 150, 10, 14 if lugs else 0, cls=cls)))
    s.append("</g>")
    return "".join(s)


def arrow(x1, y1, x2, y2, color=RUST, w=7, head=26, cls="d", id=""):
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
    h2 = (x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    st = f'style="stroke:{color};stroke-width:{w}"'
    idattr = f'id="{id}"' if id else ""
    return (f'<g {idattr}>' + L(x1, y1, x2, y2, cls, st) +
            P(f"M{f(h1[0])} {f(h1[1])} L{f(x2)} {f(y2)} L{f(h2[0])} {f(h2[1])}", cls, st) + "</g>")


def arc_arrow(cx, cy, r, a0, a1, color=RUST, w=7, cls="d", id=""):
    """Flecha curva de a0 a a1 (grados, sentido horario en pantalla)."""
    r0, r1 = math.radians(a0), math.radians(a1)
    x0, y0 = cx + r * math.cos(r0), cy + r * math.sin(r0)
    x1, y1 = cx + r * math.cos(r1), cy + r * math.sin(r1)
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 1 if a1 > a0 else 0
    t = r1 + (math.pi / 2 if sweep else -math.pi / 2)
    h = 26
    h1 = (x1 - h * math.cos(t - 0.5), y1 - h * math.sin(t - 0.5))
    h2 = (x1 - h * math.cos(t + 0.5), y1 - h * math.sin(t + 0.5))
    st = f'style="stroke:{color};stroke-width:{w}"'
    idattr = f'id="{id}"' if id else ""
    return (f'<g {idattr}>' + P(f"M{f(x0)} {f(y0)} A{f(r)} {f(r)} 0 {large} {sweep} {f(x1)} {f(y1)}", cls, st) +
            P(f"M{f(h1[0])} {f(h1[1])} L{f(x1)} {f(y1)} L{f(h2[0])} {f(h2[1])}", cls, st) + "</g>")


def grains(id, x, y, w, h, n, seed=3, size=16, cls="d"):
    """Granos angulosos de sílice, deterministas."""
    rnd = _rng(seed)
    s = [f'<g id="{id}">']
    for i in range(n):
        gx, gy = x + rnd() * w, y + rnd() * h
        k = 5 + int(rnd() * 3)
        rr = size * (0.55 + rnd() * 0.7)
        pts = []
        for j in range(k):
            a = 2 * math.pi * j / k + rnd() * 0.6
            rad = rr * (0.6 + rnd() * 0.5)
            pts.append(f"{f(gx + math.cos(a) * rad)} {f(gy + math.sin(a) * rad)}")
        d = "M" + " L".join(pts) + " Z"
        s.append(f'<path d="{d}" class="w g{i%3}" fill="#B9A58A" opacity="0"/>')
        s.append(P(d, cls + " grain", 'style="stroke-width:2.5"'))
    s.append("</g>")
    return "".join(s)


def _rng(seed):
    state = [seed * 9301 + 49297]

    def r():
        state[0] = (state[0] * 9301 + 49297) % 233280
        return state[0] / 233280
    return r


def terrain(seed=5, y=780, amp=38, step=60, x0=-40, x1=1960):
    rnd = _rng(seed)
    pts = []
    x = x0
    while x <= x1:
        pts.append(f"{f(x)} {f(y + (rnd() - 0.5) * 2 * amp)}")
        x += step * (0.7 + rnd() * 0.6)
    return "M" + " L".join(pts)


def truck(p, cls="d"):
    s = [P("M-160 -40 L-160 -230 L285 -230 L285 -40 Z", cls),
         '<path d="M-160 -40 L-160 -230 L285 -230 L285 -40 Z" class="w" fill="#A9B9C4" opacity=".35"/>',
         P("M300 -40 L300 -190 L380 -190 L420 -110 L420 -40 Z", cls),
         P("M318 -175 L368 -175 L398 -118 L318 -118 Z", cls), P("M-172 -40 L428 -40", cls)]
    for i, x in enumerate((-90, 30, 350)):
        s.append(at(x, -38, wheel(f"{p}-w{i}", 36, 5, cls=cls)))
    return "".join(s)


def dial(p, cx, cy, r, label_lo="", label_hi="", cls="d"):
    """Esfera semicircular. Aguja {p}-needle: girar de -70 (bajo) a +70 (alto)."""
    s = [f'<g id="{p}-face">', P(f"M{f(cx-r)} {f(cy)} A{f(r)} {f(r)} 0 0 1 {f(cx+r)} {f(cy)}", cls, 'style="stroke-width:6"')]
    for k in range(15):
        a = math.radians(-160 + k * (140 / 14))
        r0 = r * (0.82 if k % 7 == 0 else 0.88)
        s.append(L(cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r * 0.97, cy + math.sin(a) * r * 0.97, cls, 'style="stroke-width:3"'))
    a0, a1 = math.radians(-160), math.radians(-128)
    s.append(P(f"M{f(cx+math.cos(a0)*r*0.72)} {f(cy+math.sin(a0)*r*0.72)} A{f(r*0.72)} {f(r*0.72)} 0 0 1 {f(cx+math.cos(a1)*r*0.72)} {f(cy+math.sin(a1)*r*0.72)}", cls, 'style="stroke:#A2502A;stroke-width:10"'))
    s.append(P(f"M{f(cx-r)} {f(cy)} L{f(cx+r)} {f(cy)}", cls, 'style="stroke-width:3"'))
    s.append("</g>")
    s.append(at(cx, cy, f'<g id="{p}-needle">{bbox(0, 0, r)}' + P(f"M0 14 L0 {f(-r*0.8)}", "d", 'style="stroke-width:7"') +
             '<circle r="16" fill="#2A231D"/></g>'))
    return "".join(s)


def defs(p):
    return f'''<svg width="0" height="0" style="position:absolute"><defs>
<filter id="{p}-wob" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter>
<filter id="{p}-wash" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="2"/><feDisplacementMap in="SourceGraphic" scale="22"/><feGaussianBlur stdDeviation="1.2"/></filter>
</defs></svg>'''


CSS = """
#root{position:absolute;inset:0;overflow:hidden;background:#EEE7D8;font-family:'Oswald',sans-serif;color:#2A231D}
#root .layer{position:absolute;inset:0;overflow:hidden}
#root .paper{position:absolute;inset:0;background:#EEE7D8}
#root .fibre{position:absolute;inset:0;width:1920px;height:1080px;opacity:.16;mix-blend-mode:multiply}
#root svg.art{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible}
#root .d{fill:none;stroke:#2A231D;stroke-width:4;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1 1;stroke-dashoffset:1}
#root .s{fill:none;stroke:#2A231D;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}
#root .w{stroke:none}
#root .pd{opacity:0}
#root .cam{position:absolute;inset:0;will-change:transform}
#root .cam img{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover}
#root .t{position:absolute;margin:0;font-weight:700;text-transform:uppercase;letter-spacing:.02em;line-height:1.02;white-space:nowrap}
#root .lbl{position:absolute;margin:0;font-weight:500;font-size:34px;letter-spacing:.03em;text-transform:uppercase;white-space:nowrap}
#root .num{position:absolute;margin:0;font-family:'League Gothic',sans-serif;line-height:.85;color:#A2502A}
#root .rust{color:#A2502A}
#root .strip{position:absolute;background:#EEE7D8;padding:18px 34px 20px;box-shadow:0 6px 18px rgba(0,0,0,.25)}
#root .strike{position:absolute;height:9px;background:#A2502A;border-radius:5px;transform-origin:0 50%}
"""

FIBRE = """<svg class="fibre" viewBox="0 0 1920 1080"><filter id="{p}-fib"><feTurbulence type="fractalNoise" baseFrequency="0.9 0.06" numOctaves="3" seed="11"/><feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.28  0 0 0 0 0.2  0 0 0 0.9 0"/></filter><rect width="1920" height="1080" filter="url(#{p}-fib)"/></svg>"""

JS = """
const tl = gsap.timeline({ paused: true });
const draw = (s, t, d = 1, st = 0, e = "power1.inOut") => {
  const pd = [...new Set(gsap.utils.toArray(s).map((el) => el.parentNode && el.parentNode.querySelector(":scope > .pd")).filter(Boolean))];
  if (pd.length) tl.fromTo(pd, { opacity: 0 }, { opacity: 1, duration: 0.01, immediateRender: false }, t + d * 0.85);
  return tl.fromTo(s, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: e, stagger: st }, t);
};
const wash = (s, t, d = 0.9, o = 1) => tl.fromTo(s, { opacity: 0 }, { opacity: o, duration: d, ease: "power2.out" }, t);
const print = (s, t, d = 0.6) => tl.fromTo(s, { clipPath: "inset(-30% 100% -30% -2%)" }, { clipPath: "inset(-30% -2% -30% -2%)", duration: d, ease: "power3.out" }, t);
const stamp = (s, t) => tl.fromTo(s, { opacity: 0, scale: 1.35 }, { opacity: 1, scale: 1, duration: 0.35, ease: "expo.out" }, t);
const strike = (s, t, d = 0.45) => tl.fromTo(s, { scaleX: 0 }, { scaleX: 1, duration: d, ease: "power2.inOut" }, t);
const out = (s, t, d = 0.4) => tl.to(s, { opacity: 0, duration: d, ease: "power2.in" }, t);
const cam = (s, t, d, a, b) => tl.fromTo(s, a, { ...b, duration: d, ease: "sine.inOut" }, t);
const spin = (s, t, d, deg) => tl.fromTo(s, { rotation: 0 }, { rotation: deg, duration: d, ease: "none", transformOrigin: "50% 50%" }, t);
"""


def build_chapter(ch):
    src = open(f"{ROOT}/tools/src/{ch}.html").read()
    lines = TIMING[ch]["lines"]

    def tsub(m):
        lid, end, off = m.group(1), m.group(2), m.group(3)
        v = lines[lid]["end" if end else "start"] + (float(off) if off else 0)
        return f"{v:.2f}"
    src = re.sub(r"@\{([a-z0-9]+)(\.e)?([+-][0-9.]+)?\}", tsub, src)
    ns = dict(globals())
    ns.update(P_=ch, DUR=TIMING[ch]["duration"],
              T=lambda lid, end=False: lines[lid]["end" if end else "start"])
    src = src.replace("{{CSS}}", CSS).replace("{{JS}}", JS + f"const DUR = {TIMING[ch]['duration']:.2f};\n")
    src = src.replace("{{DEFS}}", defs(ch)).replace("{{FIBRE}}", FIBRE.replace("{p}", ch))
    src = src.replace("{{P}}", ch).replace("{{DUR}}", f"{TIMING[ch]['duration']:.2f}")
    src = re.sub(r"\{\{(.+?)\}\}", lambda m: str(eval(m.group(1), ns)), src, flags=re.S)
    os.makedirs(f"{ROOT}/compositions", exist_ok=True)
    open(f"{ROOT}/compositions/{ch}.html", "w").write(src)


def _len(path):
    import subprocess
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())


def build_index():
    starts, t = [], 0.0
    for ch in ORDER:
        starts.append(round(t, 2))
        t += TIMING[ch]["duration"]
    total = round(t, 2)
    bounds = starts + [total]
    hosts, audio, sfx = [], [], []
    whooshes = ["whoosh-short", "whoosh", "whoosh-cinematic"]
    for i, ch in enumerate(ORDER):
        st, d = bounds[i], round(bounds[i + 1] - bounds[i], 2)
        hosts.append(f'''      <div id="{ch}" class="clip" data-composition-id="{ch}" data-composition-src="compositions/{ch}.html"
        data-start="{st:.2f}" data-duration="{d:.2f}" data-track-index="1" data-track-kind="graphics"
        data-width="1920" data-height="1080"></div>''')
        audio.append(f'      <audio id="vo-{ch}" class="clip" src="assets/vo/{ch}.wav" data-start="{st:.2f}" data-duration="{d:.2f}" data-track-index="3" data-volume="1"></audio>')
        if i > 0:
            w = whooshes[(i - 1) % 3]
            ln = _len(f"{ROOT}/assets/sfx/{w}.mp3")
            sfx.append(f'      <audio id="sfx-cut-{ch}" class="clip" src="assets/sfx/{w}.mp3" data-start="{max(st-0.25,0):.2f}" data-duration="{min(ln, 2.5):.2f}" data-track-index="4" data-volume="0.35"></audio>')
    flip = bounds[1] + TIMING["hito1"]["lines"]["h1h"]["start"] + 2.95 + 0.7 - 0.07
    sfx.append(f'      <audio id="sfx-vuelco" class="clip" src="assets/sfx/impact-bass-1.mp3" data-start="{flip:.2f}" data-duration="{_len(ROOT + "/assets/sfx/impact-bass-1.mp3"):.2f}" data-track-index="4" data-volume="0.55"></audio>')
    html = open(f"{ROOT}/tools/src/index.html").read()
    html = html.replace("{{TOTAL}}", f"{total:.2f}").replace("{{HOSTS}}", "\n".join(hosts))
    html = html.replace("{{AUDIO}}", "\n".join(audio + sfx))
    open(f"{ROOT}/index.html", "w").write(html)
    return total


if __name__ == "__main__":
    only = sys.argv[1:] or ORDER
    for ch in only:
        build_chapter(ch)
    print("total", round(build_index(), 2))
