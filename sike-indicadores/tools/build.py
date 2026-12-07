"""Construye compositions/*.html e index.html del video SIKE a partir de vo_timing.json.
Cada capítulo es una función que devuelve capas (HTML) y animaciones (JS) sincronizadas con la voz.
Uso: python3 tools/build.py   (volver a correr tras regenerar la voz)
"""
import json, os, subprocess, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMING = json.load(open(f"{ROOT}/vo_timing.json"))
ORDER = ["gancho", "mentalidad", "ind1", "ind2", "ind3", "ind4", "ind5", "revelacion", "cierre"]
HOLD = {"ind1": 5.0, "ind2": 5.0, "ind3": 5.0, "ind4": 5.0, "ind5": 5.0, "cierre": 3.0, "gancho": .6, "revelacion": .6}
# capas que se alternan en el mismo lugar (nunca visibles a la vez)
ALLOW = {"ind4": ["d-qk", "d-lk", "d-big"] + [f"d-q{i}" for i in range(6)] + [f"d-l{i}" for i in range(5)],
         "ind3": ["c-cpk", "c-cp1t", "c-cp2t"], "cierre": ["z-big"], "ind5": [f"e-fl{i}" for i in range(4)] + ["e-frs", "e-frt", "e-frn"]}
FONTS = open(f"{ROOT}/tools/fonts.css").read()

NAVY, CARD, EDGE = "#0B132B", "#121C3B", "#22305A"
WHITE, SOFT, MUTED = "#FFFFFF", "#C7D0E0", "#7D89A6"
TEAL, BLUE, GREEN, RED, YEL = "#00A69C", "#0D47A1", "#00A651", "#E30613", "#FFA400"
NAMES = ["Cumplimiento comercial", "Demanda y capacidad", "Recuperación de valor", "Costo de bienes vendidos", "Rentabilidad"]

CSS = f"""
{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;background:{NAVY};font-family:'Noto Sans',sans-serif;color:{WHITE}}}
#root .bg{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.028) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.028) 1px,transparent 1px);background-size:96px 96px}}
#root .layer{{position:absolute;inset:0;overflow:hidden}}
#root .a{{position:absolute;margin:0}}
#root .card{{position:absolute;background:{CARD};border:2px solid {EDGE};border-radius:18px}}
#root .k{{position:absolute;margin:0;font-weight:700;font-size:28px;letter-spacing:.13em;text-transform:uppercase;color:{TEAL};white-space:nowrap}}
#root .h1{{position:absolute;margin:0;font-weight:900;font-size:84px;line-height:1.05;letter-spacing:-.01em}}
#root .h2{{position:absolute;margin:0;font-weight:800;font-size:54px;line-height:1.12}}
#root .h3{{position:absolute;margin:0;font-weight:700;font-size:38px;line-height:1.2}}
#root .b{{position:absolute;margin:0;font-weight:500;font-size:32px;line-height:1.35;color:{SOFT}}}
#root .s{{position:absolute;margin:0;font-weight:500;font-size:28px;line-height:1.3;color:{MUTED}}}
#root .num{{position:absolute;margin:0;font-weight:900;line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums}}
#root .pill{{position:absolute;margin:0;padding:14px 26px;border-radius:999px;font-weight:700;font-size:28px;white-space:nowrap;border:2px solid {EDGE};background:{CARD}}}
#root .bar{{position:absolute;transform-origin:0 50%}}
#root .barv{{position:absolute;transform-origin:50% 100%}}
#root .ok{{color:{GREEN}}} #root .bad{{color:{RED}}} #root .yel{{color:{YEL}}} #root .teal{{color:{TEAL}}} #root .mut{{color:{MUTED}}} #root .soft{{color:{SOFT}}}
#root .c{{text-align:center}}
#root .row{{position:absolute;display:flex;align-items:center;font-size:30px;font-weight:500;color:{SOFT}}}
#root .row>span{{display:block}}
#root .hl{{position:absolute;border-radius:10px;background:rgba(255,164,0,.14);border:2px solid {YEL};opacity:0}}
#root .line{{position:absolute;height:3px;background:{EDGE};transform-origin:0 50%}}
#root .strike{{position:absolute;height:6px;background:{RED};border-radius:3px;transform-origin:0 50%}}
#root .tag{{position:absolute;left:96px;top:58px;font-weight:700;font-size:28px;letter-spacing:.1em;text-transform:uppercase;color:{MUTED};white-space:nowrap}}
#root .prog{{position:absolute;right:96px;top:62px;display:flex;gap:10px}}
#root .prog i{{display:block;width:46px;height:8px;border-radius:4px;background:{EDGE}}}
#root .prog i.on{{background:{TEAL}}}
#root .wm{{position:absolute;right:90px;bottom:48px;width:210px;opacity:.9}}
#root .dot{{position:absolute;border-radius:50%}}
#root .sq{{position:absolute;width:50px;height:50px;border-radius:8px;background:{EDGE}}}
"""

JS = """
const tl = gsap.timeline({ paused: true });
const IN = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, y: o.y ?? 30, x: o.x ?? 0 }, { opacity: 1, y: 0, x: 0, duration: o.d ?? .6, ease: 'power3.out', stagger: o.st ?? 0 }, t);
const POP = (s, t, o = {}) => tl.fromTo(s, { opacity: 0, scale: o.from ?? .8 }, { opacity: 1, scale: 1, duration: o.d ?? .5, ease: 'back.out(1.7)', stagger: o.st ?? 0 }, t);
const OUT = (s, t, d = .4) => tl.to(s, { opacity: 0, duration: d, ease: 'power2.in' }, t);
const DIM = (s, t, o = .3) => tl.to(s, { opacity: o, duration: .5, ease: 'power2.out' }, t);
const GROW = (s, t, d = .9, st = 0) => tl.fromTo(s, { scaleX: 0 }, { scaleX: 1, duration: d, ease: 'power3.inOut', stagger: st }, t);
const GROWY = (s, t, d = .9, st = 0) => tl.fromTo(s, { scaleY: 0 }, { scaleY: 1, duration: d, ease: 'power3.out', stagger: st }, t);
const TO = (s, t, v, d = .6) => tl.to(s, { ...v, duration: d, ease: 'power2.inOut' }, t);
const SET = (s, t, v) => tl.set(s, v, t);
const COUNT = (s, t, a, b, d, fmt) => { const el = document.querySelector(s), o = { v: a }; el.textContent = fmt(a);
  tl.fromTo(o, { v: a }, { v: b, duration: d, ease: 'power2.out', onUpdate: () => { el.textContent = fmt(o.v); } }, t); };
const nf = (v, dec = 0) => v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
"""


# ---------- capítulo ----------
class Ch:
    def __init__(self, id):
        self.id, self.L = id, TIMING[id]["lines"]
        self.dur = round(TIMING[id]["duration"] + HOLD.get(id, 0), 2)
        self.layers, self.js, self.n = [], [], 0

    def s(self, lid, off=0): return round(self.L[lid]["start"] + off, 2)
    def e(self, lid, off=0): return round(self.L[lid]["end"] + off, 2)
    def p(self, lid, frac):  # punto dentro de la línea (fracción de su duración)
        a, b = self.L[lid]["start"], self.L[lid]["end"]
        return round(a + (b - a) * frac, 2)

    def layer(self, t0, t1, inner, z=1):
        self.n += 1
        lid = f"{self.id}-L{self.n}"
        t1 = min(t1, self.dur)
        self.layers.append(f'<div id="{lid}" class="clip layer" data-start="{t0:.2f}" data-duration="{t1 - t0:.2f}" data-track-index="1" style="z-index:{z}">{inner}</div>')
        return lid

    def a(self, line): self.js.append(line)

    def decision(self, t0, q):
        p = self.id
        inner = (f'<div id="{p}-dc" class="card" style="left:260px;top:330px;width:1400px;height:420px;border-color:{YEL}"></div>'
                 f'<div id="{p}-db" class="a" style="left:260px;top:330px;width:14px;height:420px;background:{YEL};border-radius:18px 0 0 18px"></div>'
                 f'<p id="{p}-dk" class="k" style="left:340px;top:400px;color:{YEL}">La decisión directiva</p>'
                 f'<p id="{p}-dq" class="h2" style="left:340px;top:470px;width:1240px">{H.escape(q)}</p>')
        self.layer(t0, self.dur, inner, z=5)
        self.a(f"IN('#{p}-dc,#{p}-db', {t0 + .05});IN('#{p}-dk', {t0 + .35});IN('#{p}-dq', {t0 + .6}, {{d:.8}});")

    def title(self, n, name, t1):
        p = self.id
        inner = (f'<p id="{p}-tn" class="num teal" style="left:180px;top:300px;font-size:300px">0{n}</p>'
                 f'<p id="{p}-tk" class="k" style="left:640px;top:390px">Indicador {n} de 5</p>'
                 f'<p id="{p}-tt" class="h1" style="left:640px;top:440px;width:1150px">{H.escape(name)}</p>'
                 f'<div id="{p}-tl" class="bar" style="left:640px;top:{440 + (230 if len(name) > 22 else 130)}px;width:520px;height:8px;background:{TEAL};border-radius:4px"></div>')
        self.layer(0, t1, inner)
        self.a(f"IN('#{p}-tn', .15, {{x:-60, y:0, d:.8}});IN('#{p}-tk', .4);IN('#{p}-tt', .55);GROW('#{p}-tl', .9, .8);OUT('#{p}-tn,#{p}-tk,#{p}-tt,#{p}-tl', {t1 - .45});")

    def chrome(self, tag, active=None):
        prog = "".join(f'<i class="{"on" if active is not None and (i <= active) else ""}"></i>' for i in range(5))
        self.layers.insert(0, f'<div class="bg" id="{self.id}-bg"></div><p class="tag" id="{self.id}-tag">{H.escape(tag)}</p>'
                              f'<div class="prog">{prog}</div><img class="wm" src="assets/brand/logo-horizontal-neg.png" alt="SIKE" />')

    def html(self):
        body = "".join(self.layers)
        for i in ALLOW.get(self.id, []):
            body = body.replace(f'id="{i}"', f'id="{i}" data-layout-allow-overlap')
        return f'''<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{self.id}" data-width="1920" data-height="1080">
    {body}
  </div>
  <script>
{JS}
{chr(10).join(self.js)}
tl.fromTo('#{self.id}-bg', {{backgroundPosition:'0px 0px'}}, {{backgroundPosition:'{int(self.dur * 6)}px {int(self.dur * 3)}px', duration:{self.dur:.2f}, ease:'none'}}, 0);
tl.set({{}}, {{}}, {self.dur:.2f});
window.__timelines = window.__timelines || {{}};
window.__timelines["{self.id}"] = tl;
  </script>
</template>
'''


def esc(s): return H.escape(s)


def txt(id, cls, x, y, text, style="", w=None):
    ws = f"width:{w}px;" if w else ""
    return f'<p id="{id}" class="{cls}" style="left:{x}px;top:{y}px;{ws}{style}">{text}</p>'


def box(id, x, y, w, h, style="", cls="card"):
    return f'<div id="{id}" class="{cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>'


def pill(id, x, y, text, style=""):
    return f'<p id="{id}" class="pill" style="left:{x}px;top:{y}px;{style}">{text}</p>'


def check(color=GREEN):
    return f'<span style="color:{color};font-weight:900">✓</span>'


