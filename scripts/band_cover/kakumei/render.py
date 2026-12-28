"""Cut the live film of 革命道中 (Aina The End, second opening of DAN DA DAN) together with the song's official lyric film, whose big characters stand behind the drawn figures.

The official film runs in time with the band. It comes in three ways: over the whole picture where the camera whips round to the audience (it is pushed in and out the way the camera turns),
as a panel on top while the band goes on below it, or as a page of panels, one more on each beat. Where the band play to one another nothing is laid over them.
SCALE=2 in the environment draws 2160x3840 (every length in the plan stays in pixels of 1080x1920); FONT_DIR: folder of the fonts named in words.py.
usage: render.py plan.json OUT.mp4 [--range a,b | --stills t1,t2,...]      sound: render.py plan.json OUT.wav --sound
plan.json: clips  {name: [film, people film of matte.py or null, film time that belongs to 0:00, first picture of the people film]}   30 fps; film may be [file, number of its first picture] when only a stretch of it was prepared
           shots  [[out time, clip, {zoom, cx, cy, smear}], ...]    numbers, or [[out time, value], ...] for a move
           drawn  [{at, to, play: [[out time, film, second of it, middle fx of the 9:16 window], ...] (each until the next), full: 1 whole picture, 0 panel, or [[time, 0-1], ...],
                    come, go: "right" "left" (pushed that way) "top" "cut", slant (px), down: px the band moves down below the panel}, ...]
           page   [{at, to, come, go, cells: [{at, play, box: [top, bottom], slant: [top, bottom], from: "left"/"right", hold: when it stops}, ...]}, ...]
           words, style, jp, zh  see words.py       kin  see kinetic.py       say  [[from, to, Chinese, English(, sucked up from)], ...]   spoken, not sung       dim  [[from, to, strength], ...]   a darker stage, not darker people
           ghosts  see ghosts.py: figures of the anime in the room, behind the people
           stage   [from, to, x0, y0, x1, y1]: here the mask takes a piece of the stage for a person (parts of the film's width and height)
           logo   {file.png (alpha), at, y, width, alone, dark}: rises behind the people, then stays alone (with "space": in space, see space.py)       wav, sound_to, end, fade_out, black (s of the fade to black)
"""
import cv2, json, numpy as np, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import words, ghosts, space, kinetic
from words import W, H, K, ease

P = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else ""; FPS = 30; END = P["end"]; words.STYLE.update(P["style"])
TOP, LOW, RED, TEAL = 84, 672, np.float32([43, 0, 228]), np.float32([192, 255, 47]); XX, YY = np.arange(W, dtype=np.float32)[None] - W / 2, np.arange(H, dtype=np.float32)[:, None]; IN, GO = .2, .17


class Clip:
    def __init__(s, path): path, s.o = (path, 0) if isinstance(path, str) else path; s.c = cv2.VideoCapture(path); s.n = int(s.c.get(7)); s.i = -1; s.f = None; assert s.n, path
    def at(s, k):
        k = min(max(k - s.o, 0), s.n - 1)
        if k < s.i or k > s.i + 40: s.c.set(1, k); s.i = k - 1
        while s.i < k: s.f = s.c.read()[1]; s.i += 1
        return s.f


CL = {}; clip = lambda path, who="": CL.setdefault((str(path), who), None) or CL.__setitem__((str(path), who), Clip(path)) or CL[str(path), who]


def val(v, t):
    if not isinstance(v, list): return v
    T, V = zip(*v); i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); u = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1); return V[i] + (V[i + 1] - V[i]) * u * u * (3 - 2 * u)


def window(shape, z, x, y, w=W, h=H):
    fh, fw = shape[:2]; s = max(w / fw, h / fh) * z; return np.float64([[s, 0, -np.clip(x * fw - w / s / 2, 0, fw - w / s) * s], [0, s, -np.clip(y * fh - h / s / 2, 0, fh - h / s) * s]])


