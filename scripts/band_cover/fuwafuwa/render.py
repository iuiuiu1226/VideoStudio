"""ふわふわ時間 cover: the crowd and the band first, the anime band double-exposed over them, lyrics that float up.

usage: render.py show.json OUT.mp4 [--range a,b]      or      render.py show.json PREFIX --stills t1,t2,... [ig]
Times are seconds in the moving camera's video, which also supplies the sound.
"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
P = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]
BLUR = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
ease = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
WHITE = np.array([255, 255, 255], np.float32)
bgr = lambda h: np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32)


class Clip:
    """30 fps reader, cheap for forward reads, slow motion and held frames."""
    def __init__(s, path): s.c = cv2.VideoCapture(path); s.i = -1; s.f = None; s.n = int(s.c.get(7)); s.name = os.path.basename(path)[:-4]
    def at(s, t):
        k = int(np.clip(round(t * FPS), 0, s.n - 1))
        if k == s.i: return s.f
        if k < s.i or k > s.i + 45: s.c.set(1, k); s.i = k - 1
        while s.i < k:
            ok, f = s.c.read(); s.i += 1
            if ok: s.f = f
        q = f"{P['fix']}/{s.name}_{k}.png"                              # in-between picture for a repeated frame (smooth.py)
        if os.path.exists(q): s.f = cv2.imread(q)
        return s.f


OPEN = {}
def clip(src, tag):
    if (src, tag) not in OPEN: OPEN[(src, tag)] = Clip(P["sources"][src])
    return OPEN[(src, tag)]


# ---------- live picture ----------
def view(v, t, a, b, w, h, tag):
    """One camera cropped to w x h. zoom 1 = full width; cx, cy = centre of the crop (0-1); pairs move slowly from first to second value."""
    f = clip(v["src"], tag).at(v["start"] + (t - a) * v["speed"] if "start" in v else t + P["offset"][v["src"]]); fh, fw = f.shape[:2]; k = smooth((t - a) / (b - a)); mix = lambda n, d: (lambda q: np.interp(t, *zip(*q)) if isinstance(q, list) and isinstance(q[0], list) else q[0] + (q[1] - q[0]) * k if isinstance(q, list) else q)(v.get(n, d))
    z = mix("zoom", 1.0); cw = fw / z; sc = w / cw; ch = h / sc; x0 = np.clip(mix("cx", .5) * fw - cw / 2, 0, fw - cw); y0 = np.clip(mix("cy", .5) * fh - ch / 2, 0, max(fh - ch, 0))
    im = cv2.warpAffine(f, np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); im += P.get("sharpen", .35) * (im - BLUR(im, 2.0)); g = v.get("light")
    return np.clip(im, 0, 255) if not g else 255 * (np.clip(im, 0, 255) / 255) ** g                       # the stage camera is dark: lift it a little so faces in the crowd show


def shot(n, t, tag):
    S = P["shots"]; s = S[n]; e = S[n + 1]["t0"] if n + 1 < len(S) else P["card"]["t0"] + 1
    if "split" not in s: return view(s, t, s["t0"], e, W, H, (n, 0))
    y, f = s.get("y", 900), s.get("melt", 130); a, b = s["split"]; top = view(a, t, s["t0"], e, W, y + f, (n, 0)); low = view(b, t, s["t0"], e, W, H - y + f, (n, 1)); im = np.empty((H, W, 3), np.float32); im[:y - f] = top[:y - f]; im[y + f:] = low[2 * f:]
    k = smooth(np.arange(2 * f) / (2 * f))[:, None, None].astype(np.float32); im[y - f:y + f] = top[y - f:] * (1 - k) + low[:2 * f] * k; return im


def live(t):
    S = P["shots"]; n = max(i for i, s in enumerate(S) if s["t0"] <= t or i == 0); im = shot(n, t, 0); d = S[n].get("xf", P["dissolve"])
    if n and t < S[n]["t0"] + d: q = smooth((t - S[n]["t0"] + .5 / FPS) / d); im = shot(n - 1, t, 0) * (1 - q) + im * q
    return im


# ---------- anime double exposure ----------
MASK = {}
def over(im, p, t):
    """Anime laid over the live picture. box = [top, height], feather = [top, bottom], segs = [clip, start, length, fx, fy, zoom, speed]; fx may be a pair for a slow pan."""
    if not p["t0"] <= t < p["t1"]: return
    y, h = p["box"]; key = (h, *p["feather"])
    if key not in MASK: a, b = p["feather"]; r = np.arange(h, dtype=np.float32); MASK[key] = (smooth(r / max(a, 1)) * smooth((h - 1 - r) / max(b, 1)))[:, None, None].astype(np.float32)
    u = t - p["t0"]; k = 0; n = p["segs"]
    while k < len(n) - 1 and u >= n[k][2]: u -= n[k][2]; k += 1
    src, st, du, fx, fy, zo = n[k][:6]; sp = n[k][6] if len(n[k]) > 6 else 1; c = clip(src, (id(p), k)); q = st + min(u, du) * sp; f = c.at(q)
    if sp != 1: g = int(q * FPS + 1e-6); w = q * FPS - g; f = cv2.addWeighted(c.at(g / FPS), 1 - w, c.at((g + 1) / FPS), w, 0)      # slowed clips mix neighbouring frames instead of repeating them
    fh, fw = f.shape[:2]; z = max(W / fw, h / fh) * zo; cw, ch = W / z, h / z; fx = fx[0] + (fx[1] - fx[0]) * u / du if isinstance(fx, list) else fx
    x0, y0 = np.clip(fx * fw - cw / 2, 0, fw - cw), np.clip(fy * fh - ch / 2, 0, fh - ch); pic = cv2.warpAffine(f, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); pic += .5 * (pic - BLUR(pic, 2.4)); np.clip(pic, 0, 255, pic)
    op = float(np.interp(t, *zip(*p["op"]))) if isinstance(p["op"], list) else p["op"]; al = MASK[key] * (op * smooth((t - p["t0"]) / p["fin"]) * (1 - smooth((t - p["t1"] + p["fout"]) / max(p["fout"], 1e-3))))
    q = im[y:y + h]; q[:] = q * (1 - al) + pic * al


def paste(im, spr, x, y, k=1.0, al=1.0):
    h, w = spr.shape[:2]; x0, y0, x1, y1 = int(max(np.floor(x), 0)), int(max(np.floor(y), 0)), int(min(np.ceil(x + w * k), W)), int(min(np.ceil(y + h * k), H))
    if x1 <= x0 or y1 <= y0 or al <= 0: return
    s = cv2.warpAffine(spr, np.float32([[k, 0, x - x0], [0, k, y - y0]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); a = s[..., 3:] * al; r = im[y0:y1, x0:x1]; r[:] = r * (1 - a) + s[..., :3] * a


# ---------- lyrics ----------
FONT = {}
def font(s):
    if s not in FONT: FONT[s] = ImageFont.truetype(P["font"], s)
    return FONT[s]


def glyph(s, size, stroke, thick=2):
    f = font(size); w = int(f.getlength(s)) + 2 * stroke + 24; h = int(size * 1.35) + 2 * stroke
    def m(k): L = Image.new("L", (w, h)); ImageDraw.Draw(L).text((w / 2, h / 2), s, 255, f, anchor="mm", stroke_width=k); return np.asarray(L).astype(np.float32) / 255
    a, b = m(thick), m(stroke); return a, b, BLUR(b, 8)


def put(im, g, x, y, z, rot, al, colour, rim, shadow=.5):
    a, b, s = g; h, w = a.shape; R = cv2.getRotationMatrix2D((w / 2, h / 2), rot, z); r = int(np.ceil(np.hypot(w, h) / 2 * max(z, .01))) + 2
    x0, y0, x1, y1 = int(max(x - r, 0)), int(max(y - r, 0)), int(min(x + r, W)), int(min(y + r, H))
    if x1 <= x0 or y1 <= y0 or al <= 0: return
    R[:, 2] += [x - w / 2 - x0, y - h / 2 - y0]; ws = lambda m: cv2.warpAffine(m, R, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)[..., None] * al
    q = im[y0:y1, x0:x1]; S = np.roll(ws(s), 5, 0) * shadow; q[:] = q * (1 - S) + np.array([74, 26, 64], np.float32) * S; B = ws(b); q[:] = q * (1 - B) + rim * B; A = ws(a); q[:] = q * (1 - A) + colour * A


WORDS = []
PLUM = bgr("7A3270")
def build():
    for L in P["lyrics"]:
        rows = {}
        for c in L["ja"]: rows.setdefault(c[2] if len(c) > 2 else 0, []).append(c)
        for r, cs in rows.items():
            size = L["size"][r]; tot = sum(font(size).getlength(c[0]) for c in cs); size = int(min(size, size * 760 / tot)); f = font(size); x = W / 2 - sum(f.getlength(c[0]) for c in cs) / 2
            for c in cs:
                w = f.getlength(c[0]); WORDS.append(dict(L=L, t=c[1] - P["lead"], x=x + w / 2, y=L["y"][r], g=glyph(c[0], size, 12), k=len(WORDS))); x += w
        L["g"] = glyph(L["zh"], int(min(46, 46 * 760 / font(46).getlength(L["zh"]))), 7, 1); L["col"] = bgr(L["colour"])


def lyrics(im, t):
    for L in P["lyrics"]:
        if L["t0"] <= t < L["t1"]: put(im, L["g"], W / 2, L["zy"], 1, 0, smooth((t - L["t0"]) / .2) * (1 - smooth((t - L["t1"] + .14) / .14)), WHITE, PLUM, .4)
    for w in WORDS:
        L = w["L"]; u = t - w["t"]
        if u < 0 or t >= L["t1"]: continue
        put(im, w["g"], w["x"], w["y"] + 26 * (1 - ease(u / .42)) + 3.5 * np.sin(t * 1.9 + w["k"]) * smooth(u / .6), 1, 0, smooth(u / .16) * (1 - smooth((t - L["t1"] + .14) / .14)), L["col"], WHITE)


TITLE = {}
def title(im, t):
    T = P["title"]
    if not t < T["t1"]: return
    if not TITLE: TITLE["g"] = [glyph(c, T["size"], 15, 3) for c in T["text"]]; TITLE["r"] = glyph(T["ruby"], 40, 8, 1); TITLE["z"] = glyph(T["zh"], 50, 8, 1); TITLE["c"] = glyph(T["by"], 36, 7, 1)
    o = 1 - smooth((t - T["t1"] + .3) / .3)
    for i, g in enumerate(TITLE["g"]):
        hop = sum(np.sin(np.pi * np.clip((t - p - T["step"][i]) / .55, 0, 1)) for p in T["pass"]); u = t - T["pass"][0] - T["step"][i] + .12; put(im, g, T["x"][i], T["y"] + T["dy"][i] - 34 * hop + 40 * (1 - ease(u / .4)) + 4 * np.sin(t * 1.7 - i * .8), 1, T["rot"][i] + 2.2 * np.sin(t * 1.3 - i), smooth(u / .16) * o, bgr(T["colours"][i]), WHITE)
    u = t - T["pass"][0]; put(im, TITLE["r"], (T["x"][4] + T["x"][5]) / 2, T["y"] - 112, 1, 0, smooth((u - T["step"][4]) / .3) * o, bgr("C86EBE"), WHITE, .4); put(im, TITLE["z"], W / 2, T["y"] + 132, 1, 0, smooth(u / .4) * o, WHITE, PLUM, .4); put(im, TITLE["c"], W / 2, T["y"] + 202, 1, 0, smooth(u / .4) * o, WHITE, PLUM, .4)


# ---------- end card ----------
CARD = {}
def card(im, t):
    E = P["card"]
    if t < E["t0"]: return im
    if not CARD:
        b = np.full((H, W, 3), E["bg"], np.float32); z = np.zeros((H, W), np.float32); q = 210
        for j in range(17):
            for x in range(0, W + q, q): cv2.circle(z, (int(x + (q / 2 if j % 2 else 0)), int(j * q * .62) + 20), 33, 1., -1, cv2.LINE_AA)
        CARD["b"] = b * (1 - z[..., None]) + np.array(E["dot"], np.float32) * z[..., None]; CARD["l"] = cv2.imread(E["logo"], cv2.IMREAD_UNCHANGED).astype(np.float32)
    u = t - E["t0"]; q = smooth(u / E["fade"]); im = im * (1 - q) + CARD["b"] * q; l = CARD["l"]; k = E["width"] / l.shape[1] * (.9 + .1 * ease((u - .2) / .8)); s = np.dstack([l[..., :3], l[..., 3] / 255]); paste(im, s, W / 2 - l.shape[1] * k / 2, H / 2 - 30 - l.shape[0] * k / 2, k, smooth((u - .2) / .4)); return im


def frame(t):
    im = live(t)
    for p in P["overs"]: over(im, p, t)
    lyrics(im, t); title(im, t); return np.clip(card(im, t), 0, 255).astype(np.uint8)


if __name__ == "__main__":
    cv2.setNumThreads(1); build(); arg = sys.argv[3:5]
    if arg and arg[0] == "--stills":
        for t in arg[1].split(","):
            f = frame(float(t)).astype(np.float32)
            if len(sys.argv) > 5:                                   # shade what Instagram covers
                for x0, y0, x1, y1 in ((0, 0, 65, H), (1015, 0, W, H), (0, 0, W, 210), (930, 1020, W, 1600), (0, 1600, W, H)): f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * .62 + np.array([0, 0, 255], np.float32) * .3
            cv2.imwrite(f"{OUT}_{float(t):06.2f}.png", f.astype(np.uint8))
        sys.exit()
    a, b = (float(v) for v in arg[1].split(",")) if arg else (0, P["end"]); i0, i1 = round(a * FPS), round(b * FPS)
    e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", P.get("preset", "medium"), "-crf", str(P.get("crf", 14)), "-maxrate", "25000k", "-bufsize", "50000k", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "2", OUT], stdin=subprocess.PIPE)
    for i in range(i0, i1): e.stdin.write(frame(i / FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