# ---------- capítulos ----------
def gancho():
    c = Ch("gancho"); p = "g"
    # A · tablero en verde, luego el estado de resultados en rojo
    cards = [("OEE", "90%", "Meta alcanzada", "g02", 0, 90, "%"),
             ("Productividad vs. meta", "105%", "Meta superada", "g03", 0, 105, "%"),
             ("Fallas de equipos", "↓", "A la baja", "g04", None, None, "")]
    inner = txt(f"{p}-k", "k", 150, 150, "Reunión de resultados del mes")
    for i, (lab, val, badge, lid, a, b, suf) in enumerate(cards):
        x = 150 + i * 560
        inner += box(f"{p}-c{i}", x, 230, 500, 330)
        inner += txt(f"{p}-cl{i}", "s", x + 40, 270, esc(lab).upper(), "letter-spacing:.08em;font-weight:700")
        inner += txt(f"{p}-cv{i}", "num ok", x + 36, 320, val, "font-size:150px")
        inner += pill(f"{p}-cb{i}", x + 40, 482, f'{check()}&nbsp; {esc(badge)}', f"font-size:28px;padding:8px 20px;color:{GREEN};border-color:{GREEN}")
    inner += txt(f"{p}-all", "h3 ok", 150, 610, "Todos los indicadores en verde.", "")
    # estado de resultados
    inner += box(f"{p}-pl", 150, 640, 1620, 330, f"border-color:{RED}")
    inner += txt(f"{p}-plk", "k", 200, 680, "Estado de resultados · Director financiero", f"color:{RED}")
    inner += txt(f"{p}-mbl", "s", 200, 740, "MARGEN BRUTO", "letter-spacing:.08em;font-weight:700")
    inner += txt(f"{p}-mbv", "num", 200, 780, "20%", "font-size:120px")
    inner += txt(f"{p}-mbd", "h3 bad", 470, 840, "−10 pp")
    inner += txt(f"{p}-ubl", "s", 900, 740, "UTILIDAD BRUTA", "letter-spacing:.08em;font-weight:700")
    inner += txt(f"{p}-ubv", "num bad", 900, 760, "−33%", "font-size:180px")
    c.layer(0, c.s("g07"), inner)
    c.a(f"IN('#{p}-k', .3);")
    for i, (lab, val, badge, lid, a, b, suf) in enumerate(cards):
        t = c.s(lid)
        c.a(f"IN('#{p}-c{i},#{p}-cl{i}', {.6 + i * .25});IN('#{p}-cv{i}', {t + .25});POP('#{p}-cb{i}', {c.p(lid, .75)});")
        if a is not None:
            c.a(f"COUNT('#{p}-cv{i}', {t + .25}, {a}, {b}, 1.2, v => Math.round(v) + '{suf}');")
    t5 = c.s("g05")
    c.a(f"IN('#{p}-all', {t5});TO('#{p}-c0,#{p}-c1,#{p}-c2', {t5 + .2}, {{borderColor:'{GREEN}'}}, .5);")
    t6 = c.s("g06")
    c.a(f"OUT('#{p}-all', {t6});TO('#{p}-c0,#{p}-c1,#{p}-c2', {t6}, {{borderColor:'{EDGE}'}}, .4);")
    c.a(f"IN('#{p}-pl,#{p}-plk', {c.p('g06', .25)});IN('#{p}-mbl,#{p}-mbv', {c.p('g06', .35)});IN('#{p}-mbd', {c.p('g06', .45)});")
    c.a(f"IN('#{p}-ubl', {c.p('g06', .62)});POP('#{p}-ubv', {c.p('g06', .78)}, {{from:1.3, d:.45}});")
    c.a(f"COUNT('#{p}-ubv', {c.p('g06', .78)}, 0, -33, .9, v => '−' + Math.abs(Math.round(v)) + '%');")
    c.a(f"TO('#{p}-cv0,#{p}-cv1,#{p}-cv2', {c.p('g06', .9)}, {{color:'{MUTED}'}}, .6);")
    # B · ¿Cómo es posible?
    c.layer(c.s("g07"), c.s("g08"), txt(f"{p}-q", "h1 c", 0, 470, "¿Cómo es posible?", "font-size:120px", 1920))
    c.a(f"POP('#{p}-q', {c.s('g07')}, {{from:.9}});")
    # C · eficiente ≠ rentable
    inner = (box(f"{p}-e1", 200, 330, 640, 380) + txt(f"{p}-e1k", "k", 260, 380, "Procesos") +
             txt(f"{p}-e1t", "h2", 260, 430, "Eficientes", "", 520) + txt(f"{p}-e1s", "b", 260, 520, "Indicadores en verde", "", 520) +
             txt(f"{p}-ne", "num yel c", 840, 410, "≠", "font-size:200px", 240) +
             box(f"{p}-e2", 1080, 330, 640, 380, f"border-color:{YEL}") + txt(f"{p}-e2k", "k", 1140, 380, "Operación", f"color:{YEL}") +
             txt(f"{p}-e2t", "h2", 1140, 430, "Rentable", "", 520) + txt(f"{p}-e2s", "b", 1140, 520, "Genera valor económico", "", 520))
    c.layer(c.s("g08"), c.s("g09"), inner)
    c.a(f"IN('#{p}-e1,#{p}-e1k,#{p}-e1t,#{p}-e1s', {c.s('g08')}, {{st:.08}});POP('#{p}-ne', {c.p('g08', .45)});IN('#{p}-e2,#{p}-e2k,#{p}-e2t,#{p}-e2s', {c.p('g08', .6)}, {{st:.08}});")
    # D · título
    inner = (f'<img id="{p}-lg" src="assets/brand/logo-vertical-neg.png" alt="SIKE" class="a" style="left:830px;top:110px;width:260px" />' +
             txt(f"{p}-tt", "h1 c", 160, 420, "Los 5 indicadores que todo<br>Director de Operaciones debe dominar", "font-size:76px", 1600))
    for i, n in enumerate(NAMES):
        inner += pill(f"{p}-n{i}", [230, 760, 1260, 480, 1010][i], 680 if i < 3 else 780, f'<span class="teal">0{i + 1}</span>&nbsp; {esc(n)}', "font-size:28px;padding:12px 18px")
    c.layer(c.s("g09"), c.dur, inner)
    t = c.s("g09")
    c.a(f"POP('#{p}-lg', {t});IN('#{p}-tt', {t + .5}, {{d:.8}});IN('{','.join(f'#{p}-n{i}' for i in range(5))}', {c.p('g09', .55)}, {{st:.25}});")
    c.chrome("SIKE · Dirección de operaciones")
    return c


def mentalidad():
    c = Ch("mentalidad"); p = "m"
    rows = [("Incrementar el OEE", "Recuperar la capacidad necesaria"), ("Reducir desperdicios", "Proteger el margen"),
            ("Incrementar productividad", "Optimizar recursos"), ("Reducir costos", "Maximizar la generación de valor")]
    inner = (txt(f"{p}-hl", "k", 200, 220, "Gestionar procesos", f"color:{MUTED}") + txt(f"{p}-hr", "k", 1040, 220, "Dirigir operaciones"))
    for i, (l, r) in enumerate(rows):
        y = 290 + i * 150
        inner += box(f"{p}-l{i}", 200, y, 680, 116) + txt(f"{p}-lt{i}", "h3 soft", 240, y + 32, esc(l), "font-weight:600")
        inner += txt(f"{p}-ar{i}", "h2 teal c", 880, y + 18, "→", "", 160)
        inner += box(f"{p}-r{i}", 1040, y, 680, 116, f"border-color:{TEAL}") + txt(f"{p}-rt{i}", "h3", 1080, y + 32, esc(r))
    c.layer(0, c.s("m03"), inner)
    c.a(f"IN('#{p}-hl', .3);IN('{','.join(f'#{p}-l{i},#{p}-lt{i}' for i in range(4))}', {c.p('m01', .3)}, {{st:.12}});")
    c.a(f"IN('#{p}-hr', {c.s('m02')});" + "".join(f"IN('#{p}-ar{i}', {c.p('m02', .3) + i * .3}, {{x:-30,y:0}});IN('#{p}-r{i},#{p}-rt{i}', {c.p('m02', .4) + i * .3});" for i in range(4)))
    # B · ya no una máquina: todo el negocio
    parts = ["Una máquina", "Una línea de producción", "Un departamento"]
    inner = box(f"{p}-biz", 220, 250, 1480, 560, f"border-color:{TEAL};border-style:dashed;background:transparent")
    inner += txt(f"{p}-bk", "k", 270, 290, "Todas las partes del negocio")
    for i, s in enumerate(parts):
        inner += pill(f"{p}-pt{i}", 300 + i * 470, 470, esc(s), "font-size:32px;padding:22px 34px")
    inner += txt(f"{p}-int", "h2 c", 220, 640, "¿Cómo interactúan entre sí?", "", 1480)
    c.layer(c.s("m03"), c.s("m05"), inner)
    c.a("".join(f"IN('#{p}-pt{i}', {c.p('m03', .2 + i * .22)});" for i in range(3)))
    c.a(f"IN('#{p}-biz,#{p}-bk', {c.s('m04')});IN('#{p}-int', {c.p('m04', .4)});")
    # C · cuatro preguntas
    qs = [("Demanda", "¿Qué debo atender?"), ("Capacidad", "¿Qué tengo disponible?"), ("Costo", "¿Cuánto me cuesta utilizarla?"), ("Valor", "¿Qué valor económico genero?")]
    inner = ""
    for i, (k, q) in enumerate(qs):
        x = 150 + i * 412
        inner += box(f"{p}-q{i}", x, 330, 380, 380) + txt(f"{p}-qn{i}", "num teal", x + 36, 370, f"{i + 1}", "font-size:90px")
        inner += txt(f"{p}-qk{i}", "h3", x + 36, 490, esc(k)) + txt(f"{p}-qt{i}", "b", x + 36, 550, esc(q), "", 310)
    c.layer(c.s("m05"), c.s("m06"), inner)
    for i, fr in enumerate([.0, .28, .52, .78]):
        c.a(f"IN('#{p}-q{i},#{p}-qn{i},#{p}-qk{i},#{p}-qt{i}', {c.p('m05', fr)}, {{st:.06}});")
    # D · los cinco indicadores
    inner = txt(f"{p}-5k", "k", 300, 200, "Los cinco indicadores")
    for i, n in enumerate(NAMES):
        y = 270 + i * 128
        inner += box(f"{p}-5b{i}", 300, y, 1320, 104) + txt(f"{p}-5n{i}", "h2 teal", 350, y + 18, f"0{i + 1}") + txt(f"{p}-5t{i}", "h2", 500, y + 18, esc(n))
    c.layer(c.s("m06"), c.dur, inner)
    c.a(f"IN('#{p}-5k', {c.s('m06')});IN('{','.join(f'#{p}-5b{i},#{p}-5n{i},#{p}-5t{i}' for i in range(5))}', {c.p('m06', .2)}, {{st:.06}});")
    c.chrome("El cambio de mentalidad")
    return c