def cut(f, M, w=W, h=H):
    s = M[0, 0]; f = cv2.GaussianBlur(f, (0, 0), .32 / s) if s < .7 else f; return cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


shot = lambda t: P["shots"][[i for i, s in enumerate(P["shots"]) if s[0] <= t + 1e-6][-1]]


def view(t):
    """(size of the film, matrix) of the shot at time t: film part -> picture."""
    _, name, o = shot(t); c = clip(P["clips"][name][0]); sh = (int(c.c.get(4)), int(c.c.get(3))); return sh, window(sh, val(o.get("zoom", 1), t), val(o.get("cx", .5), t), val(o.get("cy", .5), t))


def lens(t):
    """The matrices the lens goes through while the picture is exposed (half its time): one, or several while a shot with "smear" zooms, which gives the look of a real fast zoom."""
    _, name, o = shot(t); sh, M = view(t); u = t - .5 / FPS
    if not o.get("smear"): return [M]
    Z = window(sh, val(o.get("zoom", 1), u), val(o.get("cx", .5), u), val(o.get("cy", .5), u)); return [M] if abs(M[0, 0] / Z[0, 0] - 1) < .002 else [Z + (M - Z) * k for k in np.linspace(0, 1, 9)]


def drawn(play, t, who, y0, y1, full):
    """The drawn picture of time t, wide enough for the rows y0 to y1 of the picture."""
    i = [i for i, p in enumerate(play) if p[0] <= t + 1e-6 or i == 0][-1]; at, film, sec, fx = play[i]; f = clip(film, who).at(round((sec + max(t - at, 0)) * FPS)); a, b = round(y0 * K), round(y1 * K)
    return cut(f, window(f.shape, 1, .5 + (fx - .5) * full, .5, W, b - a), W, b - a).astype(np.float32), a, b


def whip(T, px):
    """The blur of a fast turn sideways."""
    n = int(abs(px)) // 2 * 2 + 1; return T if n < 5 else cv2.blur(T, (n, 1), borderType=cv2.BORDER_REPLICATE)


def slope(edge, slant): return YY - (edge * K + slant * K * XX / (W / 2))


def lines(T, d, a=1.):
    """Below an edge: a black gutter with a red and a green streak in it, like the ones in the opening."""
    for lo, hi, col in ((-1, 34, None), (9, 18, RED), (20, 27, TEAL)):
        m = (np.clip(d - lo * K + .5, 0, 1) * np.clip(hi * K - d + .5, 0, 1) * a)[..., None]; T *= 1 - m
        if col is not None: T += col * m


def moves(p, t):
    """(how far in, how far out) 0 to 1, fast first and slow last on the way in, the other way round on the way out."""
    a = 1 if p.get("come") == "cut" else 1 - (1 - np.clip((t - p["at"] + 1 / FPS) / IN, 0, 1)) ** 3; b = 0 if p.get("go") == "cut" else np.clip((t - p["to"] + GO) / GO, 0, 1) ** 2; return float(a), float(b)


def side(p, a, b):
    """Sideways place of the drawn picture: 0 there, +-1 gone."""
    x = 0
    if p.get("come") in ("left", "right"): x = (1 - a) * (1 if p["come"] == "left" else -1)          # "left": it is pushed towards the left, so it comes from the right
    if p.get("go") in ("left", "right") and b: x = b * (-1 if p["go"] == "left" else 1)
    return x


