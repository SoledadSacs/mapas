"""Colchón musical sintetizado: pad en La menor (Am–F–C–G) a 84 bpm con pulso suave. Uso: make_music.py <segundos>"""
import sys, numpy as np, soundfile as sf
SR = 44100; DUR = float(sys.argv[1]); BPM = 84; BEAT = 60 / BPM; BAR = 4 * BEAT
N = int(DUR * SR); out = np.zeros((N, 2), np.float32)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]   # Am F C G
def pad(freqs, n):
    t = np.arange(n) / SR; s = np.zeros(n)
    for k, f in enumerate(freqs):
        for h, a in ((1, 1), (2, .35), (3, .12)):
            det = 1 + .0025 * (k - 1.5)
            s += a * np.sin(2 * np.pi * f * h * det * t + k) / (1 + k * .15)
    env = np.minimum(1, t / 1.6) * np.minimum(1, (n / SR - t) / 1.6)
    return s * env
seg = int(2 * BAR * SR); i = 0; pos = 0
rng = np.random.default_rng(4)
while pos < N:
    ch = CH[i % 4]; n = min(seg + int(1.6 * SR), N - pos)
    p = pad([hz(m) for m in ch], n) * .05
    out[pos:pos + n, 0] += p; out[pos:pos + n, 1] += np.roll(p, 220)
    # bajo
    tb = np.arange(n) / SR; b = np.sin(2 * np.pi * hz(ch[0] - 12) * tb) * np.minimum(1, tb / .8) * np.minimum(1, (n / SR - tb) / 1.2) * .06
    out[pos:pos + n] += b[:, None]
    # pulso: corcheas de la quinta y la octava, presente 3 de cada 4 ciclos
    if (i // 8) % 4 != 3:
        for k in range(16):
            st = pos + int(k * BEAT / 2 * SR); L = int(.5 * SR)
            if st + L > N or st >= pos + seg: break
            f = hz(ch[[0, 2, 3, 2][k % 4]] + 12)
            tt = np.arange(L) / SR
            v = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9) * (.022 if k % 2 else .03)
            out[st:st + L, 0] += v * (.8 if k % 2 else 1); out[st:st + L, 1] += v * (1 if k % 2 else .8)
    pos += seg; i += 1
fi, fo = int(3 * SR), int(5 * SR)
out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out /= np.abs(out).max() / .5
sf.write(sys.argv[2] if len(sys.argv) > 2 else 'assets/music/bed.wav', out, SR)
print('music', DUR, 's')
