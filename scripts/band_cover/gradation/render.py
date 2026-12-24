"""ぐらでーしょん cover: live band in its own colours, anime in comic panels, lyrics that grow into a rainbow.

usage: render.py show.json OUT.mp4 [--range a,b]      or      render.py show.json PREFIX --stills t1,t2,...
Times are seconds in the close-camera video, which also supplies the sound.
"""
import json, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
P = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]
BEATS = np.array(P["beats"]); BLUR = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
PAL = np.array([[96, 205, 255], [150, 130, 255], [255, 105, 185], [255, 150, 110], [255, 214, 102], [255, 150, 110], [255, 105, 185], [150, 130, 255], [96, 205, 255]], np.float32)[:, ::-1]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
ease = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
back = lambda x: 1 + 2.4 * (np.clip(x, 0, 1) - 1) ** 3 + 1.4 * (np.clip(x, 0, 1) - 1) ** 2
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def rainbow(p):
    p = np.mod(p, 1) * (len(PAL) - 1); i = np.minimum(p.astype(np.int32), len(PAL) - 2)
    return PAL[i] + (PAL[i + 1] - PAL[i]) * (p - i)[..., None]


class Clip:
    """30 fps reader that is cheap for forward reads, slow motion and freeze frames."""
    def __init__(s, path): s.c = cv2.VideoCapture(path); s.i = -1; s.f = None; s.n = int(s.c.get(7))
    def at(s, t):
        k = int(np.clip(round(t * FPS), 0, s.n - 1))
        if k == s.i: return s.f
        if k < s.i or k > s.i + 45: s.c.set(1, k); s.i = k - 1
        while s.i < k:
            ok, f = s.c.read(); s.i += 1
            if ok: s.f = f
        return s.f


SRC = {k: v for k, v in P["sources"].items()}; OPEN = {}
def clip(src, tag):
    if (src, tag) not in OPEN: OPEN[(src, tag)] = Clip(SRC[src])
    return OPEN[(src, tag)]


# ---------- live picture ----------
def live(t):
    n, s = max((i, s) for i, s in enumerate(P["shots"]) if s["t0"] <= t or i == 0)
    e = P["shots"][n + 1]["t0"] if n + 1 < len(P["shots"]) else P["end"]
    f = clip(s["src"], n).at(t + P["offset"][s["src"]]); h, w = f.shape[:2]
    k = smooth((t - s["t0"]) / (e - s["t0"])); mix = lambda a: np.interp(t, *zip(*s[a])) if isinstance(s[a][0], list) else s[a][0] + (s[a][1] - s[a][0]) * k
    d = t - BEATS[BEATS <= t + 1e-6]; z = mix("zoom") * (1 + .014 * np.exp(-d.min() / .11) if len(d) else 1)
    cw = w / z; sc = W / cw; x0 = np.clip(mix("cx") * w - cw / 2, 0, w - cw); y0 = mix("top") * h
    M = np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]], np.float32)
    im = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if y0 < 0:                                                    # picture pushed down: carry the ceiling on upwards as a soft mirror
        k = int(-y0 * sc) + 2; m = im[k:2 * k][::-1].copy(); im[:k] = BLUR(m, 14)[:k]; im[k - 24:k + 24] = BLUR(im[max(0, k - 60):k + 60], 9)[-84:-36] if k >= 60 else im[k - 24:k + 24]
    return im, (h - y0) * sc - 6, s


def lights(im, t, bottom, s):
    """Colour washes over the ceiling and the floor only; the band in between keeps its own colours."""
    g = np.interp(t, *P["glow"]); y1, y2 = s.get("ceiling", [440, 690]); f1, f2 = s.get("floor", [1560, 1730]); f2 = min(f2, bottom - 20); f1 = min(f1, f2 - 120)
    for a, b, lo in ((0, y2, None), (int(f1), H, 1)):
        y, x = YY[a:b], XX[a:b]; c = rainbow(x / W * .42 + y / H * .35 + t * .045); grey = (PAL[0] * .62 + 20) * (.8 + .35 * (x / W))[..., None]
        c = grey + (c - grey) * np.clip(g * 1.9, .15, 1); r = im[a:b]
        if lo is None:
            m = (1 - smooth((y - y1) / (y2 - y1)))[..., None] * (.18 + .5 * g); r[:] = r + (255 - (255 - r) * (255 - c * .8) / 255 - r) * m
        else:
            o = s.get("floor_op", .86); o = float(np.interp(t, *zip(*o))) if isinstance(o, list) else o; m = smooth((y - f1) / (f2 - f1))[..., None] * o; r[:] = r * (1 - m) + (c * .9) * m
    return im


