"""The end: the saucer's light runs together into the sun behind an eclipse, and the anime's title hangs in space over it.

plan.json "logo" may hold "space": {eclipse.png, ring.png, disc.png, turn: seconds until everything has come to rest}; the layers come from space_layers.py
Places are in 1080x1920. The eclipse rises behind the title, a ringed planet follows it from below, and the small saucer flies off towards the light."""
import cv2, numpy as np

C = {}; ease = lambda v: float(np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)))
SUN = (1000, 640)          # where the light of the eclipse is once it has come to rest


def layers(o, K, W, H):
    if "e" not in C:
        a = lambda f, s: cv2.resize(np.clip(cv2.imread(f).astype(np.float32) - 13, 0, 255), None, fx=s * K, fy=s * K, interpolation=cv2.INTER_AREA if s * K < 1 else cv2.INTER_CUBIC)
        e, r = a(o["eclipse"], .68), a(o["ring"], .56); eh = np.linspace(0, 1, len(e), dtype=np.float32); eh = np.clip(np.minimum(eh / .12, (1 - eh) / .26), 0, 1); e *= (eh * eh * (3 - 2 * eh))[:, None, None]; h, w = r.shape[:2]; Y, X = np.mgrid[:h, :w].astype(np.float32); fe = np.clip(np.minimum(Y / h, 1 - Y / h) / .3, 0, 1) * np.clip(np.minimum(X / w, 1 - X / w) / .1, 0, 1); C["e"], C["r"] = e, r * (fe * fe * (3 - 2 * fe))[..., None]
        g = np.random.default_rng(12); n = sum(cv2.resize(g.normal(0, 1, (int(5 * 2 ** k), int(3 * 2 ** k))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / 1.7 ** k for k in range(5)); n = np.clip((n - n.min()) / (n.max() - n.min()) * 2 - .75, 0, 1)[..., None]; y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        C["n"] = np.float32([9, 10, 8]) + n * (np.float32([10, 24, 52]) * (.35 + .9 * y) + np.float32([26, 22, 8]) * (1 - y)); st = np.zeros((H, W, 3), np.float32)
        for x, v, z, b in g.random((330, 4)): cv2.circle(st, (int(x * W * 16), int(v * H * 16)), int((.6 + 1.5 * z ** 5) * K * 16), [float(c * (60 + 190 * b * b)) for c in ((1, .97, .9) if b < .6 else (.75, .9, 1))], -1, cv2.LINE_AA, 4)
        C["s"] = cv2.GaussianBlur(st, (0, 0), .55 * K) * 1.3; C["d"] = cv2.imread(o["disc"], 0).astype(np.float32) / 255
    return C


def put(T, im, x, y, s=1., k=1.):
    """Light only: im with its middle at x, y of the picture."""
    H, W = T.shape[:2]; h, w = im.shape[:2]; M = np.float32([[s, 0, x - s * w / 2], [0, s, y - s * h / 2]]); q = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR) * k; T += q * (255 - np.clip(T, 0, 255)) / 255


def saucer(T, d, x, y, w, turn, K, on):
    h0, w0 = d.shape; s = w * K / w0; p = int(w * K * .9) + 4; X, Y = int(x * K), int(y * K); H, W = T.shape[:2]
    M = cv2.getRotationMatrix2D((w0 / 2, h0 / 2), turn, s); M[:, 2] += p - np.float64([w0 / 2, h0 / 2]); a = np.clip(cv2.warpAffine(d, M, (2 * p, 2 * p), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR), 0, 1); q = max(1., w * K * .022); rim = np.clip(a - cv2.warpAffine(a, np.float32([[1, 0, -q], [0, 1, q * .9]]), (2 * p, 2 * p)), 0, 1)
    L = np.zeros((2 * p, 2 * p), np.float32); c, sn = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    for i in (-.33, -.17, 0, .17, .33): u, v = i * w * K, .155 * w * K; cv2.circle(L, (int((p + u * c + v * sn) * 16), int((p - u * sn + v * c) * 16)), int(max(.8, .021 * w * K) * 16), 1., -1, cv2.LINE_AA, 4)
    L = np.clip(L + cv2.GaussianBlur(L, (0, 0), .05 * w * K + .5) * 2.2, 0, 1.4); im = np.float32([34, 22, 26]) * a[..., None] + rim[..., None] * np.float32([70, 170, 255]) + L[..., None] * np.float32([150, 235, 255])
    y0, y1, x0, x1 = max(0, Y - p), min(H, Y + p), max(0, X - p), min(W, X + p)
    if y1 <= y0 or x1 <= x0: return
    k = slice(y0 - Y + p, y1 - Y + p), slice(x0 - X + p, x1 - X + p); t = T[y0:y1, x0:x1]; t *= 1 - a[k][..., None] * on; t += im[k] * on


def lay(T, o, u, K):
    H, W = T.shape[:2]; c = layers(o, K, W, H); e = 1 - (1 - min(u / o.get("turn", 2.), 1)) ** 3; T += c["n"]
    ex, ey = 547, SUN[1] + 150 * (1 - e); rx, ry = 500, 1470 + 520 * (1 - e); Y, X = np.mgrid[:H, :W].astype(np.float32) / K; hide = np.clip((np.hypot(X - ex, Y - ey) - 340) / 40, 0, 1) * np.clip((np.hypot(X - rx + 0, Y - ry + 2) - 168) / 12, 0, 1)
    st = cv2.warpAffine(c["s"], np.float32([[1, 0, 0], [0, 1, 70 * K * (1 - e)]]), (W, H), borderMode=cv2.BORDER_WRAP); T += st * hide[..., None]
    put(T, c["r"], rx * K, ry * K, 1., 1.15); put(T, c["e"], ex * K, (ey + (350 + 604 - 950) * .68) * K, 1., .9 + .25 * float(np.exp(-u * 2.2)) + .1 * e)
    v = (u - .3) / 1.75
    if 0 < v < 1:
        q = v ** 1.5; B = lambda q: tuple((1 - q) ** 2 * a + 2 * q * (1 - q) * b + q * q * z for a, b, z in ((-90, 560, SUN[0] - 6), (1330, 1330, SUN[1] + 8))); w = 250 * (1 - q) ** 1.25 + 7; L = np.zeros((H // 2, W // 2), np.float32)
        for i in range(14): x, y = B(max(0, q - .012 * i)); cv2.circle(L, (int(x * K / 2 * 16), int((y + w * .1) * K / 2 * 16)), int(max(.6, w * .05 * (1 - i / 14)) * K / 2 * 16), .5 * (1 - i / 14), -1, cv2.LINE_AA, 4)
        L = cv2.resize(cv2.GaussianBlur(L, (0, 0), 5 * K), (W, H))[..., None]; T += L * np.float32([120, 215, 255]) * ease(v / .12); x, y = B(q); saucer(T, c["d"], x, y, w, 14 * np.sin(3.1 * v), K, ease(v / .06) * ease((1 - v) / .06))
    g = np.exp(-((u - 2.06) / .1) ** 2)          # it is gone: one glint
    if g > .02: r2 = np.hypot((X - SUN[0]) / 1., (Y - SUN[1])); star = np.exp(-np.abs(X - SUN[0]) / 5) * np.exp(-np.abs(Y - SUN[1]) / 95) + np.exp(-np.abs(Y - SUN[1]) / 5) * np.exp(-np.abs(X - SUN[0]) / 150) + np.exp(-(r2 / 26) ** 2); T += (star * g)[..., None] * np.float32([200, 240, 255])