def ind1():
    c = Ch("ind1"); p = "a"
    c.title(1, "Cumplimiento de los compromisos comerciales", c.s("a02"))
    # A · empieza con el cliente
    nodes = ["Cliente", "Pedidos", "Programa de producción", "Entrega al cliente"]
    inner = txt(f"{p}-np", "h2 c", 0, 200, "No comienza dentro de la planta.", "", 1920)
    xs = [150, 560, 970, 1400]; ws = [330, 330, 360, 370]
    for i, n in enumerate(nodes):
        inner += box(f"{p}-n{i}", xs[i], 400, ws[i], 150, f"border-color:{TEAL if i == 0 else EDGE}") + txt(f"{p}-nt{i}", "h3 c", xs[i], 450, esc(n), "font-size:32px", ws[i])
        if i:
            inner += txt(f"{p}-na{i}", "h2 teal c", xs[i] - 80, 432, "→", "", 80)
    chk = ["En la cantidad correcta", "En el momento correcto", "Con las especificaciones acordadas"]
    for i, s in enumerate(chk):
        inner += pill(f"{p}-ck{i}", 230 + i * 520, 660, f'{check()}&nbsp; {esc(s)}', "font-size:28px")
    c.layer(c.s("a02"), c.s("a06"), inner)
    c.a(f"IN('#{p}-np', {c.s('a02')});DIM('#{p}-np', {c.s('a03')}, .35);IN('#{p}-n0,#{p}-nt0', {c.s('a03')});")
    c.a("".join(f"IN('#{p}-na{i}', {c.p('a04', .15 + i * .2)}, {{x:-20,y:0}});IN('#{p}-n{i},#{p}-nt{i}', {c.p('a04', .2 + i * .2)});" for i in range(1, 4)))
    c.a("".join(f"POP('#{p}-ck{i}', {c.p('a05', .05 + i * .32)});" for i in range(3)))
    # B · OTIF
    inner = (txt(f"{p}-ot", "num teal c", 0, 190, "OTIF", "font-size:220px", 1920) + txt(f"{p}-ots", "h2 c", 0, 430, "On Time In Full", "", 1920) +
             box(f"{p}-fb", 260, 600, 1400, 180) +
             txt(f"{p}-f", "h3 c", 260, 650, f'OTIF = <span class="teal">(Pedidos completos y a tiempo ÷ Pedidos comprometidos)</span> × 100', "font-size:36px", 1400))
    c.layer(c.s("a06"), c.s("a07"), inner)
    c.a(f"IN('#{p}-ot', {c.p('a06', .5)});IN('#{p}-ots', {c.p('a06', .7)});IN('#{p}-fb,#{p}-f', {c.e('a06', .2)});")
    # C · cien pedidos
    inner = ""
    for i in range(100):
        r, q = divmod(i, 10)
        inner += f'<div id="{p}-q{i}" class="sq" style="left:{190 + q * 62}px;top:{230 + r * 62}px"></div>'
    inner += (txt(f"{p}-c1", "b", 1000, 260, "100 pedidos comprometidos en la semana", "", 800) +
              txt(f"{p}-c2", "b", 1000, 330, f'<span class="teal">■</span> 90 completos y a tiempo', "", 800) +
              txt(f"{p}-c3", "b", 1000, 390, f'<span class="bad">■</span> 10 incompletos o tarde', "", 800) +
              txt(f"{p}-ck", "k", 1000, 520, "Tu OTIF") + txt(f"{p}-cv", "num teal", 990, 560, "90%", "font-size:220px") +
              txt(f"{p}-cn", "b", 1000, 810, "¿Basta con conocer el porcentaje?", "", 800))
    c.layer(c.s("a07"), c.s("a10"), inner)
    t = c.s("a07")
    c.a(f"POP('{','.join(f'#{p}-q{i}' for i in range(100))}', {t}, {{st:.012, d:.3, from:.4}});IN('#{p}-c1', {t + .3});")
    c.a(f"tl.to('{','.join(f'#{p}-q{i}' for i in range(90))}', {{backgroundColor:'{TEAL}', duration:.25, stagger:.01}}, {c.p('a07', .6)});")
    c.a(f"tl.to('{','.join(f'#{p}-q{i}' for i in range(90, 100))}', {{backgroundColor:'{RED}', duration:.25, stagger:.04}}, {c.p('a07', .85)});")
    c.a(f"IN('#{p}-c2', {c.p('a07', .6)});IN('#{p}-c3', {c.p('a07', .85)});IN('#{p}-ck', {c.s('a08')});IN('#{p}-cv', {c.s('a08')});COUNT('#{p}-cv', {c.s('a08')}, 0, 90, 1.2, v => Math.round(v) + '%');")
    c.a(f"IN('#{p}-cn', {c.p('a09', .5)});")
    # D · lo que necesito saber
    qs = ["¿Cuáles fueron los clientes afectados?", "¿Qué volumen dejamos de entregar?", "¿Qué ingresos están en riesgo?",
          "¿Qué restricciones provocaron el incumplimiento?", "¿Existe riesgo de perder al cliente?"]
    inner = txt(f"{p}-nk", "h2", 260, 190, "Necesito saber:")
    for i, q in enumerate(qs):
        y = 300 + i * 120
        inner += box(f"{p}-qb{i}", 260, y, 1400, 96) + f'<div id="{p}-qd{i}" class="dot" style="left:300px;top:{y + 36}px;width:24px;height:24px;background:{YEL}"></div>'
        inner += txt(f"{p}-qt{i}", "h3", 360, y + 22, esc(q), "font-size:36px")
    c.layer(c.s("a10"), c.s("a16"), inner)
    c.a(f"IN('#{p}-nk', {c.s('a10')});" + "".join(f"IN('#{p}-qb{i},#{p}-qd{i},#{p}-qt{i}', {c.s(f'a1{i + 1}')}, {{x:-30,y:0}});" for i in range(5)))
    # E · productiva pero fallándole al cliente
    inner = (box(f"{p}-pa", 200, 260, 720, 320, f"border-color:{GREEN}") + txt(f"{p}-pak", "k", 250, 310, "La planta", f"color:{GREEN}") +
             txt(f"{p}-pat", "h2", 250, 360, f"Altamente productiva&nbsp;{check()}", "", 640) +
             box(f"{p}-pb", 1000, 260, 720, 320, f"border-color:{RED}") + txt(f"{p}-pbk", "k", 1050, 310, "Al mismo tiempo", f"color:{RED}") +
             txt(f"{p}-pbt", "h2", 1050, 360, 'Fallándole a sus clientes&nbsp;<span class="bad">✕</span>', "", 640) +
             pill(f"{p}-x1", 200, 680, "Produciendo lo que no necesitan", f"color:{SOFT}") +
             pill(f"{p}-x2", 1000, 680, "Entregándolo cuando ya no lo necesitan", f"color:{SOFT}"))
    c.layer(c.s("a16"), c.e("a16", .3), inner)
    c.a(f"IN('#{p}-pa,#{p}-pak,#{p}-pat', {c.s('a16')});IN('#{p}-pb,#{p}-pbk,#{p}-pbt', {c.p('a16', .35)});IN('#{p}-x1', {c.p('a16', .62)});IN('#{p}-x2', {c.p('a16', .8)});")
    c.decision(c.e("a16", .3), "¿Qué compromisos comerciales están en riesgo y qué debo hacer para protegerlos?")
    c.chrome("Indicador 1 · Cumplimiento comercial", 0)
    return c


def ind2():
    c = Ch("ind2"); p = "b"
    c.title(2, "Balance entre demanda y capacidad efectiva", c.s("b02"))
    inner = (pill(f"{p}-r1", 330, 300, "Gestión reactiva", f"font-size:40px;padding:24px 40px;color:{MUTED}") +
             txt(f"{p}-ra", "h1 teal c", 860, 290, "→", "", 200) +
             pill(f"{p}-r2", 1100, 300, "Gestión anticipada", f"font-size:40px;padding:24px 40px;border-color:{TEAL}") +
             txt(f"{p}-r3", "h2 c", 160, 520, "¿Mi operación tiene la capacidad de entregarlo?", "", 1600) +
             pill(f"{p}-r4", 470, 700, "Capacidad instalada", "font-size:36px;padding:20px 36px") +
             txt(f"{p}-r5", "h1 yel c", 860, 680, "≠", "", 200) +
             pill(f"{p}-r6", 1100, 700, "Capacidad efectiva", f"font-size:36px;padding:20px 36px;border-color:{TEAL}"))
    c.layer(c.s("b02"), c.s("b05"), inner)
    c.a(f"IN('#{p}-r1', {c.p('b02', .35)});IN('#{p}-ra', {c.p('b02', .55)}, {{x:-30,y:0}});IN('#{p}-r2', {c.p('b02', .7)});IN('#{p}-r3', {c.p('b03', .3)});")
    c.a(f"IN('#{p}-r4', {c.p('b04', .55)});POP('#{p}-r5', {c.p('b04', .7)});IN('#{p}-r6', {c.p('b04', .8)});")
    # B · balance semanal de capacidad (1 t = 1 px; ventana 400–1600)
    X0, K = 480, 1.0
    rows = [("Demanda comprometida", 1000, SOFT, "b05"), ("Capacidad instalada", 1200, BLUE, "b06"), ("Capacidad efectiva", 800, TEAL, "b08")]
    inner = txt(f"{p}-bk", "k", 150, 170, "Balance semanal de capacidad")
    for i, (lab, v, col, lid) in enumerate(rows):
        y = 260 + i * 170
        inner += txt(f"{p}-bl{i}", "b", 150, y + 22, esc(lab), "font-size:30px;font-weight:600", 360)
        inner += f'<div id="{p}-bb{i}" class="bar" style="left:{X0}px;top:{y}px;width:{v * K}px;height:96px;background:{col};border-radius:0 10px 10px 0;opacity:{.9 if i else .35}"></div>'
        if i == 2:
            inner += txt(f"{p}-bv{i}", "h2", X0 + v * K - 200, y + 14, f"{v:,} t", f"white-space:nowrap;color:{NAVY}")
        else:
            inner += txt(f"{p}-bv{i}", "h2", X0 + v * K + 24, y + 14, f"{v:,} t", "white-space:nowrap")
    inner += f'<div id="{p}-dl" class="a" style="left:{X0 + 1000 * K - 2}px;top:240px;width:4px;height:460px;background:{SOFT};opacity:.0"></div>'
    inner += f'<div id="{p}-gap" class="a" style="left:{X0 + 800 * K}px;top:600px;width:{200 * K}px;height:96px;border:4px dashed {RED};border-radius:10px;box-sizing:border-box"></div>'
    inner += txt(f"{p}-gv", "h3 bad", X0 + 800 * K, 712, "Brecha −200 t", "white-space:nowrap")
    inner += txt(f"{p}-cov", "h3", 520, 830, f'Cobertura de demanda: <span class="teal">80%</span>')
    inner += pill(f"{p}-ant", 1150, 830, "Se ve antes del incumplimiento", f"color:{YEL};border-color:{YEL};font-size:28px")
    c.layer(c.s("b05"), c.s("b11"), inner)
    c.a(f"IN('#{p}-bk', {c.s('b05')});")
    for i, (lab, v, col, lid) in enumerate(rows):
        t = c.s(lid) if lid != "b08" else c.p("b08", .78)
        c.a(f"IN('#{p}-bl{i}', {t});GROW('#{p}-bb{i}', {t + .1});IN('#{p}-bv{i}', {t + .7});")
    c.a(f"TO('#{p}-dl', {c.s('b06')}, {{opacity:.6}}, .5);IN('#{p}-gap', {c.s('b09')});IN('#{p}-gv', {c.p('b09', .4)});IN('#{p}-cov', {c.e('b09', .1)});POP('#{p}-ant', {c.p('b10', .5)});")
    # C · los indicadores que ya conoces, al servicio de la capacidad
    ch = ["OEE", "Productividad de la mano de obra", "Disponibilidad de equipos", "Tiempo de ciclo", "Capacidad de abastecimiento", "Restricciones logísticas"]
    pos = [(150, 230), (420, 230), (1020, 230), (150, 340), (520, 340), (1060, 340)]
    inner = txt(f"{p}-ck", "k", 150, 160, "Indicadores que seguramente ya conoces")
    for i, s in enumerate(ch):
        inner += pill(f"{p}-c{i}", pos[i][0], pos[i][1], esc(s), "font-size:28px")
    inner += txt(f"{p}-nm", "h3", 150, 480, 'No maximizar cada uno <span class="bad">por separado</span>')
    inner += txt(f"{p}-ar", "h2 teal", 150, 545, "↓")
    inner += box(f"{p}-cap", 150, 620, 1000, 120, f"border-color:{TEAL}") + txt(f"{p}-capt", "h3", 200, 655, "Recuperar la capacidad que el negocio necesita")
    warn = ["Inventarios innecesarios", "Capital de trabajo", "Costos de almacenamiento"]
    inner += txt(f"{p}-wk", "k", 150, 800, "Si ya cubres la demanda, producir de más genera:", f"color:{RED}")
    for i, s in enumerate(warn):
        inner += pill(f"{p}-w{i}", 150 + i * 470, 850, esc(s), f"color:{RED};border-color:{RED};font-size:28px")
    c.layer(c.s("b11"), c.s("b16"), inner)
    c.a(f"IN('#{p}-ck', {c.s('b11')});" + "".join(f"POP('#{p}-c{i}', {c.p('b12', .02 + i * .15)});" for i in range(6)))
    c.a(f"IN('#{p}-nm', {c.p('b13', .3)});IN('#{p}-ar', {c.s('b14')});IN('#{p}-cap,#{p}-capt', {c.p('b14', .2)});")
    c.a(f"IN('#{p}-wk', {c.p('b15', .2)});" + "".join(f"IN('#{p}-w{i}', {c.p('b15', .45 + i * .17)});" for i in range(3)))
    # D · la frase
    inner = (txt(f"{p}-qa", "h2 c", 200, 330, "Un Director de Operaciones no necesita producir todo lo que puede.", "", 1520) +
             txt(f"{p}-qb", "h2 teal c", 200, 560, "Necesita producir lo que el negocio requiere, bajo las condiciones más competitivas posibles.", "", 1520))
    c.layer(c.s("b16"), c.e("b17", .3), inner)
    c.a(f"IN('#{p}-qa', {c.s('b16')}, {{d:.8}});IN('#{p}-qb', {c.s('b17')}, {{d:.8}});")
    c.decision(c.e("b17", .3), "¿Dónde debo asignar personas, equipos, materiales y capital para cerrar la brecha de capacidad?")
    c.chrome("Indicador 2 · Demanda y capacidad", 1)
    return c


