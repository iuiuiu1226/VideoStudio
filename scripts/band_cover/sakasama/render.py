"""Cut the live film of 逆様 (Polkadot Stingray): one continuous close recording, drawn scenes over it, lyrics that move, and pictures that turn upside down with the words.

SCALE=2 in the environment draws 2160x3840 (every length in the plan stays in pixels of 1080x1920); FONT_DIR: folder of the Shippori Mincho files.
usage: render.py plan.json OUT.mp4 [--range a,b | --stills t1,t2,...]      sound: render.py plan.json OUT.wav --sound
plan.json: clips  {name: [file or list of files, film time of its first frame]}            30 fps
           shots  [[out time, clip, {zoom, cx, cy, track or path [[time, x, y], ...], dx, dy, smooth}], ...]    numbers, or [[out time, value], ...] for a move
           turns  [[from, to], ...]                                       the live picture stands on its head in between, with a quick spin on both ends
           anime  [{at, to, src: [file, start s, frames per frame], fx, fy, zoom, box: [top, height], feather: [top, bottom], op, fin, fout, tint: [b, g, r] factors, mode: "screen", head: 1 (upside down), quarter: turns to the left, angle: [[time, degrees], ...]}, ...]
           hide   {clip: file.npy}                                       four corners per picture of something on the floor (track_box.py), see hide()
           logo   {at, src: [file, start, pace], width, ink: [width, middle x, middle y], paper, wipe}      the title at the end, see logo()
           card   {at, to, top: {...}, bottom: anime}                    a playing card: the singer above, the drawn girl upside down below
           words  see words.py          wav, sound_to, end, fade_out, black (s of the fade to black)
"""
import cv2, json, numpy as np, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); P = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else ""; FPS = 30; K = int(os.environ.get("SCALE", 1)); W, H = 1080 * K, 1920 * K; END = P["end"]
ease = lambda v: float(np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)))


class Clip:
    """Pictures of a file by number; path may be a list of files that follow each other."""
    def __init__(s, path):
        s.parts = [Clip(p) for p in path] if isinstance(path, list) else None
        if s.parts: s.n = sum(p.n for p in s.parts); return
        s.c = cv2.VideoCapture(path); s.n = int(s.c.get(7)); s.i = -1; s.f = None; assert s.n, path
    def at(s, k):
        k = min(max(k, 0), s.n - 1)
        if s.parts:
            for p in s.parts:
                if k < p.n: return p.at(k)
                k -= p.n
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
    k = [i for i, s in enumerate(P["shots"]) if s[0] <= t + 1e-6][-1] if k is None else k; _, name, o = P["shots"][k]; path, base = P["clips"][name]; n = round((t - base) * FPS); f = clip(name, path).at(n); q = P.get("hide", {}).get(name); q = q and TR.setdefault(q, np.load(q)); f = hide(f, q[n]) if q is not None and n < len(q) and np.isfinite(q[n]).all() else f; x, y = val(o.get("cx", .5), t), val(o.get("cy", .5), t)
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


def hide(f, q):
    """The thing inside the four corners q (parts of the picture) melts into the floor around it: the floor's own colours spread over it, soft at the edge."""
    h, w = f.shape[:2]; q = q * (w, h); q[2:] += (q[[1, 0]] - q[2:]) * -.2; c = q.mean(0); r = np.ptp(q, 0).max(); x0, y0 = np.maximum((c - 1.6 * r).astype(int), 0); x1, y1 = np.minimum((c + 1.6 * r).astype(int), (w, h))
    if x1 - x0 < 16 or y1 - y0 < 16 or q[:, 1].min() > h or q[:, 0].min() > w or q[:, 0].max() < 0: return f
    k = 64 / r; part = f[y0:y1, x0:x1]; size = (max(int((x1 - x0) * k), 8), max(int((y1 - y0) * k), 8)); g = cv2.resize(part, size, interpolation=cv2.INTER_AREA).astype(np.float32)
    def shape(grow): m = np.zeros(size[::-1], np.float32); cv2.fillPoly(m, [np.round(((q - c) * grow + c - (x0, y0)) * k * 16).astype(np.int32)], 1, cv2.LINE_AA, 4); return m
    lum = g.mean(2); out = 1 - shape(1.4); near = cv2.GaussianBlur(shape(1.85), (0, 0), 6) * out; mid = np.median(lum[near > .3]) if (near > .3).sum() > 20 else 0; out = out * np.clip((lum / max(mid, 1) - .45) / .35, .02, 1); fill = np.zeros_like(g); have = np.zeros(size[::-1], np.float32)
    for s in (5, 10, 22, 45):   # the nearest floor first, wider where none is near
        n = cv2.GaussianBlur(out, (0, 0), s, borderType=cv2.BORDER_REFLECT); v = cv2.GaussianBlur(g * out[..., None], (0, 0), s, borderType=cv2.BORDER_REFLECT) / np.maximum(n, 1e-4)[..., None]; a = np.clip(n / .22, 0, 1) * (1 - have); fill += v * a[..., None]; have += a
    fill = cv2.GaussianBlur(fill / np.maximum(have, 1e-4)[..., None], (0, 0), 3); m = np.clip(cv2.GaussianBlur(shape(1.32), (0, 0), 4.5) * 1.15, 0, 1); up = lambda v: cv2.resize(v, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC); m = np.clip(up(m), 0, 1)[..., None]
    f = f.copy(); f[y0:y1, x0:x1] = np.clip(part * (1 - m) + (up(fill) + np.random.default_rng(abs(int(c[0]))).normal(0, 2, m.shape).astype(np.float32)) * m + .5, 0, 255).astype(np.uint8); return f


