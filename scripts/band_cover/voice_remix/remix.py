"""Bring the voice forward and the drums down from the point where the whole band comes in.

usage: remix.py OUT.wav [drums_db] [voice_target_db] [ride_amount] [fill_in_db] [second_ride_amount]   (run in the folder with the separated stems)
Times are video times; the recording starts OFF seconds earlier.
"""
import re, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter
from scipy.ndimage import gaussian_filter1d
sr, OFF, LIVE = 44100, 1.64, 1.41            # live-take time + LIVE = recording time
START = 30.98
MAKEUP = 10 ** (1.8 / 20)
PASS2 = float(sys.argv[6]) if len(sys.argv) > 6 else .6
FILL_IN = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
AMOUNT = float(sys.argv[4]) if len(sys.argv) > 4 else .7      # 0 = as sung, 1 = dead level
out, gd = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else -7.0
target = float(sys.argv[3]) if len(sys.argv) > 3 else -15.5
rd = lambda f: sf.read(f, dtype="float32")[0]
x, drums, rof, nd, live = map(rd, ("mix44.wav", "drums.wav", "voc_rof.wav", "voc_nd.wav", "voc_far.wav"))
n = len(x); live = np.pad(live, ((int(LIVE * sr), n), (0, 0)))[:n]
FILL = {36.13, 38.03, 44.77, 47.53, 49.77, 53.47, 61.83, 64.80, 67.95, 76.83, 88.60, 91.10}   # words are missing here: use the live take's voice
EARLY = -18.5
ROF = {31.08, 36.13, 38.03, 41.93}           # the drum-free pass picked up instruments here
T = lambda s: sum(float(p) * k for p, k in zip(s.split(":"), (3600, 60, 1)))
lines = []                                    # lines before START only get a gentle lift
for l in open("subs.ass", encoding="utf-8"):
    q = re.match(r"Dialogue: 1,([\d:.]+),([\d:.]+),ZH", l)
    if q:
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
    early = a < START - 1; src = live if fill else rof if k in ROF or early else nd
    g = float(np.clip(target - loud(src[s]), 0, 12)) if not early else float(np.clip(EARLY - loud(src[s]), 0, 5)); rows.append((a, "live" if fill else "own", round(loud(src[s]), 1), round(g, 1)))
    if k not in ROF and not early: sel[int((a + OFF) * sr): int((e + OFF) * sr)] = 1
    keep.append((a, e, -6.0 if fill else g)); add.append((a - .05, e - .05, g if fill else -90))
sel = gaussian_filter1d(sel, 1500, axis=0)
own = nd * sel + rof * (1 - sel); own[: int((START + OFF) * sr)] = rof[: int((START + OFF) * sr)]
rest = x - drums - own
on = gaussian_filter1d((np.arange(n) >= (START + OFF) * sr).astype(np.float32), 700)[:, None]
g_live = env([(-9, 200, -90)] + add); g_live[g_live < 1e-3] = 0
def spectrum(y, ks):                          # average level in third-octave bands over the given lines
    z = np.concatenate([y[int((a + OFF) * sr): int((b + OFF) * sr)].mean(1) for a, b in lines if round(a, 2) in ks])
    P = np.mean([np.abs(np.fft.rfft(z[i:i + 4096] * np.hanning(4096))) ** 2 for i in range(0, len(z) - 4096, 2048)], 0); f = np.fft.rfftfreq(4096, 1 / sr)
    return np.array([10 * np.log10(P[(f > c / 1.19) & (f < c * 1.19)].mean() + 1e-12) for c in BANDS])
