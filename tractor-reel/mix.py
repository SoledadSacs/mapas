"""Partitura, foley, ambiente y voz → out/mix.wav (48 kHz estéreo). Lee events.json (lo exporta events.mjs desde window.EV)."""
import json, os, sys
import numpy as np, soundfile as sf, soxr
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get('LIB', '/root/lemo-opuscar')
sys.path.insert(0, os.path.join(LIB, 'core', 'audio'))
import sfx as X
import pluck as P
SR = X.SR
rng = np.random.default_rng(5)

E = json.load(open(os.path.join(HERE, 'events.json')))
DUR, EV = E['dur'], E['ev']
first = lambda ty: next(e for e in EV if e['type'] == ty)
N = int((DUR + .5) * SR)
mus, amb, fx, vo = (np.zeros((N, 2), np.float32) for _ in range(4))

# ---------- partitura: 80 bpm, compás de 3 s, guitarra de nailon + pad + bajo pizz + kalimba en los acentos ----------
BPM, B0 = 80, .3
BEAT = 60 / BPM; BAR = 4 * BEAT
CH = {'D': ['D3', 'A3', 'D4', 'F#4', 'A4'], 'A': ['A2', 'E3', 'A3', 'C#4', 'E4'], 'Bm': ['B2', 'F#3', 'B3', 'D4', 'F#4'], 'G': ['G2', 'D3', 'G3', 'B3', 'D4'],
      'Em': ['E3', 'B3', 'E4', 'G4', 'B4']}
