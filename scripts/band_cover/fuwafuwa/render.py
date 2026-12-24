"""ふわふわ時間 cover: the crowd and the band first, a few clouds with anime inside, lyrics that float up.

usage: render.py show.json OUT.mp4 [--range a,b]      or      render.py show.json PREFIX --stills t1,t2,... [ig]
Times are seconds in the moving camera's video, which also supplies the sound.
"""
import json, subprocess, sys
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
    def __init__(s, path): s.c = cv2.VideoCapture(path); s.i = -1; s.f = None; s.n = int(s.c.get(7))
    def at(s, t):
        k = int(np.clip(round(t * FPS), 0, s.n - 1))
        if k == s.i: return s.f
        if k < s.i or k > s.i + 45: s.c.set(1, k); s.i = k - 1
        while s.i < k:
            ok, f = s.c.read(); s.i += 1
            if ok: s.f = f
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
    im = cv2.warpAffine(f, np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); im += .35 * (im - BLUR(im, 2.0)); g = v.get("light")
    return np.clip(im, 0, 255) if not g else 255 * (np.clip(im, 0, 255) / 255) ** g                       # the stage camera is dark: lift it a little so faces in the crowd show


EDGE = {}
def scallop(y, t):                                                 # soft cloud line between the two halves of a split picture
    if "m" not in EDGE:
        m = np.zeros((200, W + 400), np.float32); r = np.random.default_rng(3)
        for x in range(0, W + 400, 46): cv2.circle(m, (x, 100 + int(r.uniform(-20, 20))), int(r.uniform(34, 62)), 1., -1, cv2.LINE_AA)
        EDGE["m"] = BLUR(m, 1.5); EDGE["s"] = BLUR(m, 14)
    x = int(200 + 60 * np.sin(t * .35)); return EDGE["m"][:, x:x + W, None], EDGE["s"][:, x:x + W, None]


def live(t):
    S = P["shots"]; n = max(i for i, s in enumerate(S) if s["t0"] <= t or i == 0); s = S[n]; e = S[n + 1]["t0"] if n + 1 < len(S) else P["card"]["t0"] + 1
    if "split" in s:
        y = s.get("y", 900); o = ease((t - s["t0"]) / .35); im = np.empty((H, W, 3), np.float32); a, b = s["split"]; im[:y] = view(a, t, s["t0"], e, W, y, (n, 0)); im[y:] = view(b, t, s["t0"], e, W, H - y, (n, 1))
        m, sh = scallop(y, t); r = im[y - 100:y + 100]; r[:] = r * (1 - .4 * sh * o); r[:] = r * (1 - m * o) + np.array([252, 244, 250], np.float32) * m * o
    else: im = view(s, t, s["t0"], e, W, H, (n, 0))
    d = s.get("xf", 0)
    if d and n and t < s["t0"] + d: p = S[n - 1]; q = smooth((t - s["t0"]) / d); im = view(p, t, p["t0"], s["t0"], W, H, (n - 1, 9)) * (1 - q) + im * q
    return im


# ---------- clouds ----------
def puffs(w, h, ps, tint, soft=3):
    m = np.zeros((h, w), np.float32); q = np.zeros((h, w), np.float32)
    for x, y, r in ps: cv2.circle(m, (int(x * 16), int(y * 16)), int(r * 16), 1., -1, cv2.LINE_AA, 4)
    for x, y, r in ps: cv2.circle(q, (int((x - r * .12) * 16), int((y - r * .16) * 16)), int(r * .86 * 16), 1., -1, cv2.LINE_AA, 4)
    m = BLUR(m, soft); q = BLUR(q, max(3, min(26, np.median([p[2] for p in ps]) * .24)))[..., None]; return np.dstack([bgr(tint) * (1 - q) + 255 * q, m]).astype(np.float32)


PINK, CREAM = "F0D8FA", "DCE6FC"
SMALL = [puffs(300, 190, [(76, 112, 48), (142, 84, 62), (212, 110, 46), (164, 122, 46)], c) for c in (PINK, CREAM)]
def bankset():
    g = np.random.default_rng(5); w = W + 500; out = []
    for dy, r, c in ((0, (84, 128), PINK), (150, (100, 150), CREAM)): out.append(puffs(w, 760, [(x, 170 + dy + g.uniform(-26, 26), g.uniform(*r)) for x in range(-60, w + 60, 100)] + [(x, 330 + dy + k * 150, 190) for k in range(4) for x in range(0, w + 120, 140)], c))
    a, b = out; m = b[..., 3:]; sh = BLUR(b[..., 3], 20)[..., None] * .22; c = a[..., :3] * (1 - sh) + np.array([190, 130, 175], np.float32) * sh; al = np.maximum(a[..., 3:], m); return np.dstack([c * (1 - m) + b[..., :3] * m, al])
BANK = []


