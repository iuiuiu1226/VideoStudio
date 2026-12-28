"""Things out of the anime that stand in the room, behind the band.

plan.json "ghosts": [{at, to, dir, frames: [[second, number], ...], place: [x, y, scale], from, up, down, fade: [top, bottom], op, glow, track}, ...]
  dir     folder with c_000.png (colour already multiplied by how solid it is, and how solid it is) and g_000.png (light only), from ghost_cut.py
  frames  which picture is shown when (between two entries it runs on evenly, blended)
  place   where the middle of the picture lies at the start and its scale, in 1080x1920;      place2 the same at the end (a slow move)
  from    [dx, dy, scale] it comes from, in `up` seconds;      it leaves in `down` seconds
  op, light, glow, room   how solid, how bright, how far it shines into the room, how much of the room's colour it takes on
  fade    rows of 1080x1920 between which it dissolves into the dark
  ray     {x, y, width: [there, below], low: y below, at, grow: [from, to]}: a soft yellow ray with rising sparks, in 1080x1920; from `grow` on it swells
plan.json "swallow": [from, all light, gone, [x, y]]: the light takes the whole picture and goes again, running together at x, y
  track   file of track.py: it keeps its place in the room while the hand camera moves
"""
import cv2, json, numpy as np

C = {}; ease = lambda v: float(np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)))


def load(d, n, kept={}):
    """One picture of a figure and its light; only the last few are kept (each takes some 100 MB, and several pieces are drawn at once)."""
    if (d, n) not in kept:
        while len(kept) > 2: kept.pop(next(iter(kept)))
        kept[d, n] = cv2.imread(f"{d}/c_{n:03d}.png", -1).astype(np.float32) / 255, cv2.imread(f"{d}/g_{n:03d}.png").astype(np.float32) / 255
    return kept[d, n]


SPARKS = np.random.default_rng(7).random((70, 5))


def ray(T, t, r, K):
    x, y0, (w0, w1), y1, at = (r[k] for k in ("x", "y", "width", "low", "at")); sw = ease((t - r["grow"][0]) / (r["grow"][1] - r["grow"][0])) if r.get("grow") else 0; w0 *= 1 + 1.6 * sw; w1 *= 1 + 1.4 * sw; at -= .9 * sw * sw; H, W = T.shape[:2]; h, w = H // 4, W // 4; k = K / 4; Y, X = np.mgrid[:h, :w].astype(np.float32) / k; v = np.clip((Y - y0) / (y1 - y0), 0, 1); o = ease((t - at) / .3); half = (w0 + (w1 - w0) * v) / 2 * (.25 + .75 * o); d = np.abs(X - x) / half; edge = 1 / (1 + np.exp(np.clip((d - 1) / .035, -30, 30))); core = np.exp(-(d / .5) ** 2)
    a = (Y > y0) * o * (edge * (.36 - .16 * v) + core * (.34 - .26 * v)) * (1 + 1.1 * sw) * np.clip((y1 - Y) / 260, 0, 1); a += o * .3 * np.exp(-(((X - x) / (w1 * .5)) ** 2 + ((Y - y1 + 90) / 75) ** 2) ** 2); L = np.zeros((h, w), np.float32)
    for px, py, sp, z, ph in SPARKS:
        q = (py + (t - at) * (.16 + .3 * sp)) % 1; yy = y1 - 60 - q * (y1 - y0 - 60); cx = x + (px - .5) * .92 * (w0 + (w1 - w0) * (yy - y0) / (y1 - y0)) + 9 * np.sin(6 * t + 9 * ph); r = (2.2 + 4 * z) * k; cv2.circle(L, (int(cx * k * 16), int(yy * k * 16)), int(r * 16), float(o * min(1, 4 * q, 4 * (1 - q)) * (.5 + .5 * z)), -1, cv2.LINE_AA, 4)
    L = cv2.GaussianBlur(L, (0, 0), 1.2 * k + .4) + cv2.GaussianBlur(L, (0, 0), 9 * k) * .8; z = cv2.resize(a[..., None] * np.float32([.32, .84, 1.]) + L[..., None] * np.float32([.55, .93, 1.]), (W, H), interpolation=cv2.INTER_CUBIC); T += np.clip(z, 0, 1) * (255 - np.clip(T, 0, 255))