def ind3():
    c = Ch("ind3"); p = "c"
    c.title(3, "Recuperación económica de materia prima", c.s("c02"))
    inner = (txt(f"{p}-ik", "k", 200, 190, "Cuando la materia prima pesa en el costo") +
             txt(f"{p}-it", "h1", 200, 240, "Rendimiento de materia prima", "", 1500) +
             box(f"{p}-y1", 200, 420, 720, 150) + txt(f"{p}-y1a", "b", 240, 445, "Planta de procesamiento") + txt(f"{p}-y1b", "h2 teal", 240, 495, "Yield") +
             box(f"{p}-y2", 1000, 420, 720, 150) + txt(f"{p}-y2a", "b", 1040, 445, "Empaque agrícola") + txt(f"{p}-y2b", "h2 teal", 1040, 495, "Packout") +
             box(f"{p}-fb", 200, 650, 1520, 160) +
             txt(f"{p}-f", "h3 c", 200, 700, f'Yield = <span class="teal">(Kilogramos vendibles ÷ Kilogramos ingresados)</span> × 100', "font-size:38px", 1520))
    inner += (txt(f"{p}-cpk", "b", 200, 400, "Costo del producto", "font-weight:600") +
              f'<div id="{p}-cp1" class="bar" style="left:200px;top:460px;width:1000px;height:110px;background:{TEAL};border-radius:10px 0 0 10px"></div>' +
              f'<div id="{p}-cp2" class="bar" style="left:1204px;top:460px;width:516px;height:110px;background:#3A4A66;border-radius:0 10px 10px 0"></div>' +
              txt(f"{p}-cp1t", "h2", 240, 482, "Materia prima", f"color:{NAVY}") + txt(f"{p}-cp2t", "h3", 1240, 492, "Otros costos", "font-size:32px"))
    c.layer(c.s("c02"), c.s("c06"), inner)
    c.a(f"IN('#{p}-cpk', {c.p('c02', .15)});GROW('#{p}-cp1', {c.p('c02', .25)}, 1.1);GROW('#{p}-cp2', {c.p('c02', .4)}, .7);IN('#{p}-cp1t', {c.p('c02', .5)});IN('#{p}-cp2t', {c.p('c02', .55)});")
    c.a(f"OUT('#{p}-cpk,#{p}-cp1,#{p}-cp2,#{p}-cp1t,#{p}-cp2t', {c.s('c04', -.3)});")
    c.a(f"IN('#{p}-ik', {c.p('c02', .2)});IN('#{p}-it', {c.s('c03')});IN('#{p}-y1,#{p}-y1a,#{p}-y1b', {c.p('c04', .15)});IN('#{p}-y2,#{p}-y2a,#{p}-y2b', {c.p('c04', .6)});IN('#{p}-fb,#{p}-f', {c.p('c05', .3)});")
    # B · kilos → valor
    inner = (txt(f"{p}-kk", "k", 0, 280, "Desde una perspectiva directiva", "text-align:center;width:1920px") +
             txt(f"{p}-k1", "h1 c mut", 0, 360, "¿Cuántos kilogramos recuperamos?", "font-size:66px", 1920) +
             f'<div id="{p}-ks" class="strike" style="left:380px;top:402px;width:1160px"></div>' +
             txt(f"{p}-k2", "h1 c teal", 0, 560, "¿Cuánto valor económico recuperamos?", "font-size:66px", 1920))
    c.layer(c.s("c06"), c.s("c08"), inner)
    c.a(f"IN('#{p}-kk', {c.s('c06')});IN('#{p}-k1', {c.p('c07', .1)});GROW('#{p}-ks', {c.p('c07', .5)}, .5);IN('#{p}-k2', {c.p('c07', .55)});")
    # C · dos escenarios
    S = 12  # px por tonelada
    def stack(tag, y, a1, a2, m):
        h = ""
        segs = [(a1, TEAL, "Primera"), (a2, BLUE, "Segunda"), (m, "#3A4A66", "Merma")]
        x = 400
        for j, (v, col, nm) in enumerate(segs):
            h += f'<div id="{p}-{tag}{j}" class="bar" style="left:{x}px;top:{y}px;width:{v * S - 4}px;height:110px;background:{col};border-radius:8px"></div>'
            h += txt(f"{p}-{tag}t{j}", "h3", x + 20, y + 32, f"{v} t", "font-size:34px")
            x += v * S
        return h
    inner = (txt(f"{p}-sk", "k", 150, 170, "100 toneladas de materia prima procesada") +
             txt(f"{p}-la", "h3", 150, 290, "Escenario A") + stack("A", 260, 70, 20, 10) +
             txt(f"{p}-lb", "h3", 150, 480, "Escenario B") + stack("B", 450, 65, 25, 10) +
             txt(f"{p}-leg", "s", 400, 600, f'<span class="teal">■</span> Primera calidad &nbsp;&nbsp; <span style="color:#3F78D8">■</span> Segunda calidad &nbsp;&nbsp; <span class="mut">■</span> Merma') +
             pill(f"{p}-ra", 1640, 285, "90%", f"font-size:40px;border-color:{TEAL}") + pill(f"{p}-rb", 1640, 475, "90%", f"font-size:40px;border-color:{TEAL}") +
             txt(f"{p}-rk", "s", 1290, 200, "RENDIMIENTO VENDIBLE", "font-weight:700;letter-spacing:.06em;font-size:28px;text-align:right;width:500px;white-space:nowrap") +
             txt(f"{p}-eq", "h1 c", 0, 700, "Escenario A = Escenario B", "font-size:72px", 1920) +
             txt(f"{p}-neq", "h1 c bad", 0, 820, "Financieramente, no lo son.", "font-size:60px", 1920))
    c.layer(c.s("c08"), c.s("c14"), inner)
    c.a(f"IN('#{p}-sk', {c.s('c08')});IN('#{p}-la', {c.s('c09')});GROW('#{p}-A0,#{p}-A1,#{p}-A2', {c.p('c09', .2)}, .7, .5);IN('#{p}-At0,#{p}-At1,#{p}-At2', {c.p('c09', .4)}, {{st:.5}});IN('#{p}-leg', {c.e('c09')});")
    # B entra igual que A y luego 5 t pasan de primera a segunda
    c.a(f"IN('#{p}-lb', {c.s('c10')});SET('#{p}-B0', 0, {{width:{70 * S - 4}}});SET('#{p}-B1', 0, {{left:{400 + 70 * S}, width:{20 * S - 4}}});")
    c.a(f"GROW('#{p}-B0,#{p}-B1,#{p}-B2', {c.s('c10')}, .5, .2);SET('#{p}-Bt0', 0, {{textContent:'70 t'}});SET('#{p}-Bt1', 0, {{left:{420 + 70 * S}, textContent:'20 t'}});IN('#{p}-Bt0,#{p}-Bt1,#{p}-Bt2', {c.p('c10', .2)});")
    c.a(f"TO('#{p}-B0', {c.p('c10', .6)}, {{width:{65 * S - 4}}}, .9);TO('#{p}-B1', {c.p('c10', .6)}, {{left:{400 + 65 * S}, width:{25 * S - 4}}}, .9);TO('#{p}-Bt1', {c.p('c10', .6)}, {{left:{420 + 65 * S}}}, .9);")
    c.a(f"SET('#{p}-Bt0', {c.p('c10', .9)}, {{textContent:'65 t'}});SET('#{p}-Bt1', {c.p('c10', .9)}, {{textContent:'25 t'}});")
    c.a(f"IN('#{p}-rk', {c.s('c11')});POP('#{p}-ra,#{p}-rb', {c.p('c11', .5)}, {{st:.15}});IN('#{p}-eq', {c.p('c12', .5)});IN('#{p}-neq', {c.s('c13')});TO('#{p}-eq', {c.s('c13')}, {{opacity:.35}}, .4);")
    # D · el valor comercial
    rows = [("Primera calidad", "$1,750,000", "$1,625,000"), ("Segunda calidad", "$160,000", "$200,000"),
            ("Valor comercial total", "$1,910,000", "$1,825,000"), ("Rendimiento físico", "90%", "90%")]
    inner = (pill(f"{p}-p1", 150, 150, f'Primera calidad: <span class="teal">$25 / kg</span>', "font-size:28px") +
             pill(f"{p}-p2", 650, 150, f'Segunda calidad: <span style="color:#3F78D8">$8 / kg</span>', "font-size:28px") +
             box(f"{p}-tb", 150, 250, 1620, 450) +
             txt(f"{p}-th0", "s", 200, 275, "CONCEPTO", "font-weight:700;letter-spacing:.08em") +
             txt(f"{p}-th1", "s", 900, 275, "ESCENARIO A", "font-weight:700;letter-spacing:.08em;text-align:right;width:360px") +
             txt(f"{p}-th2", "s", 1340, 275, "ESCENARIO B", "font-weight:700;letter-spacing:.08em;text-align:right;width:360px"))
    for i, (a, b, cc) in enumerate(rows):
        y = 335 + i * 88
        bold = "font-weight:800;color:#fff" if i == 2 else ""
        inner += f'<div id="{p}-tr{i}" class="a" style="left:150px;top:{y}px;width:1620px;height:84px;border-top:2px solid {EDGE}"></div>'
        inner += txt(f"{p}-ta{i}", "h3", 200, y + 20, esc(a), f"font-size:32px;font-weight:600;{bold}")
        inner += txt(f"{p}-tv{i}", "h3", 900, y + 20, b, f"font-size:34px;text-align:right;width:360px;{bold}")
        inner += txt(f"{p}-tw{i}", "h3", 1340, y + 20, cc, f"font-size:34px;text-align:right;width:360px;{bold}" + (f";color:{RED}" if i == 2 else ""))
    inner += (box(f"{p}-lossb", 150, 740, 1620, 190, f"border-color:{RED};background:rgba(227,6,19,.10)") +
              txt(f"{p}-lk", "k", 200, 770, "Pérdida de valor comercial", f"color:{RED}") +
              txt(f"{p}-lv", "num bad", 200, 810, "$85,000 MXN", "font-size:92px") +
              txt(f"{p}-ls", "b", 880, 800, "Con el mismo rendimiento físico y el mismo volumen de materia prima.", "font-size:30px", 860) +
              txt(f"{p}-fn", "s", 150, 948, "El impacto final en el margen dependerá también de los costos asociados.", "font-size:28px", 1600))
    c.layer(c.s("c14"), c.s("c17"), inner)
    t = c.s("c14")
    c.a(f"IN('#{p}-p1', {c.p('c14', .15)});IN('#{p}-p2', {c.p('c14', .7)});IN('#{p}-tb,#{p}-th0,#{p}-th1,#{p}-th2', {c.e('c14')});")
    c.a("".join(f"IN('#{p}-tr{i},#{p}-ta{i},#{p}-tv{i},#{p}-tw{i}', {c.e('c14', .25 + i * .35)});" for i in range(4)))
    c.a(f"IN('#{p}-lossb,#{p}-lk', {c.p('c15', .1)});IN('#{p}-lv', {c.p('c15', .15)});COUNT('#{p}-lv', {c.p('c15', .15)}, 0, 85000, 1.4, v => '$' + nf(Math.round(v / 1000) * 1000) + ' MXN');IN('#{p}-ls', {c.p('c15', .5)});IN('#{p}-fn', {c.s('c16')});")
    # E · físico ↔ económico; dónde se destruye el valor
    st = ["Compra de materia prima", "Almacenamiento", "Selección", "Condiciones del proceso", "Manejo del producto"]
    inner = (pill(f"{p}-e1", 360, 180, "Rendimiento físico", "font-size:34px;padding:18px 34px") + txt(f"{p}-e2", "h2 teal c", 830, 168, "⇄", "", 160) +
             pill(f"{p}-e3", 1040, 180, "Rendimiento económico", f"font-size:34px;padding:18px 34px;border-color:{TEAL}") +
             txt(f"{p}-e4", "h2 c", 0, 340, "¿Dónde se está destruyendo el valor?", "", 1920))
    for i, s in enumerate(st):
        x = 120 + i * 344
        inner += box(f"{p}-v{i}", x, 480, 312, 220) + txt(f"{p}-vq{i}", "num yel", x + 30, 500, "?", "font-size:80px") + txt(f"{p}-vt{i}", "h3", x + 30, 600, esc(s), "font-size:30px", 260)
        if i < 4:
            inner += txt(f"{p}-va{i}", "h3 mut", x + 312, 560, "›", "", 32)
    c.layer(c.s("c17"), c.e("c23", .3), inner)
    c.a(f"IN('#{p}-e1', {c.p('c17', .45)});IN('#{p}-e2', {c.p('c17', .6)});IN('#{p}-e3', {c.p('c17', .75)});IN('#{p}-e4', {c.s('c18')});")
    c.a(f"IN('{','.join(f'#{p}-v{i},#{p}-vt{i}' for i in range(5))}', {c.p('c18', .6)}, {{st:.05}});IN('{','.join(f'#{p}-va{i}' for i in range(4))}', {c.p('c18', .7)});")
    c.a("".join(f"POP('#{p}-vq{i}', {c.s(f'c{19 + i}')});TO('#{p}-v{i}', {c.s(f'c{19 + i}')}, {{borderColor:'{YEL}'}}, .3);" for i in range(5)))
    c.decision(c.e("c23", .3), "¿En qué parte de la cadena estamos perdiendo valor económico y cuánto podemos recuperar?")
    c.chrome("Indicador 3 · Recuperación de valor", 2)
    return c


