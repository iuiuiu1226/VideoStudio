"""Cut the live film of 革命道中 (Aina The End, second opening of DAN DA DAN): lyrics and drawn scenes stand BEHIND the performers, who are cut out of the film with matte.py.

SCALE=2 in the environment draws 2160x3840 (every length in the plan stays in pixels of 1080x1920); FONT_DIR: folder of the fonts named in words.py.
usage: render.py plan.json OUT.mp4 [--range a,b | --stills t1,t2,...]      sound: render.py plan.json OUT.wav --sound
plan.json: clips  {name: [film, people film of matte.py or null, film time that belongs to 0:00, first picture of the people film]}   30 fps
           shots  [[out time, clip, {zoom, cx, cy, follow (0-1: how much it follows the singer's head)}], ...]    numbers, or [[out time, value], ...] for a move
           head   file.npy of track_head.py: middle of the singer's head, parts of the picture
           scene  drawn scenes behind the people  [{at, to, src: [file, start s, pace], fx, fy, zoom, op, low: [from, to] part of the height where it ends, fin, fout, tint}, ...]
           over   the same, but over everything (hides what is under it); there the lettering lives: words [items as in words.py], "back" ones stand behind the drawn figures,
                  which come from figures: a film of matte_drawn.py, or "light": all that is darker than a white ground
           jp     [[from, to, text], ...]  the small line of the song under the band; a drawn scene covers it, the translation (zh) stays
           dim    [[from, to, strength], ...]                a darker stage, not darker people
           words, style, zh  see words.py                    logo  {at, file.png (alpha), y, width, sound_to ...} see logo()
           wav, sound_to, end, fade_out, black (s of the fade to black)
"""
import cv2, json, numpy as np, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import words
from words import W, H, K, ease

P = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else ""; FPS = 30; END = P["end"]; words.STYLE.update(P["style"]); HEAD = np.load(P["head"]) if P.get("head") else None


class Clip:
    def __init__(s, path): s.c = cv2.VideoCapture(path); s.n = int(s.c.get(7)); s.i = -1; s.f = None; assert s.n, path
    def at(s, k):
        k = min(max(k, 0), s.n - 1)
        if k < s.i or k > s.i + 40: s.c.set(1, k); s.i = k - 1
        while s.i < k: s.f = s.c.read()[1]; s.i += 1
        return s.f


CL = {}; clip = lambda path: CL.setdefault(path, None) or CL.__setitem__(path, Clip(path)) or CL[path]


def val(v, t):
    if not isinstance(v, list): return v
    T, V = zip(*v); i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); u = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1); return V[i] + (V[i + 1] - V[i]) * u * u * (3 - 2 * u)


def window(shape, z, x, y, w=W, h=H):
    fh, fw = shape[:2]; s = max(w / fw, h / fh) * z; return np.float64([[s, 0, -np.clip(x * fw - w / s / 2, 0, fw - w / s) * s], [0, s, -np.clip(y * fh - h / s / 2, 0, fh - h / s) * s]])


def cut(f, M, w=W, h=H, flags=cv2.INTER_CUBIC):
    s = M[0, 0]; f = cv2.GaussianBlur(f, (0, 0), .32 / s) if s < .7 else f; return cv2.warpAffine(f, M, (w, h), flags=flags, borderMode=cv2.BORDER_REFLECT)


def shot(t): k = [i for i, s in enumerate(P["shots"]) if s[0] <= t + 1e-6][-1]; return P["shots"][k]


def smooth(t, sig):
    n = np.arange(len(HEAD)) / FPS; g = np.exp(-.5 * ((n - t) / sig) ** 2) * HEAD[:, 2]; g /= g.sum() + 1e-9; return g @ HEAD[:, 0], g @ HEAD[:, 1]


def view(t):
    """(size of the film, matrix) of the shot at time t: film part -> picture."""
    _, name, o = shot(t); base = P["clips"][name][2]; c = clip(P["clips"][name][0]); sh = (int(c.c.get(4)), int(c.c.get(3))); x, y = val(o.get("cx", .5), t), val(o.get("cy", .5), t); q = o.get("follow", 0)
    if q: hx, hy = smooth(t + base, .6); x, y = x + (hx - x) * q + o.get("dx", 0), y + (hy - y) * q + o.get("dy", 0)
    return sh, window(sh, val(o.get("zoom", 1), t), x, y)


def head(t, sig):
    """Where the singer's head is in the picture, px of 1080, calm."""
    name = shot(t)[1]; sh, M = view(t); x, y = smooth(t + P["clips"][name][2], sig); p = M @ [x * sh[1], y * sh[0], 1]; return p[0] / K, p[1] / K