def swallow(T, s, t, K):
    if s and s[0] <= t < s[2]: e = ((t - s[0]) / (s[1] - s[0])) ** 2 if t < s[1] else (1 - ease((t - s[1]) / (s[2] - s[1]))) ** 1.5; H, W = T.shape[:2]; Y, X = np.mgrid[:H // 8, :W // 8].astype(np.float32) * 8 / K; mx, my = (540, 620) if t < s[1] or len(s) < 4 else s[3]; far = np.hypot((X - mx) / 900, (Y - my) / 1300); a = np.clip(e * 1.9 - far * (1 - e) * 1.2, 0, 1) if t < s[1] else e * np.clip(1.25 * e + .5 - far * (1 - e), 0, 1); c = np.float32([176, 238, 255]) if t < s[1] else np.float32([176 * e ** 1.6, 238 * e ** .7, 255]); T += np.clip(cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)[..., None] * (c - T)


def number(F, t):
    T, V = zip(*F); return float(np.interp(t, T, V))


def lay(T, P, t, n, M, K):
    """Lay them on T (0-255, colours); M: film -> picture, n: number of the film's picture."""
    H, W = T.shape[:2]; yy = np.arange(H, dtype=np.float32)[:, None, None] / K
    for g in P.get("ghosts", []):
        if not g["at"] - 1e-6 <= t < g["to"] - 1e-6: continue
        u = t - g["at"]; up, dn = g.get("up", .35), g.get("down", .3); v = min(u / up, 1); inn = 1 - (1 - v) ** 3; left = g["to"] - t; q = 1 - ease(left / dn); w = ease(u / (g["to"] - g["at"])); p0, p1 = g["place"], g.get("place2", g["place"]); x, y, s = (a + (b - a) * w for a, b in zip(p0, p1)); fx, fy, fs = g.get("from", [0, 0, 1]); x += fx * (1 - inn); y += fy * (1 - inn); s *= fs + (1 - fs) * inn; s *= 1 + g.get("burst", 0) * q
        k = number(g["frames"], t); i = int(k); b = k - i; c, l = load(g["dir"], i)
        if b > .02 and g.get("blend", 1): c2, l2 = load(g["dir"], i + 1); c, l = c * (1 - b) + c2 * b, l * (1 - b) + l2 * b
        h, wd = c.shape[:2]; A = np.float64([[s, 0, x - s * wd / 2], [0, s, y - s * h / 2], [0, 0, 1]]); base = g.get("film", 1440) / 1080; R = np.diag([base, base, 1.])
        if g.get("track"): J = C.setdefault(g["track"], None) or C.__setitem__(g["track"], json.load(open(g["track"]))) or C[g["track"]]; a_, b_, tx, ty = J["m"][int(np.clip(n - J["first"], 0, len(J["m"]) - 1))]; X = np.float64([[a_, -b_, tx], [b_, a_, ty], [0, 0, 1]]); D = np.vstack([M, [0, 0, 1]]) @ X @ R @ A
        elif g.get("film") == 0: D = np.diag([K, K, 1.]) @ A
        else: D = np.vstack([M, [0, 0, 1]]) @ R @ A
        big = cv2.INTER_AREA if D[0, 0] < .7 else cv2.INTER_CUBIC; c = np.clip(cv2.warpAffine(c, D[:2], (W, H), flags=big), 0, 1); l = np.clip(cv2.warpAffine(l, D[:2], (W, H), flags=big), 0, 1); st = min(ease(u / (up * .55)), 1 - q) * g.get("op", 1); y0, y1 = g.get("fade", [3000, 3001]); ramp = np.clip((y1 - yy) / (y1 - y0), 0, 1); ramp = ramp * ramp * (3 - 2 * ramp) * st
        amb = cv2.resize(T, (16, 28), interpolation=cv2.INTER_AREA)[4:16].mean((0, 1)); amb = amb / max(amb.mean(), 1); c[..., :3] *= 1 + g.get("room", .16) * (np.clip(amb, .3, 1.8) - 1)
        if g.get("ray"): ray(T, t, g["ray"], K)
        c *= ramp; l *= ramp * g.get("light", 1); T *= 1 - c[..., 3:]; T += c[..., :3] * 255; T += l * (255 - np.clip(T, 0, 255))
        if g.get("glow"): z = cv2.resize(l + c[..., :3] * .5, (W // 8, H // 8), interpolation=cv2.INTER_AREA); z = cv2.resize(cv2.GaussianBlur(z, (0, 0), 80 * K / 8), (W, H), interpolation=cv2.INTER_LINEAR) * g["glow"]; T += z * (255 - np.clip(T, 0, 255)) * (1 - c[..., 3:])
    return T