# ---------- anime panels ----------
def panel(im, p, t):
    a, b = p["t0"], p["t1"]
    if not a <= t < b: return
    n = p["segs"]; u = t - a; k = 0
    while k < len(n) - 1 and u >= n[k][2]: u -= n[k][2]; k += 1
    src, st, dur, sp = n[k][:4]; ct = st + u * sp
    if p.get("hold") is not None: ct = min(ct, p["hold"])
    f = clip(src, id(p)).at(ct); x, y, w, h = p["crop"][k] if isinstance(p["crop"][0], list) else p["crop"]; f = f[y:y + h, x:x + w]
    bx, by, bw, bh = p["box"]; f = cv2.resize(f, (bw, bh), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); f = np.clip(f + .5 * (f - BLUR(f, 2.2)), 0, 255)
    if "colour" in p:                                             # black and white until the colour runs in from the left
        q = (t - p["colour"][0]) / (p["colour"][1] - p["colour"][0]); xs = np.arange(bw, dtype=np.float32) / bw; m = smooth((q * 1.35 - xs) / .35)[None, :, None]; g = f.mean(2, keepdims=True) * .92; f = g + (f - g) * m
    i, o = ease((t - a) / p.get("tin", .3)), ease((t - (b - p.get("tout", .16))) / p.get("tout", .16)) if p.get("tout", .16) else 0
    dx, dy = np.array(p.get("from", [0, -900])) * (1 - i) + np.array(p.get("to", [0, -900])) * o ** 2
    if "drift" in p: q = smooth((t - p["drift"][0]) / (p["drift"][1] - p["drift"][0])); dx += p["drift"][2] * (1 - q)
    if "snap" in p: dx += p["snap"][1] * (1 - back((t - p["snap"][0]) / .28) if t >= p["snap"][0] else 1)
    z = 1 + (p["grow"] - 1) * smooth((t - a) / (b - a)) if "grow" in p else 1
    R = cv2.getRotationMatrix2D((bw / 2, bh / 2), p.get("rot", 0), z); R[:, 2] += [bx + dx, by + dy]
    q = np.array(p.get("cut", [[0, 0], [1, 0], [1, 1], [0, 1]]), np.float32) * [bw, bh]; q = (np.c_[q, np.ones(4)] @ R.T)
    c = q.mean(0); e = p.get("edge", 11); d = q - c; out = c + d * (1 + e * 2 / np.abs(d).max(0) / 1.0 * .5)
    x0, y0 = np.floor(np.minimum(out.min(0) - 40, [W, H])).astype(int).clip(0); x1, y1 = np.ceil(out.max(0) + 40).astype(int); x1, y1 = min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    T = R.copy(); T[:, 2] -= [x0, y0]; sz = (int(x1 - x0), int(y1 - y0))
    pic = cv2.warpAffine(f, T, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def mask(v): m = np.zeros((sz[1], sz[0]), np.uint8); cv2.fillPoly(m, [np.round((v - [x0, y0]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32)[..., None] / 255
    mi, mo = mask(q), mask(out); r = im[y0:y1, x0:x1]; sh = BLUR(mo[..., 0], 14)[..., None]
    r[:] = r * (1 - .45 * sh); r[:] = r * (1 - mo) + 255 * mo; r[:] = r * (1 - mi) + pic * mi


# ---------- lyrics ----------
FONT = {}
def font(s):
    if s not in FONT: FONT[s] = ImageFont.truetype(P["font"], s)
    return FONT[s]


def glyph(s, size, stroke, thick=2):
    f = font(size); w = int(f.getlength(s)) + 2 * stroke + 24; h = int(size * 1.35) + 2 * stroke
    def m(k): L = Image.new("L", (w, h)); ImageDraw.Draw(L).text((w / 2, h / 2), s, 255, f, anchor="mm", stroke_width=k); return np.asarray(L).astype(np.float32) / 255
    a, b = m(thick), m(stroke); return a, b, BLUR(b, 8)


WORDS = []
def build():
    for L in P["lyrics"]:
        rows = {}
        for c in L["ja"]: rows.setdefault(c.get("row", 0), []).append(c)
        for r, cs in rows.items():
            size = L["size"][r] if isinstance(L["size"], list) else L["size"]; tot = sum(font(size).getlength(c["s"]) for c in cs)
            size = int(min(size, size * L.get("fit", 760) / tot)); f = font(size); tot = sum(f.getlength(c["s"]) for c in cs); x = L.get("x", W / 2) - tot / 2 + L.get("dx", [0, 0, 0])[r]
            for c in cs:
                units = [(ch, k) for k, ch in enumerate(c["s"])] if c.get("fx") in ("wave", "gather", "swell", "close", "mess") else [(c["s"], 0)]
                for ch, k in units:
                    w = f.getlength(ch); WORDS.append(dict(L=L, t=c["t"] + k * c.get("step", 0), t0=c["t"], k=k, n=len(units), x=x + w / 2, cx=L.get("x", W / 2), y=L["y"][r], g=glyph(ch, size, L.get("stroke", 12)), fx=c.get("fx"), size=size, te=c.get("te", L["t1"]))); x += w
        L["zhg"] = [glyph(s, int(min(46, 46 * 760 / font(46).getlength(s))), 7, 1) for s in L["zh"]]


def put(im, g, x, y, z, rot, al, colour, rim, shadow=.6):
    a, b, s = g; h, w = a.shape; R = cv2.getRotationMatrix2D((w / 2, h / 2), rot, z); r = int(np.ceil(np.hypot(w, h) / 2 * max(z, .01))) + 2
    x0, y0, x1, y1 = int(max(x - r, 0)), int(max(y - r, 0)), int(min(x + r, W)), int(min(y + r, H))
    if x1 <= x0 or y1 <= y0: return
    R[:, 2] += [x - w / 2 - x0, y - h / 2 - y0]; ws = lambda m: cv2.warpAffine(m, R, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)[..., None] * al
    q = im[y0:y1, x0:x1]; S = np.roll(ws(s), 6, 0) * shadow; q[:] = q * (1 - S) + np.array([38, 14, 24], np.float32) * S; B = ws(b); q[:] = q * (1 - B) + rim * B
    A = ws(a); c = colour(x0, x1, y0, y1) if callable(colour) else colour; q[:] = q * (1 - A) + c * A


def lyrics(im, t):
    for L in P["lyrics"]:
        if not L["t0"] <= t < L["t1"]: continue
        out = 1 - smooth((t - L["t1"] + .12) / .12); i = smooth((t - L["t0"]) / .2)
        for k, g in enumerate(L["zhg"]): put(im, g, L.get("x", W / 2), L["zy"] + k * 58, 1, 0, i * out, np.array([255, 255, 255], np.float32), np.array([64, 28, 44], np.float32), .5)
    for w in WORDS:
        L = w["L"]
        if not w["t"] - .02 <= t < L["t1"]: continue
        u = t - w["t"]; al = min(1, u / .07 + .3) * (1 - smooth((t - L["t1"] + .12) / .12)); z = .55 + .45 * back(u / .24); x, y, rot = w["x"], w["y"], 0; sat = 1; fx = w["fx"]; mid = (w["n"] - 1) / 2
        b = t - BEATS[BEATS <= t + 1e-6]; z *= 1 + .035 * np.exp(-b.min() / .1) if len(b) else 1
        if fx == "wave": y += 13 * np.sin(t * 5.2 - w["k"] * .8); rot = 6 * np.sin(t * 3.1 - w["k"] * .8)
        if fx == "gather": q = ease(u / .55); x += (w["k"] - mid) * 150 * (1 - q); y += (-1) ** w["k"] * 230 * (1 - q); rot = (1 - q) * 70 * (-1) ** w["k"]; z = .7 + .3 * q
        if fx == "swell": z *= 1 + .16 * smooth((t - w["t0"]) / 1.0); x += (w["k"] - mid) * w["size"] * .15 * smooth((t - w["t0"]) / 1.0)
        if fx == "close": x += (w["k"] - mid) * w["size"] * .42 * (1 - smooth((t - w["t0"] - .1) / 1.1))
        if fx == "mess": rot = (9, -12, 7, -8, 13, -6, 10)[w["k"] % 7] * (1 + .25 * np.sin(t * 4 + w["k"])); y += (-9, 11, -5, 12, -12, 6, -8)[w["k"] % 7]
        if fx == "ghost": al *= .5 + .12 * np.sin(t * 6)
        g0 = L.get("grey")
        def colour(x0, x1, y0, y1):
            yy, xx = YY[y0:y1, x0:x1], XX[y0:y1, x0:x1]; c = rainbow((xx / W * .5 + yy / H * .25) - t * .16)
            if g0: q = (t - g0[0]) / (g0[1] - g0[0]); m = smooth((q * 1.3 - xx / W) / .3)[..., None]; c = 150 + (c - 150) * m
            return c
        put(im, w["g"], x, y, z, rot, al, colour, np.array([255, 255, 255], np.float32))


# ---------- game-style level badge ----------
def badge(im, t):
    B = P["level"]
    w = [a for a in B["show"] if a[0] <= t < a[1]]
    if not w: return
    v = float(np.interp(t, B["t"], B["v"])); q = int(np.interp(v, [1, 999], [14, 300])); pop = back((t - w[0][0]) / .3)
    L = Image.new("L", (360, 130)); D = ImageDraw.Draw(L); D.rounded_rectangle((8, 8, 351, 121), 28, fill=255); a = np.asarray(L).astype(np.float32)[..., None] / 255
    im0 = Image.new("RGB", (360, 130), (36, 22, 58)); D = ImageDraw.Draw(im0); D.text((30, 52), "戀愛 Lv.", (255, 255, 255), font(38), anchor="lm"); D.text((330, 50), str(int(round(v))), (255, 255, 255), font(54), anchor="rm"); D.rounded_rectangle((30, 86, 330, 102), 8, fill=(84, 70, 120)); c = np.asarray(im0)[..., ::-1].astype(np.float32).copy()
    m = Image.new("L", (360, 130)); ImageDraw.Draw(m).rounded_rectangle((30, 86, 30 + q, 102), 8, fill=255); m = np.asarray(m).astype(np.float32)[..., None] / 255; c = c * (1 - m) + rainbow(np.tile(np.linspace(0, .5, 360, dtype=np.float32), (130, 1))) * m
    k = B["scale"]; sz = (int(360 * k), int(130 * k)); R = cv2.getRotationMatrix2D((180, 65), 0, pop) * k; c, a = (cv2.warpAffine(v, R, sz, flags=cv2.INTER_AREA) for v in (c, a[..., 0])); a = a[..., None] * .94
    X, Y0 = B["xy"]; r = im[Y0:Y0 + sz[1], X:X + sz[0]]; r[:] = r * (1 - a) + c * a


# ---------- title and end card ----------
TITLE = []
def title(im, t):
    T = P.get("title")
    if not T or not T["t0"] <= t < T["t1"]: return
    if not TITLE: TITLE.extend(glyph(s, z, k) for s, z, y, k in T["rows"])
    o = 1 - smooth((t - T["t1"] + .25) / .25)
    for n, (g, (s, z, y, k)) in enumerate(zip(TITLE, T["rows"])):    # big rainbow title, small white lines beneath
        if n: put(im, g, W / 2, y, 1, 0, o, np.array([255, 255, 255], np.float32), np.array([64, 28, 44], np.float32))
        else: put(im, g, W / 2, y + 4 * np.sin(t * 2.2), 1, 0, o, lambda x0, x1, y0, y1: rainbow(XX[y0:y1, x0:x1] / W * .5 - t * .1), np.array([255, 255, 255], np.float32))


CARD = {}
def endcard(im, t):
    E = P.get("card")
    if not E or t < E["t0"]: return im
    if not CARD:
        l = cv2.imread(E["logo"], cv2.IMREAD_UNCHANGED).astype(np.float32); CARD["logo"] = l
    u = t - E["t0"]; q = smooth(u / E["tin"]); z = 1 + .05 * u / 3; g = np.clip(XX / W * .4 + YY / H * .75 - .08, 0, 1)[..., None]
    bg = np.array([44, 22, 214], np.float32) * (1 - g) ** 1.2 + np.array([150, 14, 22], np.float32) * g ** 1.1 + np.array([120, 10, 110], np.float32) * (g * (1 - g)) * 2
    def cloud(k):
        m = np.zeros((H, W), np.uint8)
        for cx, cy, r in ((0, -270, 300), (-250, -150, 270), (250, -150, 270), (-320, 70, 250), (320, 70, 250), (-170, 250, 260), (170, 250, 260), (0, 0, 380)): cv2.circle(m, (int((W / 2 + cx * k) * 16), int((H / 2 - 20 + cy * k) * 16)), int(r * k * 16), 255, -1, cv2.LINE_AA, 4)
        return m.astype(np.float32)[..., None] / 255
    a = cloud(.02 + 3.4 * ease(u / (E["tin"] * .9))) if u < E["tin"] * .9 else 1.0          # a white cloud swells out of the live picture ...
    w = im * (1 - a) + 252 * a; s = smooth((u - E["tin"] * .75) / (E["tin"] * .7)); c = cloud(3.4 - 2.46 * ease((u - E["tin"] * .75) / (E["tin"] * .8)) if u > E["tin"] * .75 else 3.4) if u > E["tin"] * .6 else np.ones((H, W, 1), np.float32)
    if u > E["tin"] * .6: w = bg * (1 - c) + 252 * c if u > E["tin"] * .9 else w                # ... and settles as the card
    l = CARD["logo"]; lw = E.get("width", 800) * (.86 + .14 * ease((u - E["tin"] * .7) / .9)) * z; k = lw / l.shape[1]; M = np.float32([[k, 0, W / 2 - lw / 2 + 14], [0, k, H / 2 - 20 - l.shape[0] * k / 2]]); r = cv2.warpAffine(l, M, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
    al = np.clip(r[..., 3:] / 255, 0, 1) * s; return w * (1 - al) + r[..., :3] * al


def frame(t):
    im, bottom, s = live(t); lights(im, t, bottom, s)
    for f in P["flashes"]:
        if f <= t < f + .3: im += (255 - im) * (.75 * (1 - (t - f) / .3) ** 2)
    for p in P["panels"]: panel(im, p, t)
    lyrics(im, t); badge(im, t); title(im, t); im = endcard(im, t); return np.clip(im, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    cv2.setNumThreads(1); build(); arg = sys.argv[3:5]
    if arg and arg[0] == "--stills":
        for t in arg[1].split(","): 
            f = frame(float(t)).astype(np.float32)
            if len(sys.argv) > 5:
                for x0, y0, x1, y1 in ((0, 0, 65, H), (1015, 0, W, H), (0, 0, W, 210), (930, 1020, W, 1600), (0, 1600, W, H)): f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * .62 + np.array([0, 0, 255], np.float32) * .3
            cv2.imwrite(f"{OUT}_{float(t):05.2f}.png", f.astype(np.uint8))
        sys.exit()
    a, b = (float(v) for v in arg[1].split(",")) if arg else (0, P["end"]); i0, i1 = round(a * FPS), round(b * FPS)
    e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", P.get("preset", "medium"), "-crf", str(P.get("crf", 14)), "-maxrate", "25000k", "-bufsize", "50000k", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "2", OUT], stdin=subprocess.PIPE)
    for i in range(i0, i1): e.stdin.write(frame(i / FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