def drawn(p, t, w=W, h=H, file=None):
    f, st, pace = (p["src"] + [1])[:3]; f = file or f; u = t - p["at"]; u = min(u, p["hold"] - 1 / FPS) if "hold" in p else u; f = clip(f).at(round((st + u * pace) * FPS)); f = f[:, ::-1] if p.get("flip") else f; return cut(np.ascontiguousarray(f), window(f.shape, val(p.get("zoom", 1), t), val(p.get("fx", .5), t), val(p.get("fy", .5), t), w, h), w, h).astype(np.float32) * np.float32(p.get("tint", 1))


def scenes(T, L, t):
    for p in L:
        if not p["at"] - 1e-6 <= t < p["to"] - 1e-6: continue
        a = p.get("op", 1) * (ease((t - p["at"] + 1 / FPS) / p["fin"]) if p.get("fin") else 1) * (ease((p["to"] - t) / p["fout"]) if p.get("fout") else 1); f = drawn(p, t); m = np.float32(a)
        if "low" in p: y = np.arange(H, dtype=np.float32) / H; m = (a * np.clip((p["low"][1] - y) / (p["low"][1] - p["low"][0]), 0, 1))[:, None, None].astype(np.float32)
        if p.get("words"):
            L_ = list(words.items([i for i in p["words"] if i["at"] - 1e-6 <= t < i["to"] - 1e-6], t, None)); g = f.copy()
            for w in L_:
                if w[0] == "back": words.put(g, *w[1:])
            if p.get("figures"): b = np.clip((238 - f[..., 1]) / 24, 0, 1) if p["figures"] == "light" else np.clip((drawn({**p, "tint": 1}, t, file=p["figures"])[..., 0] - 30) / 190, 0, 1); g += (f - g) * b[..., None]
            for w in L_:
                if w[0] != "back": words.put(g, *w[1:])
            f = g
        T[:] = 255 - (255 - T) * (1 - f * m / 255) if p.get("mode") == "screen" else T + (f - T) * m


def logo(T, a, o, t):
    """The anime's title rises behind the people; then they and the room go dark and it stays alone."""
    if t < o["at"] - 1e-6: return T
    im = CL.setdefault("logo", None)
    if im is None: g = cv2.imread(o["file"], -1).astype(np.float32); s = o["width"] * K / g.shape[1]; g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); g[..., :3] *= g[..., 3:] / 255; g[..., 3] /= 255; im = CL["logo"] = np.clip(cv2.copyMakeBorder(g, 80, 80, 80, 80, cv2.BORDER_CONSTANT), 0, 255)
    u = t - o["at"]; e = np.exp(-u / .16); up = 1 - ease(u / o.get("rise", .5)); room = 1 - ease((t - o["alone"]) / o.get("dark", .8)); return im, W / 2, (o["y"] + 620 * up * up) * K, 1 + .012 * u, room


def picture(t):
    _, name, o = shot(t); film, people, base = P["clips"][name][:3]; first = (P["clips"][name] + [0])[3]; n = round((t + base) * FPS); sh, M = view(t); f = cut(clip(film).at(n), M).astype(np.float32); act = [i for i in P["words"] if i["at"] - 1e-6 <= t < i["to"] - 1e-6]; W_ = list(words.items(act, t, head)); back = [w for w in W_ if w[0] == "back"]; front = [w for w in W_ if w[0] != "back"]; dim = 1.
    for a, b, s in P.get("dim", []):
        if a <= t < b: dim *= 1 - s * ease((t - a) / .2) * ease((b - t) / .25)
    sc = [p for p in P.get("scene", []) if p["at"] - 1e-6 <= t < p["to"] - 1e-6]; L = P.get("logo"); big = L and t >= L["at"] - 1e-6; T = f
    if people and (back or sc or dim < 1 or big):
        m = clip(people).at(n - first)[..., 0]; q = sh[1] / m.shape[1]; Q = M.copy(); Q[:, :2] *= q; m = cv2.warpAffine(m, Q, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); m = np.clip((m - 16) / 219, 0, 1); m = np.clip((m - .12) / .72, 0, 1)[..., None]; T = f * dim
        scenes(T, sc, t)
        if big: g, x, y, s, room = logo(T, m, L, t); T *= room ** .5; words.put(T, g, x, y, s); T = T + (f * room - T) * (m * room)
        else:
            for w in back: words.put(T, *w[1:])
            T += (f - T) * m
    for w in front: words.put(T, *w[1:])
    words.zh(T, P.get("jp", []), t, 1386, 58, "jp"); scenes(T, P.get("over", []), t); act = [i for i in P.get("top", []) if i["at"] - 1e-6 <= t < i["to"] - 1e-6]
    for w in words.items(act, t, head): words.put(T, *w[1:])
    words.zh(T, P["zh"], t); d = P.get("black", 0)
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