def lay(T, t):
    for p in P.get("drawn", []) + P.get("page", []):
        if not p["at"] - 1e-6 <= t < p["to"] - 1e-6: continue
        a, b = moves(p, t); x = side(p, a, b)
        if "cells" in p:
            G = T.copy()
            for n, c in enumerate(p["cells"]):
                if t < c["at"] - 1e-6: continue
                y0, y1 = c["box"]; s0, s1 = c["slant"]; f, i, j = drawn(c["play"], min(t, c.get("hold", 1e9) - 1 / FPS), f"{p['at']}/{n}", max(y0 - abs(s0), 0), min(y1 + abs(s1), 1920), c.get("full", 0)); e = np.exp(-(t - c["at"]) * FPS / 1.5) * (0 if n == 0 and p.get("come") in ("left", "right") else 1); sx = (1 if c.get("from") == "right" else -1) * e * W; f = cv2.warpAffine(f, np.float32([[1, 0, sx], [0, 1, 0]]), (W, j - i), borderMode=cv2.BORDER_CONSTANT); on = np.roll(np.ones(W, np.float32), 0) * ((np.arange(W) >= sx) if sx > 0 else (np.arange(W) < W + sx)); m = np.clip(slope(y0, s0)[i:j] + .5, 0, 1) * np.clip(-slope(y1, s1)[i:j] + .5, 0, 1) * on; r = G[i:j]; r += (whip(f, sx * .1) - r) * m[..., None]
                if y1 < 1900: lines(G, slope(y1, s1))
        else:
            q = val(p.get("full", 1), t); y0, y1 = TOP * (1 - q), LOW + (1920 - LOW) * q; sl = p.get("slant", 26) * (1 - q); off = 0
            if p.get("come") == "top": off -= (1 - a) * (y1 + 90)
            if p.get("go") == "top": off -= b * (y1 + 90)
            top, low = max(y0 - 8, 0), min(y1 + abs(sl) + 2, 1920); f, i, j = drawn(p["play"], t, f"{p['at']}", top, low, q); G = T.copy(); s = round(off * K); G[:max(j + s, 0)] = 0; k0, k1 = max(i + s, 0), max(j + s, 0)
            if k1 > k0: G[k0:k1] = f[k0 - i - s:]
            d = slope(y1 + off, sl); m = np.clip(d + .5, 0, 1)[..., None]; G += (T - G) * m
            if q < .985: lines(G, d)
        if x: n = round(x * W); M = np.zeros_like(T); (M.__setitem__((slice(None), slice(n, None)), G[:, :W - n]), M.__setitem__((slice(None), slice(0, n)), T[:, W - n:])) if n > 0 else (M.__setitem__((slice(None), slice(0, W + n)), G[:, -n:]), M.__setitem__((slice(None), slice(W + n, None)), T[:, :-n])); a2, b2 = moves(p, t - 1 / FPS); G = whip(M, (x - side(p, a2, b2)) * W * .55)
        T[:] = G


def down(t):
    """How far the band stands lower because a panel is above it."""
    y = 0
    for p in P.get("drawn", []):
        if p["at"] - 1e-6 <= t < p["to"] - 1e-6 and p.get("down"): a, b = moves(p, t); y = p["down"] * (a if p.get("come") == "top" else 1) * (1 - b if p.get("go") == "top" else 1) * (1 - val(p.get("full", 1), t) if p.get("come") != "top" else 1)
    return y


def logo(T, o, t):
    """The anime's title rises behind the people; then they and the room go dark and it stays alone."""
    im = CL.setdefault("logo", None)
    if im is None: g = cv2.imread(o["file"], -1).astype(np.float32); s = o["width"] * K / g.shape[1]; g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); g[..., :3] *= g[..., 3:] / 255; g[..., 3] /= 255; im = CL["logo"] = np.clip(cv2.copyMakeBorder(g, 80, 80, 80, 80, cv2.BORDER_CONSTANT), 0, 255)
    u = t - o["at"]; up = 1 - ease(u / o.get("rise", .5)) if o.get("rise", .5) else 0; room = 1 - ease((t - o["alone"]) / o.get("dark", .8)); return im, W / 2, (o["y"] + 620 * up * up) * K, 1 + .012 * u, room