BANDS = np.array([160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300])
diff = spectrum(nd, {round(a, 2) for a, b in lines if a > START} - FILL - ROF) - spectrum(live, FILL); diff = np.convolve(np.pad(diff - diff.mean(), 1, mode='edge'), [.25, .5, .25], 'valid'); diff = np.clip(diff * .7, -3, 3)
print("tone match for the live voice (dB):", dict(zip(BANDS.tolist(), diff.round(1).tolist())))
from scipy.signal import firwin2, fftconvolve
fir = firwin2(2049, np.concatenate([[0], BANDS, [sr / 2]]) / (sr / 2), db(np.concatenate([[diff[0]], diff, [diff[-1]]])))
live = np.stack([fftconvolve(live[:, c], fir, mode="same") for c in (0, 1)], 1).astype(np.float32)
voice = own * env(keep) + live * g_live
hp = sosfilt(butter(2, 130, "high", fs=sr, output="sos"), voice, axis=0).astype(np.float32)
hp = peak(peak(hp, 3000, 4, .8), 350, -2, 1.0)
hs = butter(2, 200, "high", fs=sr, output="sos")
def ride(z, goal, amount=AMOUNT, up=9, down=8, size=12):
    """A fader ride: move the voice towards one level, `amount` of the way, and leave the rests alone. Returns gain in dB per 10 ms."""
    w = sosfilt(hs, z.mean(1)); w = w[: len(w) // 441 * 441].reshape(-1, 441); p = (w ** 2).mean(1)
    L = 10 * np.log10(gaussian_filter1d(p, size) + 1e-9); g = np.clip((goal - L) * amount, -down, up)
    sung = L > goal - 15; t = np.arange(len(L)); g = np.interp(t, t[sung], g[sung]); g[~sung] = np.minimum(g[~sung], 2)
    return gaussian_filter1d(g, 7), gaussian_filter1d(1 - gaussian_filter1d(sung.astype(float), 6), 12)
spread = lambda g: db(np.interp(np.arange(n) / 441, np.arange(len(g)), g))[:, None].astype(np.float32)
before = hp.copy(); g, rest_now = ride(hp, target); hp = hp * spread(g)
if PASS2: hp = hp * spread(ride(hp, target, PASS2, 5, 5, 25)[0])      # second, slower ride evens out whole phrases
lv = 10 * np.log10(gaussian_filter1d(hp.mean(1) ** 2, 900) + 1e-9)                 # single syllables that still jump out
hp *= db(-np.maximum(0, lv - (target + 3)) * .6)[:, None].astype(np.float32)
music = peak(rest, 2300, -3.5, .7) * db(-3.0)
drum_out = peak(drums, 3500, -2, .7) * db(gd)      # one fixed amount: the drummer's own dynamics stay as played
music = music * spread(FILL_IN * rest_now)       # the band comes up a little while the singer breathes
band = music + drum_out
early = rof * env(keep); lift = early * spread(ride(early, EARLY + .5, up=6, down=4)[0]) - rof                   # before START: the untouched recording plus some extra voice
y = ((x + peak(lift, 3000, 2, .8)) * (1 - on) + (hp + band) * MAKEUP * on) * .5            # -6 dB of headroom, no limiter needed
sf.write(out, y, sr, subtype="PCM_24")
bp = lambda z: sosfilt(butter(4, [1000, 5000], "band", fs=sr, output="sos"), z, axis=0); R = lambda z: 10 * np.log10((z ** 2).mean() + 1e-12)
print("line  voice     from  gain | voice-band before -> after (all) | 1-5 kHz before -> after")
for (a, b), r in zip(lines, rows):
    s = slice(int((a + OFF) * sr), int((b + OFF) * sr)); o, bb = own[s], (x - own)[s]
    print(f"{a:5.1f} {r[1]:5s} {r[2]:6.1f} {r[3]:+5.1f} | {R(o)-R(bb):6.1f} -> {R(hp[s])-R(band[s]):5.1f} | {R(bp(o))-R(bp(bb)):6.1f} -> {R(bp(hp[s]))-R(bp(band[s])):5.1f} | mix {R(x[s]):.1f}->{R(y[s]*2):.1f}")
lev = lambda z: np.array([20 * np.log10(np.sqrt((z[i:i + sr // 5] ** 2).mean()) + 1e-9) for i in range(int(33 * sr), int(96 * sr), sr // 5)])
c = lev(drum_out) - lev(drums); print("drum change over time: %.1f to %.1f dB; loud-soft range before %.1f, after %.1f dB; drums against music on average %.1f -> %.1f dB; peak %.2f" % (c.min(), c.max(), np.ptp(np.percentile(lev(drums), (5, 95))), np.ptp(np.percentile(lev(drum_out), (5, 95))), (lev(drums) - lev(rest)).mean(), (lev(drum_out) - lev(music)).mean(), np.abs(y).max()))