def ind4():
    c = Ch("ind4"); p = "d"
    c.title(4, "Costo de los bienes vendidos · COGS", c.s("d02"))
    inner = (txt(f"{p}-ck", "k", 0, 210, "Un indicador financiero que todo Director de Operaciones debería dominar", "text-align:center;width:1920px") +
             txt(f"{p}-cg", "num teal c", 0, 270, "COGS", "font-size:220px", 1920) +
             txt(f"{p}-ce", "h2 c", 0, 500, "Cost of Goods Sold", "", 1920) + txt(f"{p}-cs", "h3 c soft", 0, 580, "Costo de los bienes vendidos", "font-weight:500", 1920) +
             txt(f"{p}-big", "h1 c", 160, 400, "Un indicador financiero que todo Director de Operaciones debería dominar", "font-size:72px", 1600) +
             txt(f"{p}-cd", "b c", 360, 720, "El costo asociado a los productos que la empresa efectivamente vendió durante un periodo.", "font-size:34px", 1200))
    c.layer(c.s("d02"), c.s("d05"), inner)
    c.a(f"IN('#{p}-big', {c.p('d02', .1)}, {{d:.8}});OUT('#{p}-big', {c.s('d03', -.1)});IN('#{p}-ck', {c.s('d03')});POP('#{p}-cg', {c.p('d03', .3)});IN('#{p}-cs', {c.p('d03', .3)});IN('#{p}-ce', {c.p('d03', .7)});IN('#{p}-cd', {c.p('d04', .2)});")
    comp = ["Materia prima", "Mano de obra", "Materiales de empaque", "Energía", "Mantenimiento", "Indirectos de fabricación"]
    inner = txt(f"{p}-mk", "k", 150, 170, "Composición del costo de fabricación")
    for i, s in enumerate(comp):
        x = 150 + (i % 3) * 540; y = 240 + (i // 3) * 140
        inner += box(f"{p}-m{i}", x, y, 500, 110) + txt(f"{p}-mt{i}", "h3", x + 36, y + 32, esc(s), "font-size:32px")
    inner += (txt(f"{p}-ma", "h2 teal c", 0, 530, "↓", "", 1920) +
              box(f"{p}-mi", 360, 620, 1200, 110) + txt(f"{p}-mit", "h3 c", 360, 650, "Costos incorporados a los productos vendidos, considerando los inventarios", "font-size:30px", 1200) +
              txt(f"{p}-mb", "h2 teal c", 0, 745, "↓", "", 1920) +
              box(f"{p}-mc", 760, 830, 400, 110, f"border-color:{TEAL};background:rgba(0,166,156,.15)") + txt(f"{p}-mct", "h2 c", 760, 850, "COGS", "", 400))
    c.layer(c.s("d05"), c.s("d06"), inner)
    order = [0, 2, 1, 4, 5, 3]  # orden de la voz: materia prima, materiales, mano de obra, indirectos
    c.a(f"IN('#{p}-mk', {c.s('d05')});IN('#{p}-m0,#{p}-mt0', {c.p('d05', .25)});IN('#{p}-m2,#{p}-mt2', {c.p('d05', .4)});IN('#{p}-m1,#{p}-mt1', {c.p('d05', .5)});")
    c.a(f"IN('#{p}-m3,#{p}-mt3,#{p}-m4,#{p}-mt4,#{p}-m5,#{p}-mt5', {c.p('d05', .62)}, {{st:.1}});IN('#{p}-ma', {c.p('d05', .66)});IN('#{p}-mi,#{p}-mit', {c.p('d05', .7)});IN('#{p}-mb', {c.p('d05', .84)});POP('#{p}-mc,#{p}-mct', {c.p('d05', .9)});")
    # B · producción ≠ COGS
    BW = 1200 / 100000
    inner = (txt(f"{p}-pk", "h2 c", 0, 180, f'Costo de producción <span class="yel">≠</span> Costo de los bienes vendidos', "", 1920) +
             txt(f"{p}-pl1", "b", 150, 380, "Producidas", "font-weight:600") +
             f'<div id="{p}-pb1" class="bar" style="left:450px;top:360px;width:{100000 * BW}px;height:96px;background:{BLUE};border-radius:0 10px 10px 0"></div>' +
             txt(f"{p}-pv1", "h3", 1680, 382, "100,000", "font-size:34px") +
             txt(f"{p}-pl2", "b", 150, 540, "Vendidas", "font-weight:600") +
             f'<div id="{p}-pb2" class="bar" style="left:450px;top:520px;width:{80000 * BW}px;height:96px;background:{TEAL};border-radius:0 10px 10px 0"></div>' +
             txt(f"{p}-pv2", "h3", 470, 542, "80,000 → COGS", "font-size:34px") +
             f'<div id="{p}-pb3" class="a" style="left:{450 + 80000 * BW}px;top:520px;width:{20000 * BW}px;height:96px;border:4px dashed {YEL};border-radius:10px;box-sizing:border-box"></div>' +
             txt(f"{p}-pv3", "h3 yel", 450 + 80000 * BW + 10, 640, "20,000 → inventario", "font-size:30px") +
             txt(f"{p}-pm", "h2 c", 200, 800, "Producir más no significa generar más ingresos ni recuperar el dinero invertido.", "font-size:42px", 1520))
    c.layer(c.s("d06"), c.s("d09"), inner)
    c.a(f"IN('#{p}-pk', {c.p('d06', .2)});IN('#{p}-pl1', {c.p('d07', .05)});GROW('#{p}-pb1', {c.p('d07', .05)});IN('#{p}-pv1', {c.p('d07', .2)});")
    c.a(f"IN('#{p}-pl2', {c.p('d07', .35)});GROW('#{p}-pb2', {c.p('d07', .35)});IN('#{p}-pv2', {c.p('d07', .5)});IN('#{p}-pb3', {c.p('d07', .65)});IN('#{p}-pv3', {c.p('d07', .75)});IN('#{p}-pm', {c.s('d08')});")
    # C · ejemplo: ventas, presupuesto, real
    inner = ""
    cards = [("Ventas mensuales", "$20 M", WHITE, "d10"), ("COGS presupuestado", "$14 M", WHITE, "d11"), ("COGS real", "$16 M", RED, "d12")]
    for i, (k, v, col, lid) in enumerate(cards):
        x = 150 + i * 560
        inner += box(f"{p}-e{i}", x, 260, 500, 300, f"border-color:{RED if i == 2 else EDGE}") + txt(f"{p}-ek{i}", "s", x + 40, 300, k.upper(), "font-weight:700;letter-spacing:.08em")
        inner += txt(f"{p}-ev{i}", "num", x + 36, 360, v, f"font-size:140px;color:{col}")
    inner += txt(f"{p}-eq", "h1 c yel", 0, 680, "+$2.0 M ¿qué sucedió?", "font-size:76px", 1920)
    c.layer(c.s("d09"), c.s("d14"), inner)
    for i, (k, v, col, lid) in enumerate(cards):
        c.a(f"IN('#{p}-e{i},#{p}-ek{i}', {c.p(lid, .1)});IN('#{p}-ev{i}', {c.p(lid, .35)});")
    c.a(f"POP('#{p}-eq', {c.s('d13')}, {{from:.9}});")
    # D · tabla de desviaciones + preguntas / causas
    rows = [("Materia prima", "$8.0 M", "$9.0 M", "+$1.0 M"), ("Mano de obra", "$2.0 M", "$2.4 M", "+$0.4 M"), ("Energía", "$0.8 M", "$0.9 M", "+$0.1 M"),
            ("Mantenimiento", "$0.5 M", "$0.7 M", "+$0.2 M"), ("Empaque", "$1.2 M", "$1.3 M", "+$0.1 M"), ("Indirectos", "$1.5 M", "$1.7 M", "+$0.2 M"),
            ("COGS", "$14.0 M", "$16.0 M", "+$2.0 M")]
    cx = [130, 430, 610, 790]
    inner = box(f"{p}-tb", 100, 160, 900, 790)
    for j, hd in enumerate(["CONCEPTO", "PRESUP.", "REAL", "DESV."]):
        inner += txt(f"{p}-th{j}", "s", cx[j], 185, hd, "font-weight:700;letter-spacing:.06em;font-size:28px" + (";text-align:right;width:160px" if j else ""))
    for i, r in enumerate(rows):
        y = 230 + i * 90; last = i == 6
        inner += f'<div id="{p}-hl{i}" class="hl" style="left:110px;top:{y + 4}px;width:880px;height:80px"></div>'
        inner += f'<div id="{p}-tr{i}" class="a" style="left:100px;top:{y}px;width:900px;height:2px;background:{EDGE}"></div>'
        for j, v in enumerate(r):
            col = RED if j == 3 else WHITE
            inner += txt(f"{p}-t{i}{j}", "h3", cx[j], y + 24, v, f"font-size:{30 if not last else 32}px;font-weight:{800 if last else 600};color:{col}" + (";text-align:right;width:160px" if j else ""))
    inner += txt(f"{p}-fn", "s", 130, 880, "Ejemplo simplificado, sin variaciones de inventario.", "font-size:28px")
    qs = ["¿Compramos materia prima más cara?", "¿Disminuyó el rendimiento?", "¿Incrementamos los consumos por unidad?",
          "¿Cambió la mezcla de productos?", "¿Produjimos un volumen diferente al presupuestado?", "¿Tuvimos una menor absorción de costos fijos?"]
    inner += txt(f"{p}-qk", "k", 1080, 170, "Un Director necesita explicar por qué")
    for i, q in enumerate(qs):
        inner += txt(f"{p}-q{i}", "b", 1080, 230 + i * 110, f'<span class="yel">●</span>&nbsp; {esc(q)}', "font-size:30px;color:#fff", 740)
    causes = ["Incremento salarial", "Horas extras", "Tiempos de espera", "Baja productividad", "Planeación inadecuada"]
    inner += txt(f"{p}-lk", "k", 1080, 170, "Mano de obra: +$400,000 ¿por qué?", f"color:{YEL}")
    for i, s in enumerate(causes):
        inner += pill(f"{p}-l{i}", 1080, 240 + i * 112, esc(s), "font-size:30px")
    c.layer(c.s("d14"), c.s("d25"), inner)
    t = c.s("d14")
    c.a(f"IN('#{p}-tb,#{p}-th0,#{p}-th1,#{p}-th2,#{p}-th3', {t});IN('{','.join(f'#{p}-tr{i},#{p}-t{i}0,#{p}-t{i}1,#{p}-t{i}2,#{p}-t{i}3' for i in range(7))}', {t + .2}, {{st:.03, y:16}});IN('#{p}-fn', {t + 1.2});")
    c.a(f"TO('#{p}-hl0', {c.p('d14', .6)}, {{opacity:1}}, .4);IN('#{p}-qk', {c.s('d15')});")
    c.a("".join(f"IN('#{p}-q{i}', {c.s(f'd{16 + i}')}, {{x:-30,y:0}});" for i in range(6)))
    qsel = ",".join(f"#{p}-q{i}" for i in range(6))
    c.a(f"OUT('{qsel},#{p}-qk', {c.s('d22')});TO('#{p}-hl0', {c.s('d22')}, {{opacity:0}}, .3);TO('#{p}-hl1', {c.s('d22')}, {{opacity:1}}, .4);IN('#{p}-lk', {c.p('d22', .4)});")
    c.a("".join(f"POP('#{p}-l{i}', {c.p('d24', .22 + i * .15)});" for i in range(5)))
    # E · puente de desviaciones (escala recortada: 13 M en la base)
    vals = [("COGS presup.", 14.0, None), ("Materia prima", 1.0, "+1.0"), ("Mano de obra", .4, "+0.4"), ("Energía", .1, "+0.1"),
            ("Mantenimiento", .2, "+0.2"), ("Empaque", .1, "+0.1"), ("Indirectos", .2, "+0.2"), ("COGS real", 16.0, None)]
    B0, PX, YB = 13.0, 160, 830
    inner = txt(f"{p}-wk", "k", 150, 150, "Puente de desviaciones del COGS · millones de MXN")
    acc = 14.0
    for i, (nm, v, lab) in enumerate(vals):
        x = 170 + i * 205
        if lab is None:
            top, hgt, col = YB - (v - B0) * PX, (v - B0) * PX, (BLUE if i == 0 else RED)
            vt = f"${v:.1f} M"
        else:
            top, hgt, col = YB - (acc + v - B0) * PX, v * PX, RED
            acc += v; vt = lab
        inner += f'<div id="{p}-w{i}" class="barv" style="left:{x}px;top:{top:.0f}px;width:160px;height:{hgt:.0f}px;background:{col};border-radius:6px;opacity:{1 if lab is None else .85}"></div>'
        inner += txt(f"{p}-wv{i}", "h3 c", x - 20, top - 56, vt, "font-size:32px", 200)
        inner += txt(f"{p}-wn{i}", "s c", x - 20, YB + 16, esc(nm), "font-size:28px", 200)
    inner += f'<div id="{p}-wx" class="a" style="left:150px;top:{YB}px;width:1640px;height:3px;background:{MUTED}"></div>'
    inner += txt(f"{p}-ws", "s", 150, 960, "Escala visual recortada para destacar las desviaciones.", "font-size:28px")
    c.layer(c.s("d25"), c.s("d28"), inner)
    c.a(f"IN('#{p}-wk,#{p}-wx', {c.s('d25')});")
    for i in range(8):
        tt = c.p("d25", .05 + i * .11)
        c.a(f"GROWY('#{p}-w{i}', {tt}, .5);IN('#{p}-wv{i},#{p}-wn{i}', {tt + .25}, {{y:10}});")
    c.a(f"IN('#{p}-ws', {c.e('d25')});")
    # dos frases de cierre sobre el puente
    inner = (box(f"{p}-ob", 360, 140, 1200, 120, f"background:{NAVY};border-color:{TEAL}") +
             txt(f"{p}-ot", "h3 c", 360, 175, 'OEE · productividad · rendimiento · consumos → <span class="teal">explican el costo</span>', "font-size:34px", 1200))
    c.layer(c.s("d26"), c.s("d28"), inner, z=3)
    c.a(f"IN('#{p}-ob,#{p}-ot', {c.p('d26', .2)});OUT('#{p}-wk', {c.p('d26', .15)}, .3);")
    # F · efectos y presupuesto flexible
    fx = ["Volumen", "Precio", "Mezcla", "Eficiencia"]
    inner = txt(f"{p}-fk", "k", 0, 180, "Para evaluar correctamente el desempeño, separa el efecto de", "text-align:center;width:1920px")
    for i, s in enumerate(fx):
        inner += box(f"{p}-f{i}", 180 + i * 400, 240, 360, 150, f"border-color:{TEAL}") + txt(f"{p}-ft{i}", "h2 c", 180 + i * 400, 280, s, "", 360)
    inner += (pill(f"{p}-pf", 560, 440, f'Presupuesto flexible: <span class="teal">ajustado al volumen real</span>', "font-size:32px;padding:18px 34px") +
              txt(f"{p}-wr", "b c", 260, 560, 'Si no, podríamos atribuir a la operación una desviación que surgió de un <span class="yel">cambio comercial o externo</span>.', "font-size:34px", 1400) +
              box(f"{p}-cf", 360, 720, 1200, 150) +
              txt(f"{p}-cft", "h3 c", 360, 765, f'COGS % = <span class="teal">(Costo de bienes vendidos ÷ Ventas netas)</span> × 100', "font-size:36px", 1200))
    c.layer(c.s("d28"), c.e("d29", .3), inner)
    c.a(f"IN('#{p}-fk', {c.p('d28', .1)});" + "".join(f"POP('#{p}-f{i},#{p}-ft{i}', {c.p('d28', .3 + i * .07)});" for i in range(4)))
    c.a(f"IN('#{p}-pf', {c.p('d28', .62)});IN('#{p}-wr', {c.s('d29')});IN('#{p}-cf,#{p}-cft', {c.p('d29', .6)});")
    c.decision(c.e("d29", .3), "¿Qué causas explican la desviación de costos y cuáles debemos corregir para proteger la rentabilidad?")
    c.chrome("Indicador 4 · Costo de bienes vendidos", 3)
    return c


def ind5():
    c = Ch("ind5"); p = "e"
    c.title(5, "Rentabilidad y generación de valor", c.s("e02"))
    # A · estado de resultados: presupuesto vs real
    rows = [("Ventas netas", "$20 M", "$20 M", "e04"), ("COGS", "$14 M <small>(70%)</small>", "$16 M <small>(80%)</small>", "e05"),
            ("Utilidad bruta", "$6 M <small>(30%)</small>", "$4 M <small>(20%)</small>", "e07")]
    inner = (txt(f"{p}-ak", "k", 150, 160, "Conexión con el estado de resultados") +
             txt(f"{p}-ar", "h3 soft", 150, 205, "La reunión con la que empezamos este video", "font-weight:500") +
             box(f"{p}-tb", 150, 280, 1100, 470) +
             txt(f"{p}-h1", "s", 640, 305, "PRESUPUESTO", "font-weight:700;letter-spacing:.08em;text-align:right;width:260px") +
             txt(f"{p}-h2", "s", 940, 305, "REAL", "font-weight:700;letter-spacing:.08em;text-align:right;width:260px"))
    for i, (k, a, b, lid) in enumerate(rows):
        y = 370 + i * 120
        inner += f'<div id="{p}-r{i}" class="a" style="left:150px;top:{y}px;width:1100px;height:2px;background:{EDGE}"></div>'
        inner += txt(f"{p}-rk{i}", "h3", 200, y + 36, k, "font-size:36px")
        inner += txt(f"{p}-ra{i}", "h3", 640, y + 32, a, "font-size:40px;text-align:right;width:260px")
        inner += txt(f"{p}-rb{i}", "h3", 940, y + 32, b, f"font-size:40px;text-align:right;width:260px;color:{RED if i else WHITE}")
    inner += (box(f"{p}-db", 1320, 280, 450, 470, f"border-color:{RED};background:rgba(227,6,19,.10)") +
              txt(f"{p}-dk", "k", 1360, 320, "Utilidad bruta", f"color:{RED}") +
              txt(f"{p}-dv", "num bad", 1356, 390, "−33.3%", "font-size:106px;white-space:nowrap") +
              txt(f"{p}-ds", "b", 1360, 540, "Con exactamente las mismas ventas.", "font-size:30px", 380) +
              txt(f"{p}-gx", "s", 150, 800, "Y todavía faltan los gastos administrativos, comerciales y demás gastos operativos.", "font-size:28px", 1600))
    c.layer(c.s("e02"), c.s("e10"), inner)
    fl = ""
    for i in range(4):
        fl += pill(f"{p}-fl{i}", [420, 1000][i % 2], 240 + (i // 2) * 100, f'<span class="teal">0{i + 1}</span>&nbsp; {esc(NAMES[i])}', "font-size:30px")
        fl += txt(f"{p}-fa{i}", "h2 teal c", 0, 440, "↓", "", 1920) if i == 0 else ""
    fl += (box(f"{p}-fr", 560, 540, 800, 170, f"border-color:{TEAL};background:rgba(0,166,156,.15)") + txt(f"{p}-frn", "num teal", 610, 570, "05", "font-size:100px") +
           txt(f"{p}-frt", "h1", 780, 585, "Rentabilidad", "font-size:76px") + txt(f"{p}-frs", "b c", 0, 760, "El resultado del negocio", "font-size:34px", 1920))
    c.layer(c.s("e02"), c.s("e04"), fl, z=2)
    c.a("".join(f"IN('#{p}-fl{i}', {c.p('e02', .12 + i * .1)});IN('#{p}-fa{i}', {c.p('e02', .5)}, {{y:-20}});" for i in range(4)))
    c.a(f"POP('#{p}-fr,#{p}-frn,#{p}-frt', {c.p('e02', .8)});IN('#{p}-frs', {c.p('e02', .62)});OUT('{','.join(f'#{p}-fl{i},#{p}-fa{i}' for i in range(4))},#{p}-fr,#{p}-frn,#{p}-frt,#{p}-frs', {c.s('e04', -.45)});")
    c.a(f"IN('#{p}-ak', {c.s('e04', -.2)});IN('#{p}-ar', {c.s('e04', -.1)});IN('#{p}-tb,#{p}-h1,#{p}-h2', {c.s('e04')});")
    for i, (k, a, b, lid) in enumerate(rows):
        c.a(f"IN('#{p}-r{i},#{p}-rk{i}', {c.s(lid)});IN('#{p}-ra{i}', {c.p(lid, .3)});IN('#{p}-rb{i}', {c.p(lid, .65)});")
    c.a(f"IN('#{p}-db,#{p}-dk', {c.s('e07')});POP('#{p}-dv', {c.s('e08')}, {{from:1.25}});COUNT('#{p}-dv', {c.s('e08')}, 0, 33.3, 1.0, v => '−' + v.toFixed(1) + '%');IN('#{p}-ds', {c.p('e08', .6)});IN('#{p}-gx', {c.p('e09', .2)});")
    # B · cuatro conceptos financieros
    con = [("Utilidad bruta", "Ventas netas − COGS", "e11"), ("Margen bruto", "Utilidad bruta ÷ Ventas netas", "e12"),
           ("Margen de contribución", "Ventas netas − Costos variables", "e13"), ("Utilidad operativa", "Utilidad bruta − Gastos operativos", "e14")]
    inner = (txt(f"{p}-ck", "k", 200, 160, "Cuatro conceptos financieros, como mínimo") + box(f"{p}-cb", 200, 220, 1520, 640) +
             txt(f"{p}-c0h", "s", 250, 245, "INDICADOR", "font-weight:700;letter-spacing:.08em") + txt(f"{p}-c1h", "s", 980, 245, "CÁLCULO", "font-weight:700;letter-spacing:.08em"))
    for i, (k, f_, lid) in enumerate(con):
        y = 300 + i * 136
        inner += f'<div id="{p}-chl{i}" class="hl" style="left:212px;top:{y + 8}px;width:1496px;height:120px"></div>'
        inner += f'<div id="{p}-cr{i}" class="a" style="left:200px;top:{y}px;width:1520px;height:2px;background:{EDGE}"></div>'
        inner += txt(f"{p}-ck{i}", "h3", 250, y + 40, k, "font-size:38px") + txt(f"{p}-cf{i}", "h3 teal", 980, y + 40, f_, "font-size:36px;font-weight:600")
    c.layer(c.s("e10"), c.s("e15"), inner)
    c.a(f"IN('#{p}-ck,#{p}-cb,#{p}-c0h,#{p}-c1h', {c.p('e10', .3)});IN('{','.join(f'#{p}-cr{i},#{p}-ck{i},#{p}-cf{i}' for i in range(4))}', {c.p('e10', .6)}, {{st:.08}});")
    for i, (k, f_, lid) in enumerate(con):
        c.a(f"TO('#{p}-chl{i}', {c.s(lid)}, {{opacity:1}}, .3);" + (f"TO('#{p}-chl{i}', {c.e(lid)}, {{opacity:0}}, .3);" if i < 3 else ""))
    # C · producto A vs B
    rows = [("Precio unitario", "$150", "$120"), ("Costo variable unitario", "$90", "$80"), ("Contribución unitaria", "$60", "$40"),
            ("Unidades por hora", "100", "200"), ("Contribución por hora", "$6,000", "$8,000")]
    inner = (txt(f"{p}-pk", "h2", 150, 150, "¿Qué producto deberíamos priorizar?") + box(f"{p}-pb", 150, 250, 1180, 590) +
             txt(f"{p}-pa", "h3 c", 700, 270, "Producto A", "font-size:32px", 280) + txt(f"{p}-pbh", "h3 c", 1010, 270, "Producto B", "font-size:32px", 280))
    for i, (k, a, b) in enumerate(rows):
        y = 330 + i * 100
        inner += f'<div id="{p}-phl{i}" class="hl" style="left:160px;top:{y + 6}px;width:1160px;height:88px"></div>'
        inner += f'<div id="{p}-pr{i}" class="a" style="left:150px;top:{y}px;width:1180px;height:2px;background:{EDGE}"></div>'
        last = i == 4
        inner += txt(f"{p}-pk{i}", "h3", 200, y + 28, k, f"font-size:30px;font-weight:{800 if last else 600}")
        inner += txt(f"{p}-pv{i}", "h3 c", 700, y + 26, a, "font-size:36px", 280) + txt(f"{p}-pw{i}", "h3 c", 1010, y + 26, b, "font-size:36px", 280)
    inner += (box(f"{p}-bn", 1400, 250, 370, 400, f"border-color:{YEL}") + txt(f"{p}-bnk", "k", 1440, 290, "Si la línea es", f"color:{YEL}") +
              txt(f"{p}-bnt", "h2", 1440, 340, "el cuello de botella", "font-size:46px", 300) +
              txt(f"{p}-bns", "b", 1440, 470, "y hay demanda para ambos:", "font-size:28px", 300) +
              txt(f"{p}-bnw", "h3 teal", 1440, 570, "prioriza B", "font-size:36px") +
              txt(f"{p}-also", "s", 1400, 690, "Considerando también compromisos comerciales, restricciones de materiales y demás condiciones del negocio.", "font-size:28px", 370))
    c.layer(c.s("e15"), c.s("e20"), inner)
    c.a(f"IN('#{p}-pk', {c.p('e15', .4)});IN('#{p}-pb,#{p}-pa,#{p}-pbh', {c.p('e15', .7)});IN('{','.join(f'#{p}-pr{i},#{p}-pk{i},#{p}-pv{i},#{p}-pw{i}' for i in range(5))}', {c.e('e15')}, {{st:.06}});")
    c.a(f"TO('#{p}-phl2', {c.s('e16')}, {{opacity:1}}, .3);TO('#{p}-pv2', {c.s('e16')}, {{color:'{GREEN}'}}, .3);TO('#{p}-phl2', {c.s('e17')}, {{opacity:0}}, .3);")
    c.a(f"TO('#{p}-phl4', {c.s('e17')}, {{opacity:1}}, .3);TO('#{p}-pw4', {c.p('e17', .5)}, {{color:'{GREEN}'}}, .3);")
    c.a(f"IN('#{p}-bn,#{p}-bnk,#{p}-bnt', {c.s('e18')});IN('#{p}-bns', {c.p('e18', .45)});POP('#{p}-bnw', {c.p('e18', .8)});IN('#{p}-also', {c.p('e19', .2)});")
    inner = (txt(f"{p}-z1", "h2 c mut", 200, 330, "No solamente cómo producir más rápido,", "", 1520) +
             txt(f"{p}-z2", "h2 c", 200, 470, 'sino cómo utilizar los recursos limitados de la empresa para generar <span class="teal">el mayor valor posible</span>.', "", 1520))
    c.layer(c.s("e20"), c.e("e21", .3), inner)
    c.a(f"IN('#{p}-z1', {c.s('e21')});IN('#{p}-z2', {c.p('e21', .35)}, {{d:.8}});")
    c.decision(c.e("e21", .3), "¿Cómo debemos asignar nuestros recursos para maximizar la generación de valor del negocio?")
    c.chrome("Indicador 5 · Rentabilidad", 4)
    return c


def revelacion():
    c = Ch("revelacion"); p = "r"
    qs = ["¿Qué necesita el cliente?", "¿Podemos cumplirlo?", "¿Cuánto aprovechamos de nuestros recursos?", "¿Cuánto nos cuesta entregar el producto?", "¿Cuánto valor generamos?"]
    inner = txt(f"{p}-k", "k", 0, 160, "Modelo integral de dirección de operaciones", "text-align:center;width:1920px")
    inner += f'<div id="{p}-ln" class="line" style="left:250px;top:330px;width:1420px"></div>'
    for i in range(5):
        x = 110 + i * 350
        inner += f'<div id="{p}-c{i}" class="dot" style="left:{x + 120}px;top:290px;width:80px;height:80px;background:{CARD};border:3px solid {EDGE}"></div>'
        inner += txt(f"{p}-n{i}", "h3 c", x + 120, 308, f"0{i + 1}", "font-size:32px", 80)
        inner += txt(f"{p}-t{i}", "h3 c", x, 410, esc(NAMES[i]), "font-size:30px", 320)
        inner += txt(f"{p}-q{i}", "b c", x, 510, esc(qs[i]), "font-size:28px", 320)
    nn = ["Seguridad", "Calidad", "Inocuidad", "Cumplimiento", "Sostenibilidad"]
    inner += box(f"{p}-nb", 150, 730, 1620, 200, f"border-color:{YEL}") + txt(f"{p}-nk", "k", 0, 765, "Condiciones no negociables", f"color:{YEL};text-align:center;width:1920px")
    for i, s in enumerate(nn):
        inner += pill(f"{p}-nn{i}", 230 + i * 300, 830, s, "font-size:28px")
    c.layer(0, c.s("r08"), inner)
    c.a(f"IN('#{p}-k', .2);GROW('#{p}-ln', {c.p('r01', .3)}, 1.2);POP('{','.join(f'#{p}-c{i}' for i in range(5))}', {c.p('r01', .3)}, {{st:.15}});IN('{','.join(f'#{p}-n{i},#{p}-t{i}' for i in range(5))}', {c.p('r01', .5)}, {{st:.05}});")
    c.a(f"DIM('{','.join(f'#{p}-t{i}' for i in range(5))}', {c.e('r01')}, .45);")
    for i in range(5):
        lid = f"r0{i + 2}"
        c.a(f"TO('#{p}-c{i}', {c.s(lid)}, {{backgroundColor:'{TEAL}', borderColor:'{TEAL}'}}, .4);TO('#{p}-t{i}', {c.s(lid)}, {{opacity:1}}, .3);IN('#{p}-q{i}', {c.p(lid, .3)});")
    c.a(f"IN('#{p}-nb,#{p}-nk', {c.s('r07')});POP('{','.join(f'#{p}-nn{i}' for i in range(5))}', {c.p('r07', .3)}, {{st:.18}});")
    # B · árbol de indicadores
    nodes = [("Rentabilidad", 860, 220, 1), ("Ventas", 420, 370, 2), ("COGS", 1300, 370, 2), ("Demanda y OTIF", 330, 520, 3),
             ("Materia prima", 760, 520, 3), ("Conversión", 1300, 520, 3), ("Inventarios", 1660, 520, 3),
             ("Precio y yield", 700, 680, 4), ("Productividad", 1010, 680, 4), ("OEE y mantenimiento", 1320, 680, 4), ("Energía e indirectos", 1630, 680, 4)]
    links = [(0, 1), (0, 2), (1, 3), (2, 4), (2, 5), (2, 6), (4, 7), (5, 8), (5, 9), (5, 10)]
    W = {1: 280, 2: 240, 3: 280, 4: 290}
    svg = '<svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
    for i, (a, b) in enumerate(links):
        xa, ya = nodes[a][1], nodes[a][2] + 40; xb, yb = nodes[b][1], nodes[b][2]
        svg += f'<path id="{p}-lk{i}" d="M{xa} {ya} C{xa} {(ya + yb) / 2} {xb} {(ya + yb) / 2} {xb} {yb}" fill="none" stroke="{EDGE}" stroke-width="3" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>'
    svg += "</svg>"
    inner = svg + txt(f"{p}-tk", "k", 150, 150, "Árbol de indicadores financieros y operativos")
    for i, (nm, x, y, lv) in enumerate(nodes):
        w = W[lv]; col = TEAL if lv == 1 else (BLUE if lv == 2 else EDGE)
        inner += f'<p id="{p}-tn{i}" class="pill c" style="left:{x - w // 2}px;top:{y}px;width:{w}px;font-size:{30 if lv < 3 else 28}px;border-color:{col};padding:16px 10px">{esc(nm)}</p>'
    inner += txt(f"{p}-ts", "b c", 0, 880, "Decenas de indicadores operativos que nos ayudan a explicar los resultados.", "font-size:32px", 1920)
    c.layer(c.s("r08"), c.s("r09"), inner)
    t = c.s("r08")
    order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    for k, i in enumerate(order):
        c.a(f"POP('#{p}-tn{i}', {t + .15 + k * .22});")
    for i, (a, b) in enumerate(links):
        c.a(f"tl.to('#{p}-lk{i}', {{strokeDashoffset:0, duration:.4, ease:'power2.out'}}, {t + .15 + b * .22 - .15});")
    c.a(f"IN('#{p}-ts', {c.p('r08', .55)});")
    # C · silos
    dep = [("Producción", "maximizar el volumen", 220, 220, "r10"), ("Mantenimiento", "maximizar la disponibilidad", 1240, 220, "r11"),
           ("Compras", "minimizar el precio", 220, 640, "r12"), ("Logística", "reducir el costo de transporte", 1240, 640, "r13")]
    inner = (f'<div id="{p}-em" class="dot" style="left:810px;top:390px;width:300px;height:300px;background:{CARD};border:4px solid {TEAL}"></div>' +
             txt(f"{p}-emt", "h3 c", 810, 490, "La empresa", "font-size:36px", 300) + txt(f"{p}-ems", "b c bad", 810, 545, "", "font-size:28px", 300))
    for i, (d, g, x, y, lid) in enumerate(dep):
        inner += box(f"{p}-d{i}", x, y, 460, 200) + txt(f"{p}-dk{i}", "h3", x + 36, y + 34, d) + txt(f"{p}-dg{i}", "b", x + 36, y + 100, f'Intenta {esc(g)} <span class="ok">✓</span>', "font-size:28px", 400)
    inner += txt(f"{p}-sx", "h2 c", 0, 900, "Optimizar las partes no garantiza optimizar el sistema.", "font-size:44px", 1920)
    c.layer(c.s("r09"), c.s("r16"), inner)
    c.a(f"POP('#{p}-em,#{p}-emt', {c.p('r09', .5)});")
    for i, (d, g, x, y, lid) in enumerate(dep):
        c.a(f"IN('#{p}-d{i},#{p}-dk{i},#{p}-dg{i}', {c.s(lid)}, {{st:.08}});")
    c.a(f"TO('#{p}-em', {c.p('r14', .5)}, {{borderColor:'{RED}'}}, .4);SET('#{p}-ems', {c.p('r14', .5)}, {{textContent:'pierde rentabilidad'}});IN('#{p}-ems', {c.p('r14', .55)}, {{y:10}});IN('#{p}-sx', {c.s('r15')});")
    # D · sincronizar
    inner = (txt(f"{p}-yk", "k", 0, 220, "La función de un Director de Operaciones", "text-align:center;width:1920px") +
             txt(f"{p}-yt", "h1 c", 0, 290, 'Sincronizar las decisiones', "font-size:90px", 1920) +
             txt(f"{p}-yt2", "h2 c teal", 0, 420, "para alcanzar los resultados del negocio", "", 1920))
    for i, d in enumerate(["Producción", "Mantenimiento", "Compras", "Logística"]):
        inner += pill(f"{p}-ys{i}", 260 + i * 370, 620, d, f"font-size:30px;border-color:{TEAL}")
    inner += f'<div id="{p}-yl" class="bar" style="left:260px;top:740px;width:1400px;height:8px;background:{TEAL};border-radius:4px"></div>'
    c.layer(c.s("r16"), c.dur, inner)
    c.a(f"IN('#{p}-yk', {c.s('r16')});IN('#{p}-yt', {c.p('r16', .1)});IN('#{p}-yt2', {c.p('r16', .55)});IN('{','.join(f'#{p}-ys{i}' for i in range(4))}', {c.p('r16', .3)}, {{st:.12}});GROW('#{p}-yl', {c.p('r16', .6)}, 1);")
    c.chrome("Cómo se conectan los cinco indicadores", 4)
    return c


def cierre():
    c = Ch("cierre"); p = "z"
    olds = ["¿Por qué disminuyó el OEE?", "¿Por qué incumplimos la meta de productividad?"]
    news = ["¿Qué resultado esperaba el negocio?", "¿Qué resultado obtuvimos?", "¿Qué desviaciones operativas explican la diferencia?", "¿Qué decisiones necesitamos tomar para corregirla?"]
    inner = txt(f"{p}-k", "k", 150, 160, "En tu próxima reunión de resultados")
    inner += txt(f"{p}-big", "h1 c", 0, 440, "Tu próxima reunión de resultados", "font-size:90px", 1920)
    for i, q in enumerate(olds):
        inner += txt(f"{p}-o{i}", "h3 mut", 150, 230 + i * 70, esc(q), "font-size:34px")
    inner += f'<div id="{p}-os0" class="strike" style="left:150px;top:256px;width:470px;height:4px"></div><div id="{p}-os1" class="strike" style="left:150px;top:326px;width:770px;height:4px"></div>'
    inner += txt(f"{p}-cp", "h2", 150, 430, "Comienza preguntando:", "font-size:46px")
    for i, q in enumerate(news):
        y = 530 + i * 105
        inner += box(f"{p}-nb{i}", 150, y, 1620, 88) + txt(f"{p}-nn{i}", "h3 teal", 190, y + 20, f"{i + 1}", "font-size:36px") + txt(f"{p}-nt{i}", "h3", 260, y + 20, esc(q), "font-size:36px")
    c.layer(0, c.s("z08"), inner)
    c.a(f"IN('#{p}-big', {c.p('z01', .1)}, {{d:.8}});OUT('#{p}-big', {c.s('z02', -.1)});IN('#{p}-k', {c.s('z02')});IN('#{p}-o0', {c.p('z02', .2)});IN('#{p}-o1', {c.p('z02', .55)});GROW('#{p}-os0,#{p}-os1', {c.e('z02')}, .4, .2);IN('#{p}-cp', {c.s('z03')});")
    c.a("".join(f"IN('#{p}-nb{i},#{p}-nn{i},#{p}-nt{i}', {c.s(f'z0{4 + i}')}, {{x:-30,y:0}});" for i in range(4)))
    inner = (txt(f"{p}-q1", "h2 c", 200, 260, 'La excelencia operacional <span class="mut">no consiste en tener todos los indicadores en verde.</span>', "", 1520) +
             txt(f"{p}-q2", "h2 c", 200, 460, 'Consiste en construir un sistema capaz de <span class="teal">cumplir sus compromisos</span>, <span class="yel">controlar sus riesgos</span> y <span class="ok">generar valor económico</span> de manera sostenible.', "", 1520))
    c.layer(c.s("z08"), c.s("z10"), inner)
    c.a(f"IN('#{p}-q1', {c.s('z08')}, {{d:.8}});IN('#{p}-q2', {c.s('z09')}, {{d:.8}});")
    inner = (f'<img id="{p}-lg" src="assets/brand/logo-horizontal-neg.png" alt="SIKE" class="a" style="left:660px;top:190px;width:600px" />' +
             txt(f"{p}-ct", "h3 c soft", 260, 400, "Aprende a conectar los indicadores operativos con los resultados financieros de tu empresa.", "font-size:36px;font-weight:500", 1400) +
             f'<p id="{p}-sb" class="pill c" style="left:760px;top:520px;width:400px;font-size:36px;background:{RED};border-color:{RED};padding:20px 10px">Suscríbete</p>' +
             box(f"{p}-nx", 360, 690, 1200, 200, f"border-color:{TEAL}") + txt(f"{p}-nxk", "k", 410, 730, "Próximo video") +
             txt(f"{p}-nxt", "h3", 410, 780, "Desglose del costo de los bienes vendidos: las pérdidas económicas detrás de cada proceso", "font-size:34px", 1100))
    c.layer(c.s("z10"), c.s("z12"), inner)
    c.a(f"POP('#{p}-lg', {c.s('z10')});IN('#{p}-ct', {c.p('z10', .2)});POP('#{p}-sb', {c.p('z10', .75)}, {{from:.7}});IN('#{p}-nx,#{p}-nxk', {c.s('z11')});IN('#{p}-nxt', {c.p('z11', .2)});")
    inner = (f'<img id="{p}-lv" src="assets/brand/logo-vertical-neg.png" alt="SIKE" class="a" style="left:760px;top:220px;width:400px" />' +
             txt(f"{p}-tg", "h3 c soft", 0, 690, "Soluciones Innovación Kaizen e Ingeniería", "font-size:34px;font-weight:500;letter-spacing:.04em", 1920))
    c.layer(c.s("z12"), c.dur, inner)
    c.a(f"POP('#{p}-lv', {c.s('z12')}, {{from:.9, d:.8}});IN('#{p}-tg', {c.p('z12', .5)});")
    c.layers.insert(0, '<div class="bg" id="cierre-bg"></div>')
    return c


CHAPTERS = {"gancho": gancho, "mentalidad": mentalidad, "ind1": ind1, "ind2": ind2, "ind3": ind3, "ind4": ind4, "ind5": ind5, "revelacion": revelacion, "cierre": cierre}


def _len(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())


def build():
    os.makedirs(f"{ROOT}/compositions", exist_ok=True)
    starts, t, built = [], 0.0, {}
    for ch in ORDER:
        c = CHAPTERS[ch]()
        open(f"{ROOT}/compositions/{ch}.html", "w").write(c.html())
        built[ch] = c
        starts.append(round(t, 2)); t += c.dur
    total = round(t, 2)
    hosts, audio = [], []
    for i, ch in enumerate(ORDER):
        st, d = starts[i], built[ch].dur
        hosts.append(f'      <div id="{ch}" class="clip" data-composition-id="{ch}" data-composition-src="compositions/{ch}.html" data-start="{st:.2f}" data-duration="{d:.2f}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
        audio.append(f'      <audio id="vo-{ch}" class="clip" src="assets/vo/{ch}.wav" data-start="{st:.2f}" data-duration="{TIMING[ch]["duration"]:.2f}" data-track-index="3" data-volume="1"></audio>')
        if i:
            audio.append(f'      <audio id="sfx-cut-{ch}" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{max(st - .3, 0):.2f}" data-duration="{min(_len(ROOT + "/assets/sfx/whoosh-short.mp3"), 2):.2f}" data-track-index="4" data-volume="0.22"></audio>')
    g = built["gancho"]
    hit = g.p("g06", .78)
    audio.append(f'      <audio id="sfx-caida" class="clip" src="assets/sfx/impact-bass-1.mp3" data-start="{hit:.2f}" data-duration="{_len(ROOT + "/assets/sfx/impact-bass-1.mp3"):.2f}" data-track-index="4" data-volume="0.4"></audio>')
    audio.append(f'      <audio id="music" class="clip" src="assets/music/bed.wav" data-start="0" data-duration="{total:.2f}" data-track-index="5" data-volume="0.18"></audio>')
    html = open(f"{ROOT}/tools/index.tpl.html").read()
    html = html.replace("{{TOTAL}}", f"{total:.2f}").replace("{{HOSTS}}", "\n".join(hosts)).replace("{{AUDIO}}", "\n".join(audio))
    open(f"{ROOT}/index.html", "w").write(html)
    json.dump({"total": total, "starts": dict(zip(ORDER, starts)), "durs": {ch: built[ch].dur for ch in ORDER}}, open(f"{ROOT}/tools/layout.json", "w"), indent=1)
    return total


if __name__ == "__main__":
    print("total", build())