def drawn(p, t, w, h):
    f, st, pace = (p["src"] + [1])[:3]; n = p.get("hold"); u = t - p["at"]; u = min(u, n - 1 / FPS) if n else u; f = clip("a " + f, f).at(round((st + u * pace) * FPS)); f = f[::-1, ::-1] if p.get("head") else np.rot90(f, p.get("quarter", 0)); a = p.get("angle"); draw = lambda M: crop(np.ascontiguousarray(f), val(p.get("zoom", 1), t), val(p.get("fx", .5), t), val(p.get("fy", .5), t), w, h, M)
    if not a: return draw(None)
    def M(v): q = val(a, v); return np.vstack([cv2.getRotationMatrix2D((w / 2, h / 2), q, 1 + .8 * abs(np.sin(np.radians(q)))), [0, 0, 1]])
    N = min(int(abs(val(a, t + .012) - val(a, t - .012)) * 3) | 1, 31); return np.mean([draw(M(t + e)).astype(np.float32) for e in (np.linspace(-.012, .012, N) if N > 1 else [0])], 0)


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


def logo(im, o, t):
    """The film's title on its own white: pulls back into place and stays."""
    if t < o["at"] - 1e-6: return
    f, st, pace = o["src"]; f = clip("a " + f, f).at(round((st + (t - o["at"]) * pace) * FPS)).copy(); f[:o["wipe"]] = o["paper"]; f[f.min(2) > o["paper"] - 9] = o["paper"]; u = np.clip((t - o["at"]) / .5, 0, 1); s = o["width"] * K / o["ink"][0] * (1 + .5 * (1 - u) ** 3 + .012 * (t - o["at"]))
    if s < .7: f = cv2.GaussianBlur(f, (0, 0), .32 / s)
    on = ease((t - o["at"] + 1 / FPS) / .13); new = cv2.warpAffine(f, np.float32([[s, 0, W / 2 - o["ink"][1] * s], [0, s, H * .48 - o["ink"][2] * s]]), (W, H), flags=cv2.INTER_CUBIC, borderValue=[o["paper"]] * 3); im[:] = cv2.addWeighted(new, on, im, 1 - on, 0)


def picture(t):
    import words; im = np.ascontiguousarray(spun(t))
    for p in P.get("anime", []): anime(im, p, t)
    if P.get("card"): card(im, P["card"], t)
    if P.get("logo"): logo(im, P["logo"], t)
    for a, b, s in P.get("dim", []):   # a darker stage behind big words
        if a <= t < b: im = cv2.convertScaleAbs(im, alpha=1 - s * ease((t - a) / .25) * ease((b - t) / .3))
    im = words.draw(im, P["words"], t); d = P.get("black", 0)
    return im if t < END - d else cv2.convertScaleAbs(im, alpha=ease((END - 1 / FPS - t) / d))


if __name__ == "__main__":
    if MODE == "--sound":
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", P["wav"], "-af", f"atrim=0:{P['sound_to']},afade=t=in:d=0.02,afade=t=out:st={P['sound_to'] - P['fade_out']}:d={P['fade_out']}:curve=qsin,apad=whole_dur={END}", "-c:a", "pcm_s16le", OUT], check=True); sys.exit()
    if MODE == "--stills":
        for t in map(float, sys.argv[4].split(",")): cv2.imwrite(f"{OUT}_{t:06.2f}.png", picture(t))
        sys.exit()
    a, b = map(float, sys.argv[4].split(",")) if MODE == "--range" else (0, END); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", P.get("preset", "medium"), "-crf", os.environ.get("CRF", "17"), "-threads", "2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", OUT], stdin=subprocess.PIPE)
    for n in range(round(a * FPS), round(b * FPS)): e.stdin.write(picture(n / FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