PROG = ['D', 'A', 'Bm', 'G']
HIT, LAND, MIST, MOD, BACK, SEAL = first('hit')['t'], first('thump')['t'], first('mist')['t'], None, None, first('stamp')['t']
SECM = {k: v for k, v in [(e['type'], e['t']) for e in EV]}
T_MOD = 20.5; T_BACK = 38.1
def chord_at(t): return PROG[int((t - B0) // BAR) % 4]
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

def pad(notes, dur, v=.05):
    tt = X.t_(dur); out = np.zeros(len(tt))
    for n in notes:
        f = mtof(P.midi(n))
        for det in (-.12, .12): out += np.sin(2 * np.pi * f * (1 + det / 100) * tt + rng.random() * 6) + .25 * np.sin(4 * np.pi * f * tt)
    env = np.minimum(1, tt / .9) * np.minimum(1, (dur - tt) / 1.2)
    return (X.lp(out, 1800) * env * v / len(notes)).astype(np.float32)

def guitar(t0, t1, density, vel=.5):
    """arpegio: density 1 = negras, 2 = corcheas"""
    step = BEAT / density; k0 = int(np.ceil((t0 - B0) / step)); t = B0 + k0 * step; i = k0
    while t < t1:
        ch = CH[chord_at(t)]; pat = [0, 2, 1, 3, 4, 3, 2, 1]
        n = ch[pat[i % 8]]; v = vel * (1.1 if i % (4 * density) == 0 else .85) * (.92 + .16 * rng.random())
        X.add(mus, P.pluck('nylon_guitar', n, None, vel=min(.95, v)), t, .55, -.25 + .5 * (i % 3) / 2)
        t += step; i += 1

def bass(t0, t1, vel=.55):
    b = int(np.ceil((t0 - B0) / BAR)); t = B0 + b * BAR
    while t < t1:
        root = CH[chord_at(t)][0]; m = P.midi(root) - 12 if P.midi(root) > 45 else P.midi(root)
        X.add(mus, P.pluck('upright_bass_pizz', m, None, vel=vel), t, .5, 0); t += BAR

# A · pregunta y 1910: guitarra sola, en negras
guitar(B0, HIT - .55, 1, .45)
# silencio 1: la música se va antes del choque; vuelve con el pad después del golpe
# B · niebla: pad que respira
for b0 in np.arange(B0 + BAR * np.ceil((LAND + .3 - B0) / BAR), T_MOD, BAR):
    X.add(mus, pad(CH[chord_at(b0)][:4], BAR + 1.0, .05), b0 - .5, 1, 0)
X.add(mus, pad(CH['Bm'][:4], 2.6, .04), LAND + .5, 1, 0)
# C · los arreglos: guitarra en corcheas + pad + bajo
guitar(T_MOD, T_BACK - .3, 2, .48)
bass(T_MOD, T_BACK - .3)
for b0 in np.arange(B0 + BAR * np.ceil((T_MOD - B0) / BAR), T_BACK, BAR):
    X.add(mus, pad(CH[chord_at(b0)][:4], BAR + .9, .035), b0 - .3, 1, 0)
# silencio 2 (casi): solo un pad muy bajo hasta el sello
X.add(mus, pad(CH['G'][:4], SEAL - T_BACK + .4, .02), T_BACK, 1, 0)
# final: acorde rasgueado en el sello y arpegio lento que se apaga
X.add(mus, P.strum('nylon_guitar', CH['D'], None, vel=.7, spread=.03), SEAL + .02, .7, 0)
X.add(mus, P.pluck('upright_bass_pizz', 'D2', None, vel=.6), SEAL + .02, .55, 0)
X.add(mus, pad(CH['D'][:4], DUR - SEAL + .3, .04), SEAL, 1, 0)
for k, n in enumerate(['A4', 'F#4', 'D4', 'A3', 'F#4', 'D5']):
    X.add(mus, P.pluck('nylon_guitar', n, None, vel=.42 - k * .03), SEAL + 1.5 + k * BEAT, .5, (-.3, .3)[k % 2])
X.add(mus, P.pluck('kalimba', 'D5', None, vel=.5), DUR - 1.9, .45, .1)
# kalimba en cada acento bermellón
BELL = ['F#5', 'A5', 'D6', 'E6']
for e in EV:
    if e['type'] == 'bell':
        X.add(mus, P.pluck('kalimba', BELL[e['i']], None, vel=.35 if e.get('soft') else .6), e['t'], .5 if e.get('soft') else .8, (-.4, -.1, .15, .4)[e['i']])

# ---------- ambiente ----------
def wind(d, v):
    w = X.lp(X.brown(d), 700) * (.7 + .3 * np.sin(2 * np.pi * .13 * X.t_(d)))
    e = np.minimum(1, X.t_(d) / 1.2) * np.minimum(1, (d - X.t_(d)) / 1.0)
    return (w * e * v).astype(np.float32)
wi = first('wind_in')['t']
X.add(amb, wind(MIST + 2.2 - wi, .06), wi, 1, -.2)                       # viento de campo, 1910 (entra antes del primer trazo)
X.add(amb, wind(DUR - T_MOD + .6, .035), T_MOD - .6, 1, .2)               # viento suave, hoy
room = X.lp(X.noise(DUR), 1200) * .006; amb[:len(room), 0] += room; amb[:len(room), 1] += room
for k in range(6):                                                         # pájaros lejanos en 1910
    tt = X.t_(.22); f = 2800 + 600 * rng.random(); ch = np.sin(2 * np.pi * (f + 900 * tt / .22) * tt) * np.sin(np.pi * tt / .22) ** 2
    X.add(amb, (ch * .03).astype(np.float32), 5.4 + k * 1.05 + rng.random() * .3, 1, rng.uniform(-.7, .7))

# ---------- foley ----------
def brush(d):
    n = X.noise(d); tt = X.t_(d)
    x = X.bp(n, 1400, 5200) * (.6 + .4 * np.sin(2 * np.pi * 9 * tt)) * np.sin(np.pi * np.minimum(1, tt / d)) ** .7
    return (x * .05).astype(np.float32)
def pencil(d):
    tt = X.t_(d); n = X.hp(X.noise(d), 3000)
    strokes = (np.sin(2 * np.pi * 6.5 * tt + rng.random()) > -.2).astype(float)
    return (X.lp(n, 9000) * strokes * np.sin(np.pi * tt / d) ** .5 * .03).astype(np.float32)
def clank(v=1.0):
    d = .18; tt = X.t_(d)
    x = sum(a * np.sin(2 * np.pi * f * tt + rng.random() * 6) * X.env_exp(d, tau) for f, a, tau in [(310, .7, .05), (740, .5, .03), (1230, .3, .02)])
    return (X.norm(x + X.hp(X.noise(d), 2000) * X.env_exp(d, .004) * .6) * v).astype(np.float32)

for e in EV:
    t, ty = e['t'], e['type']
    if ty == 'brush': X.add(fx, brush(e['dur']), t, 1, rng.uniform(-.5, .5))
    elif ty == 'pencil': X.add(fx, pencil(e['dur']), t, 1, rng.uniform(-.3, .3))
    elif ty == 'clank_on':
        k = 0; tt = t
        while tt < e['end']: X.add(fx, clank(.05 + .03 * (k % 2)), tt, 1, -.2 + .1 * (k % 3)); k += 1; tt += .33 if k < 4 else .26
    elif ty == 'hit':
        X.add(fx, X.thump(.22, 95).astype(np.float32), t, 1, -.3); X.add(fx, clank(.22), t, 1, -.3); X.add(fx, X.crash(.06).astype(np.float32), t + .02, 1, -.3)
    elif ty == 'creak':
        for k in range(5): X.add(fx, X.creak(.05).astype(np.float32), t + k * .32, 1, 0)
    elif ty == 'thump':
        X.add(fx, X.thump(.5, 55).astype(np.float32), t, 1, 0); X.add(fx, X.crash(.09).astype(np.float32), t + .03, 1, .1)
    elif ty == 'mist': X.add(fx, X.whoosh(2.8, .05).astype(np.float32), t, 1, 0)   # sigue sonando sobre el corte (L)
    elif ty == 'swirl':
        d = e['end'] - t; tt = X.t_(d); x = X.bp(X.noise(d), 600, 2400) * (.5 + .5 * np.sin(2 * np.pi * 5.5 * tt)) * np.minimum(1, tt / .4) * np.minimum(1, (d - tt) / .5)
        X.add(fx, (x * .02).astype(np.float32), t, 1, .3)
    elif ty == 'spin':
        d = e['end'] - t; tt = X.t_(d); x = np.sin(2 * np.pi * 92 * tt) * (.6 + .4 * np.sin(2 * np.pi * 14 * tt)) * np.minimum(1, tt / .4) * np.minimum(1, (d - tt) / .5)
        X.add(fx, (X.lp(x, 400) * .02).astype(np.float32), t, 1, -.2)
    elif ty == 'stamp': X.add(fx, X.thump(.3, 80).astype(np.float32), t, 1, -.4)

# ---------- voz: compresión y limitador antes de igualar nivel ----------
for e in EV:
    if e['type'] != 'vo': continue
    y, sr = sf.read(os.path.join(HERE, 'voices', e['id'] + '.wav'), dtype='float32')
    if y.ndim > 1: y = y.mean(1)
    y = soxr.resample(y, sr, SR); y = X.hp(y, 90).astype(np.float32)
    X.add(vo, y, e['t'], 1, 0)
v = vo[:, 0]
rms = np.sqrt(np.mean(v[np.abs(v) > 1e-4] ** 2))
v = X.limit(v, ceil=rms * 3.5); v = X.compress(v, thr=rms * 1.4, ratio=3)
vo[:, 0] = vo[:, 1] = v

# ---------- balance: voz ≈ 9 dB sobre la música; la música baja ~4 dB bajo la voz ----------
def rms_of(x): x = x[np.abs(x).sum(1) > 1e-5]; return np.sqrt(np.mean(x ** 2)) if len(x) else 1e-9
vm = rms_of(vo); mm = rms_of(mus)
mus *= (vm / 10 ** (9 / 20)) / mm
act = np.convolve((np.abs(vo[:, 0]) > vm * .25).astype(float), np.ones(int(.3 * SR)) / int(.3 * SR), 'same')
duck = 1 - .37 * np.clip(act * 3, 0, 1)
mus *= duck[:, None].astype(np.float32)
fx *= (vm / rms_of(fx)) * .55 if rms_of(fx) > 0 else 1
amb *= (vm / rms_of(amb)) * .16
mix = vo + mus + fx + amb
# reverb corta y suave a todo menos la voz seca
ir = (X.lp(X.noise(.9), 3500) * X.env_exp(.9, .18)).astype(np.float32); ir /= np.abs(ir).sum() / 3
from scipy.signal import fftconvolve
for c in range(2): mix[:, c] += fftconvolve(mus[:, c] + fx[:, c], ir)[:N] * .12
mix = mix[:int(DUR * SR)]
for c in range(2): mix[:, c] = X.limit(mix[:, c], .9)
mix *= .89 / np.abs(mix).max()
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix, SR, subtype='PCM_24')
# medición por bandas (graves bajo control)
from scipy.signal import welch
f, p = welch(mix.mean(1), SR, nperseg=8192); lo = p[(f >= 20) & (f < 120)].sum(); rest = p[(f >= 120) & (f < 20000)].sum()
print('out/mix.wav', round(DUR, 2), 's · energía 20–120 Hz frente al resto', round(10 * np.log10(lo / rest), 1), 'dB')
