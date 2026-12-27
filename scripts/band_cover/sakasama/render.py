"""Cut the live film of 逆様 (Polkadot Stingray): one continuous close recording, drawn scenes over it, lyrics that move, and pictures that turn upside down with the words.

SCALE=2 in the environment draws 2160x3840 (every length in the plan stays in pixels of 1080x1920); FONT_DIR: folder of the Shippori Mincho files.
usage: render.py plan.json OUT.mp4 [--range a,b | --stills t1,t2,...]      sound: render.py plan.json OUT.wav --sound
plan.json: clips  {name: [file, film time of its first frame]}            30 fps
           shots  [[out time, clip, {zoom, cx, cy, track or path [[time, x, y], ...], dx, dy, smooth}], ...]    numbers, or [[out time, value], ...] for a move
           turns  [[from, to], ...]                                       the live picture stands on its head in between, with a quick spin on both ends
           anime  [{at, to, src: [file, start s, frames per frame], fx, fy, zoom, box: [top, height], feather: [top, bottom], op, fin, fout, tint: [b, g, r] factors, mode: "screen", head: 1 (upside down)}, ...]
           fog    see fog()
           card   {at, to, top: {...}, bottom: anime}                    a playing card: the singer above, the drawn girl upside down below
           words  see words.py          wav, end, fade_out, black (s of the fade to black)
"""
import cv2, json, numpy as np, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); P = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else ""; FPS = 30; K = int(os.environ.get("SCALE", 1)); W, H = 1080 * K, 1920 * K; END = P["end"]
ease = lambda v: float(np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)))


class Clip:
    def __init__(s, path): s.c = cv2.VideoCapture(path); s.n = int(s.c.get(7)); s.i = -1; s.f = None; assert s.n, path
    def at(s, k):
        k = min(max(k, 0), s.n - 1)
        if k < s.i or k > s.i + 40: s.c.set(1, k); s.i = k - 1
        while s.i < k: s.f = s.c.read()[1]; s.i += 1
        return s.f


CL, TR = {}, {}; clip = lambda key, path: CL.setdefault(key, None) or CL.__setitem__(key, Clip(path)) or CL[key]


def val(v, t):
    if not isinstance(v, list): return v
    T, V = zip(*v); i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); u = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1); return V[i] + (V[i + 1] - V[i]) * u * u * (3 - 2 * u)