def paste(im, spr, x, y, k=1.0, al=1.0):
    h, w = spr.shape[:2]; x0, y0, x1, y1 = int(max(np.floor(x), 0)), int(max(np.floor(y), 0)), int(min(np.ceil(x + w * k), W)), int(min(np.ceil(y + h * k), H))
    if x1 <= x0 or y1 <= y0 or al <= 0: return
    s = cv2.warpAffine(spr, np.float32([[k, 0, x - x0], [0, k, y - y0]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); a = s[..., 3:] * al; r = im[y0:y1, x0:x1]; r[:] = r * (1 - a) + s[..., :3] * a


def bank(im, t):
    y = float(np.interp(t, *zip(*P["bank"])))
    if y >= H: return
    if not BANK: BANK.append(bankset())
    x = -220 + 70 * np.sin(t * .22); paste(im, BANK[0], x, y - 60); y2 = int(y + 690)
    if y2 < H: im[y2:] = 252


def smalls(im, t):
    for c in P["clouds"]:
        if not c["t0"] <= t < c["t1"]: continue
        a = smooth((t - c["t0"]) / .6) * (1 - smooth((t - c["t1"] + .5) / .5)); paste(im, SMALL[c.get("kind", 0)], c["x"] + c.get("vx", 9) * (t - c["t0"]) - 150 * c["s"], c["y"] + 7 * np.sin(t * 1.1 + c["x"]) - 95 * c["s"], c["s"], a * .95)


SHAPE = [(-245, -8, 118), (-125, -88, 126), (15, -104, 126), (145, -74, 126), (245, 2, 114), (145, 70, 110), (-5, 86, 110), (-145, 74, 110), (0, 0, 150)]
RING = {}
def bubble(im, p, t):
    """Anime inside a cloud. at = centre, s = size; the cloud swells in softly and floats a few pixels."""
    a, b = p["t0"], p["t1"]
    if not a <= t < b: return
    s = p["s"]; w, h = int(840 * s), int(540 * s); key = (w, h)
    if key not in RING:
        q = [(w / 2 + x * s, h / 2 + 12 * s + y * s, r * s) for x, y, r in SHAPE]; R = puffs(w, h, [(x, y, r + 19 * s) for x, y, r in q], PINK, 2); m = np.zeros((h, w), np.float32)
        for x, y, r in q: cv2.circle(m, (int(x * 16), int(y * 16)), int((r - 5 * s) * 16), 1., -1, cv2.LINE_AA, 4)
        RING[key] = (R, BLUR(m, 1.1)[..., None], np.dstack([np.full((h, w, 3), (96, 40, 84), np.float32), BLUR(R[..., 3], 15)]))
    R, m, sh = RING[key]; u = t - a; k = 0; n = p["segs"]
    while k < len(n) - 1 and u >= n[k][2]: u -= n[k][2]; k += 1
    src, st, _, sp = n[k][:4]; fx = n[k][4] if len(n[k]) > 4 else .5; ct = st + u * sp; ct = min(ct, n[k][5]) if len(n[k]) > 5 else ct; f = clip(src, (id(p), k)).at(ct); fh, fw = f.shape[:2]; iw, ih = int(730 * s), int(462 * s); z = max(iw / fw, ih / fh) * p.get("fill", 1.0)
    cw, ch = iw / z, ih / z; x0 = np.clip(fx * fw - cw / 2, 0, fw - cw); y0 = np.clip(p.get("fy", .5) * fh - ch / 2, 0, fh - ch); pic = cv2.warpAffine(cv2.GaussianBlur(f, (0, 0), .45 / z) if z < .8 else f, np.float32([[z, 0, -x0 * z + (w - iw) / 2], [0, z, -y0 * z + (h - ih) / 2 - 4 * s]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    c = R[..., :3] * (1 - m) + pic * m; i, o = ease((t - a) / .45), smooth((t - b + .3) / .3); al = smooth((t - a) / .25) * (1 - o); k = .86 + .14 * i; x, y = p["at"]; y += 5 * np.sin(t * 1.5) + 24 * (1 - i) - 16 * o; x, y = x - w * k / 2, y - h * k / 2
    paste(im, sh, x + 4, y + 12, k, al * .35); paste(im, np.dstack([c, R[..., 3]]), x, y, k, al)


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
    u = t - E["t0"]; im = im * (1 - smooth(u / .35)) + CARD["b"] * smooth(u / .35); l = CARD["l"]; k = E["width"] / l.shape[1] * (.86 + .14 * ease((u - .12) / .55)); s = np.dstack([l[..., :3], l[..., 3] / 255]); paste(im, s, W / 2 - l.shape[1] * k / 2, H / 2 - 30 - l.shape[0] * k / 2, k, smooth((u - .12) / .3)); return im


def frame(t):
    im = live(t); smalls(im, t)
    for p in P["bubbles"]: 
        if not p.get("front"): bubble(im, p, t)
    bank(im, t)
    for p in P["bubbles"]:
        if p.get("front"): bubble(im, p, t)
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