def picture(t):
    _, name, o = shot(t); film, people, base, first = (P["clips"][name] + [0])[:4]; n = round((t + base) * FPS); sh, M = view(t); M = M.copy(); y = np.float64([[0, 0, 0], [0, 0, down(t) * K]]); M += y; Z = [m + y for m in lens(t)]; f = clip(film).at(n); f = sum(cut(f, m).astype(np.float32) for m in Z) / len(Z); W_ = list(words.items([i for i in P["words"] if i["at"] - 1e-6 <= t < i["to"] - 1e-6], t, None)) + list(kinetic.items(P.get("kin", []), t)); back = [w for w in W_ if w[0] == "back"]; dim = 1.
    for a, b, s in P.get("dim", []):
        if a <= t < b: dim *= 1 - s * ease((t - a) / .2) * ease((b - t) / .25)
    L = P.get("logo"); big = L and t >= L["at"] - 1e-6; T = f
    near = any(g["at"] - 1e-6 <= t < g["to"] - 1e-6 for g in P.get("ghosts", []))
    if people and (back or dim < 1 or big or near):
        m = clip(people).at(n - first)[..., 0].copy(); q = sh[1] / m.shape[1]
        for at, to, x0, y0, x1, y1 in P.get("stage", []):
            if at - 1e-6 <= t < to - 1e-6: h_, w_ = m.shape; m[round(y0 * h_):round(y1 * h_), round(x0 * w_):round(x1 * w_)] = 0
        m = sum(cv2.warpAffine(m, z * [q, q, 1], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) for z in Z) / len(Z); m = np.clip((np.clip((m - 16) / 219, 0, 1) - .12) / .72, 0, 1)[..., None]; T = f * dim
        if big: g, x, y, s, room = logo(T, L, t); T *= room ** .5; "space" in L and space.lay(T, L["space"], t - L["at"], K); words.put(T, g, x, y, s); T = T + (f * room - T) * (m * room)
        else:
            ghosts.lay(T, P, t, n, M * [sh[1] / 1440, sh[1] / 1440, 1], K)          # the camera's movement was measured on a film 1440 wide
            for w in back: words.put(T, *w[1:])
            T += (f - T) * m
    elif not people:                                   # no mask of the people for this film: the words lie on the picture, still under the anime panels
        for w in back: words.put(T, *w[1:])
    lay(T, t)
    for w in W_:
        if w[0] != "back": words.put(T, *w[1:])
    words.zh(T, P.get("jp", []), t, *P.get("jp_at", [1386, 58, "jp"])); words.zh(T, P["zh"], t, *P.get("zh_at", [1468, 46, "zh"])); say = [(*s, None)[:5] for s in P.get("say", [])]; words.lifted(T, [[a, b, z, up] for a, b, z, _, up in say], t, 1386, 58, P.get("say_style", "zh")); words.lifted(T, [[a, b, e, up] for a, b, _, e, up in say], t, 1466, 44, P.get("say_style", "zh")); ghosts.swallow(T, P.get("swallow"), t, K); d = P.get("black", 0)
    if t >= END - d: T *= ease((END - 1 / FPS - t) / d)
    return np.clip(T + .5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    if MODE == "--sound":
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", P["wav"], "-af", f"atrim=0:{P['sound_to']},afade=t=in:d=0.02,afade=t=out:st={P['sound_to'] - P['fade_out']}:d={P['fade_out']}:curve=qsin,apad=whole_dur={END}", "-c:a", "pcm_s16le", OUT], check=True); sys.exit()
    if MODE == "--stills":
        for t in map(float, sys.argv[4].split(",")): cv2.imwrite(f"{OUT}_{t:06.2f}.png", picture(t))
        sys.exit()
    a, b = map(float, sys.argv[4].split(",")) if MODE == "--range" else (0, END); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", P.get("preset", "medium"), "-crf", os.environ.get("CRF", "17"), "-threads", "2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", OUT], stdin=subprocess.PIPE)
    for n in range(round(a * FPS), round(b * FPS)): e.stdin.write(picture(n / FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