def crop(f, z, x, y, w, h, M2=None):
    """Part of picture f around x, y (parts of it), z times closer than just filling w x h."""
    fh, fw = f.shape[:2]; s = max(w / fw, h / fh) * z; x0 = np.clip(x * fw - w / s / 2, 0, fw - w / s); y0 = np.clip(y * fh - h / s / 2, 0, fh - h / s)
    if s < .7: f = cv2.GaussianBlur(f, (0, 0), .32 / s)
    M = np.float64([[s, 0, -x0 * s], [0, s, -y0 * s], [0, 0, 1]]); M = M if M2 is None else M2 @ M; return cv2.warpAffine(f, M[:2], (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def live(t, k=None, w=W, h=H, spin=None):
    k = [i for i, s in enumerate(P["shots"]) if s[0] <= t + 1e-6][-1] if k is None else k; _, name, o = P["shots"][k]; path, base = P["clips"][name]; f = clip(name, path).at(round((t - base) * FPS)); x, y = val(o.get("cx", .5), t), val(o.get("cy", .5), t)
    if "path" in o: q = np.array(o["path"]); g = np.arange(q[0, 0] - 1, q[-1, 0] + 1, 1 / FPS); r = TR.setdefault(k, np.c_[g, np.interp(g, q[:, 0], q[:, 1]), np.interp(g, q[:, 0], q[:, 2])])
    if "track" in o: r = TR.setdefault(o["track"], np.load(o["track"]))
    if "track" in o or "path" in o: g = np.exp(-.5 * ((r[:, 0] - t) / o.get("smooth", .4)) ** 2); g /= g.sum(); x, y = g @ r[:, 1] + o.get("dx", 0), g @ r[:, 2] + o.get("dy", 0)
    return crop(f, val(o.get("zoom", 1), t), x, y, w, h, spin)


def spun(t):
    """The live picture, turned over between the times of a "turns" entry."""
    D = .3
    for a, b in P.get("turns", []):
        if not a - 1e-6 <= t < b + D: continue
        def M(u):
            q = 180 * ease((u - a) / D) if u < b else 180 + 180 * ease((u - b) / D); s = 1 + .8 * abs(np.sin(np.radians(q))); return np.vstack([cv2.getRotationMatrix2D((W / 2, H / 2), -q, s), [0, 0, 1]])
        N = 7 if t < a + D or t >= b else 1; return np.mean([live(t, spin=M(t + e)).astype(np.float32) for e in (np.linspace(-.012, .012, N) if N > 1 else [0])], 0).round().astype(np.uint8)
    return live(t)


def noise(n, seed):
    """Soft clouds that join left to right, -1..1."""
    r = np.random.default_rng(seed).standard_normal((n, 4 * n)).astype(np.float32); r = np.tile(r, (1, 3)); r = sum(cv2.GaussianBlur(r, (0, 0), s) * s for s in (5, 11)); r = r[:, 4 * n:8 * n]; return r / np.abs(r).max()


CLOUD = []


def fog(im, t):
    """Mist lying on the stage floor over boxes, stands and cables: P["fog"] = [[time, top at the right, top at the left, where it steps up between them, middle and height of an extra puff, strength], ...], as parts of the picture."""
    q = P.get("fog")
    if not q: return im
    T, *V = zip(*q); a, b, mid, px, ph, s = (float(np.interp(t, T, v)) for v in V)
    if s <= .01: return im
    if not CLOUD: CLOUD.extend([noise(160, 1), noise(160, 2)])
    gw, gh = 135, 240; y0 = max(0, int((min(a, b) - ph - .14) * gh)); lo = im[y0 * 8 * K:]; g = cv2.resize(lo, (gw, gh - y0), interpolation=cv2.INTER_AREA).astype(np.float32); soft, haze = (cv2.GaussianBlur(g, (0, 0), v, borderType=cv2.BORDER_REPLICATE) for v in (4, 10))
    x = np.arange(gw) / gw; u = np.clip((x - mid) / .22 + .5, 0, 1); edge = b + (a - b) * u * u * (3 - 2 * u) - ph * np.exp(-((x - px) / .13) ** 2); roll = lambda c, v: np.roll(c, -int(t * v), 1)[:gh - y0, :gw]; n = .6 * roll(CLOUD[0], 9) + .4 * roll(CLOUD[1], -5); y = (np.arange(y0, gh) + .5)[:, None] / gh + n * .03
    v = np.clip((y - edge) / .1, 0, 1); m = (v * v * (3 - 2 * v) * s)[..., None]; w = np.clip((y - edge) / .06, 0, 1)[..., None]; c = soft * (1 - w) + haze * w; lum = c.mean(2, keepdims=True); c = c * .82 + (lum * .22 + 24 + 26 * n[..., None]) * w
    up = lambda z: cv2.resize(z, (W, im.shape[0] - y0 * 8 * K), interpolation=cv2.INTER_CUBIC); m = np.clip(up(m), 0, 1)[..., None]; grain = np.random.default_rng(round(t * FPS)).normal(0, 1.6, m.shape).astype(np.float32); im[y0 * 8 * K:] = np.clip(lo * (1 - m) + (up(c) + grain) * m + .5, 0, 255).astype(np.uint8); return im


def drawn(p, t, w, h):
    f, st, pace = (p["src"] + [1])[:3]; n = p.get("hold"); u = t - p["at"]; u = min(u, n - 1 / FPS) if n else u; f = clip("a " + f, f).at(round((st + u * pace) * FPS)); f = f[::-1, ::-1] if p.get("head") else f; return crop(np.ascontiguousarray(f), val(p.get("zoom", 1), t), val(p.get("fx", .5), t), val(p.get("fy", .5), t), w, h)


def anime(im, p, t):
    if not p["at"] - 1e-6 <= t < p["to"] - 1e-6: return
    y, h = [v * K for v in p.get("box", [0, 1920])]; a, b = [v * K for v in p.get("feather", [1, 1])]; f = drawn(p, t, W, h).astype(np.float32) * np.float32(p.get("tint", 1)); r = np.arange(h); m = np.array([ease((v + 1) / max(a, 1)) * ease((h - v) / max(b, 1)) for v in r], np.float32)[:, None, None]
    m = m * p.get("op", .85) * ease((t - p["at"] + 1 / FPS) / p.get("fin", .2)) * ease((p["to"] - t) / p.get("fout", .25)); q = im[y:y + h]; v = q.astype(np.float32)
    q[:] = np.clip((255 - (255 - v) * (255 - np.maximum(f - p.get("floor", 0), 0) * m) / 255 if p.get("mode") == "screen" else v * (1 - m) + f * m) + .5, 0, 255).astype(np.uint8)


def card(im, c, t):
    """Two halves of a playing card slide in from the sides; the lower one stands on its head."""
    if not c["at"] - 1e-6 <= t < c["to"] - 1e-6: return
    h = H // 2; on = 1 - (1 - np.clip((t - c["at"] + 1 / FPS) / .26, 0, 1)) ** 3; off = ease((t - c["to"] + .3) / .3); x = round(W * (1 - on)); o = c["top"]; k = [i for i, s in enumerate(P["shots"]) if s[0] <= t + 1e-6][-1]; s = P["shots"][k]; P["shots"][k] = [s[0], o.get("clip", s[1]), o]; top = live(t, k, W, h); P["shots"][k] = s; low = drawn({**c["bottom"], "at": c["at"], "head": 0}, t, W, h)[::-1, ::-1]; base = im.copy()
    if x < W: im[:h, :W - x] = top[:, x:]; im[h:, x:] = low[:, :W - x]
    l = 3 * K; im[h - l:h + l, :] = (im[h - l:h + l, :] * (1 - on) + 255 * on).astype(np.uint8)
    if off: im[:] = cv2.addWeighted(im, 1 - off, base, off, 0)


def picture(t):
    import words; im = fog(np.ascontiguousarray(spun(t)), t)
    for p in P.get("anime", []): anime(im, p, t)
    if P.get("card"): card(im, P["card"], t)
    for a, b, s in P.get("dim", []):   # a darker stage behind big words
        if a <= t < b: im = cv2.convertScaleAbs(im, alpha=1 - s * ease((t - a) / .25) * ease((b - t) / .3))
    im = words.draw(im, P["words"], t); d = P.get("black", 0)
    return im if t < END - d else cv2.convertScaleAbs(im, alpha=ease((END - 1 / FPS - t) / d))


if __name__ == "__main__":
    if MODE == "--sound":
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", P["wav"], "-af", f"atrim=0:{END},afade=t=in:d=0.02,afade=t=out:st={END - P['fade_out']}:d={P['fade_out']}:curve=qsin", "-c:a", "pcm_s16le", OUT], check=True); sys.exit()
    if MODE == "--stills":
        for t in map(float, sys.argv[4].split(",")): cv2.imwrite(f"{OUT}_{t:06.2f}.png", picture(t))
        sys.exit()
    a, b = map(float, sys.argv[4].split(",")) if MODE == "--range" else (0, END); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", P.get("preset", "medium"), "-crf", os.environ.get("CRF", "17"), "-threads", "2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", OUT], stdin=subprocess.PIPE)
    for n in range(round(a * FPS), round(b * FPS)): e.stdin.write(picture(n / FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
