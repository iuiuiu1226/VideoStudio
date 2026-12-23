"""Bring the voice forward and the drums down from the point where the whole band comes in.

usage: remix.py OUT.wav [drums_db] [voice_target_db]   (run in the folder with the separated stems)
Times are video times; the recording starts OFF seconds earlier.
"""
import re, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter
from scipy.ndimage import gaussian_filter1d
sr, OFF, LIVE = 44100, 1.64, 1.41            # live-take time + LIVE = recording time
START = 30.98
out, gd = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else -6.0
target = float(sys.argv[3]) if len(sys.argv) > 3 else -17.5
rd = lambda f: sf.read(f, dtype="float32")[0]
x, drums, rof, nd, live = map(rd, ("mix44.wav", "drums.wav", "voc_rof.wav", "voc_nd.wav", "voc_far.wav"))
n = len(x); live = np.pad(live, ((int(LIVE * sr), n), (0, 0)))[:n]
FILL = {44.77, 47.53, 64.80, 67.95, 88.60, 91.10}   # the voice cannot be recovered here: use the live take's voice
ROF = {31.08, 36.13, 38.03, 41.93}           # the drum-free pass picked up instruments here
T = lambda s: sum(float(p) * k for p, k in zip(s.split(":"), (3600, 60, 1)))
lines = []
for l in open("subs.ass", encoding="utf-8"):
    q = re.match(r"Dialogue: 1,([\d:.]+),([\d:.]+),ZH", l)
    if q and T(q[1]) > 30:
        lines.append([T(q[1]), T(q[2])])
db = lambda g: 10 ** (g / 20)
def peak(y, f, g, Q):
    A = 10 ** (g / 40); w = 2 * np.pi * f / sr; a = np.sin(w) / 2 / Q
    b = [1 + a * A, -2 * np.cos(w), 1 - a * A]; c = [1 + a / A, -2 * np.cos(w), 1 - a / A]
    return lfilter(np.array(b) / c[0], np.array(c) / c[0], y, axis=0).astype(np.float32)
def loud(y):                                  # level of the sung parts, ignoring gaps
    m = y.mean(1); m = m[: len(m) // 2205 * 2205].reshape(-1, 2205); e = (m ** 2).mean(1)
    return 10 * np.log10(e[e >= np.percentile(e, 50)].mean() + 1e-12)
def env(points):                              # piecewise gain in dB -> smooth linear gain
    g = np.zeros(n // 441 + 1, np.float32)
    for a, b, v in points:
        g[max(0, int((a + OFF) * 100)): int((b + OFF) * 100)] = v
    g = gaussian_filter1d(g, 6); return db(np.interp(np.arange(n) / 441, np.arange(len(g)), g))[:, None].astype(np.float32)
sel = np.zeros((n, 1), np.float32); keep, add, rows = [], [], []
for i, (a, b) in enumerate(lines):
    e = lines[i + 1][0] if i + 1 < len(lines) else 97; s = slice(int((a + OFF) * sr), int((b + OFF) * sr))
    fill, k = round(a, 2) in FILL, round(a, 2)
    src = live if fill else rof if k in ROF else nd
    g = float(np.clip(target - loud(src[s]), 0, 10)); rows.append((a, "live" if fill else "own", round(loud(src[s]), 1), round(g, 1)))
    if k not in ROF: sel[int((a + OFF) * sr): int((e + OFF) * sr)] = 1
    keep.append((a, e, 0.0 if fill else g)); add.append((a - .05, e - .05, g if fill else -90))
sel = gaussian_filter1d(sel, 1500, axis=0)
own = nd * sel + rof * (1 - sel); own[: int((START + OFF) * sr)] = rof[: int((START + OFF) * sr)]
rest = x - drums - own
on = gaussian_filter1d((np.arange(n) >= (START + OFF) * sr).astype(np.float32), 700)[:, None]
g_live = env([(-9, 200, -90)] + add); g_live[g_live < 1e-3] = 0
voice = own * env(keep) + live * g_live
hp = sosfilt(butter(2, 130, "high", fs=sr, output="sos"), voice, axis=0).astype(np.float32)
hp = peak(peak(hp, 3000, 3, .8), 350, -1.5, 1.0)
lv = gaussian_filter1d((hp.mean(1) ** 2), 900); lv = 10 * np.log10(lv + 1e-9)      # gentle 2.5:1 levelling
hp *= db(-np.maximum(0, lv - (target + 1)) * .6)[:, None].astype(np.float32)
band = peak(rest, 2300, -3.5, .7) * db(-2.0) + peak(drums, 3500, -2, .7) * db(gd)
y = (x * (1 - on) + (hp + band) * db(1.2) * on) * .5            # -6 dB of headroom, no limiter needed
sf.write(out, y, sr, subtype="PCM_24")
bp = lambda z: sosfilt(butter(4, [1000, 5000], "band", fs=sr, output="sos"), z, axis=0); R = lambda z: 10 * np.log10((z ** 2).mean() + 1e-12)
print("line  voice     from  gain | voice-band before -> after (all) | 1-5 kHz before -> after")
for (a, b), r in zip(lines, rows):
    s = slice(int((a + OFF) * sr), int((b + OFF) * sr)); o, bb = own[s], (x - own)[s]
    print(f"{a:5.1f} {r[1]:5s} {r[2]:6.1f} {r[3]:+5.1f} | {R(o)-R(bb):6.1f} -> {R(hp[s])-R(band[s]):5.1f} | {R(bp(o))-R(bp(bb)):6.1f} -> {R(bp(hp[s]))-R(bp(band[s])):5.1f} | mix {R(x[s]):.1f}->{R(y[s]*2):.1f}")
s = slice(int((20 + OFF) * sr), int((30.8 + OFF) * sr)); print("20-31 s mix level", round(float(R(y[s]*2)), 1), "unchanged before 30.9:", float(np.abs(y * 2 - x)[: int((30.85 + OFF) * sr)].max()), "peak", float(np.abs(y).max()))
