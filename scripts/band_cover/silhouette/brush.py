"""Lyrics in white brush writing that is written as it is sung and then blown away like leaves, and the leaves themselves.

plan.json "kin": [{at, to, layer, chars: [[character, x, y, size, second it is sung], ...], go, wind, turn}, ...]      (px of 1080x1920; layer "back": behind the people)
  go     blow (from `to` on the characters fly off one after the other and leave leaves behind), fade, cut
plan.json "leaves": [{at, to, n, seed, y: [from, to], speed: [slow, fast], size: [small, large], front: share in front of the people, near: how many large blurred ones close to the lens, rise}, ...]
  leaves come in from the left between `at` and `to` and fly on until they are out of the picture
"""
import cv2, numpy as np
import words
from words import K, W, H, ease, glyph

words.STYLE.update(ink=dict(face="brush", fill="#ffffff", line=["#ffffff", 2.2], shade=.9), ink_on=dict(face="brush", fill="#ffffff", line=["#ffffff", 2.2], line2=["#17121c", 7.5], shade=1.), small_zh=dict(face="serif_zh", fill="#ffffff", shade=1.), small_jp=dict(face="brush", fill="#ffffff", line=["#ffffff", 1.2], shade=1.))
words.FONT.setdefault("serif_zh", ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 3)); G = {}
TONES = [((92, 190, 118), (58, 140, 78)), ((70, 172, 128), (40, 118, 82)), ((84, 204, 160), (48, 150, 104)), ((60, 150, 84), (34, 100, 54))]          # blue, green, red of the lighter and the darker half


def mask(c, s, face, n, q=2, plain=words.mask):
    """Yuji Boku has no 卡: it is put together from 上 and ト."""
    if c != "卡" or face != "brush": return plain(c, s, face, n, q)
    m = np.zeros((n * q, n * q), np.float32); o, z = n * q / 2, s * q
    for ch, wide, high, x, y in (("上", .9, .54, 0, -.46), ("ト", .46, .5, .17, .0)):
        a = plain(ch, s, face, n, q); r, k = np.flatnonzero(a.max(1) > .1), np.flatnonzero(a.max(0) > .1); a = cv2.resize(a[r[0]:r[-1] + 1, k[0]:k[-1] + 1], (round(wide * z), round(high * z)), interpolation=cv2.INTER_AREA); x0, y0 = round(o + x * z - a.shape[1] / 2), round(o + y * z); t = m[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]; np.maximum(t, a, out=t)
    return m


words.mask = mask


def noise(n, seed, cell, stretch=1.):
    r = np.random.default_rng(seed); a = r.random((max(int(n / cell), 3), max(int(n / cell / stretch), 3))).astype(np.float32); return cv2.resize(a, (n, n), interpolation=cv2.INTER_CUBIC)


def ink(ch, size, style="ink"):
    """The character with the dry streaks of a brush, and for each of its points how late the brush gets there (0 to 1)."""
    k = (ch, round(size), style)
    if k not in G:
        g = glyph(ch, size, style); n = g.shape[0]; s = noise(n, ord(ch), size * K * .018, 9); M = cv2.getRotationMatrix2D((n / 2, n / 2), 24, 1); s = cv2.warpAffine(s, M, (n, n), borderMode=cv2.BORDER_REFLECT); dry = 1 - .55 * np.clip((s - .74) * 6, 0, 1) * np.clip((noise(n, ord(ch) + 1, size * K * .3) - .35) * 3, 0, 1)
        g = g.copy(); g[..., :3] *= dry[..., None]; Y, X = np.mgrid[:n, :n].astype(np.float32) / n; late = np.clip(((X - .14) * .42 + (Y - .14) * .58) / .72 + (noise(n, ord(ch) + 2, size * K * .09) - .5) * .14, 0, 1); G[k] = g, late
    return G[k]


def leaf(size, tone, blur):
    """One leaf, tip to the right, drawn flat in two greens like the ones of the anime."""
    size = max(12, round(size / 6) * 6); k = ("leaf", size, tone, blur)
    if k not in G:
        q = 2; s = size * K * q; m = round((blur * 3 + 6) * K) * q; n = round(s * 1.2) + 2 * m; w = round(s * .62) + 2 * m; w += w % 2; n += n % 2; o = np.float32([n / 2 - s * .46, w / 2]); t = np.linspace(0, 1, 60); wide = np.sin(np.pi * t ** .72) ** .9 * .235 * (1 - .18 * t); bend = .05 * np.sin(np.pi * t); P = lambda x, y: np.int32((np.stack([x * s, y * s], 1) + o) * 16); a = np.zeros((w, n), np.float32); C = np.zeros((w, n, 3), np.float32)
        up, dn, mid = P(t, bend - wide), P(t, bend + wide), P(t, bend); full = np.concatenate([up, dn[::-1]]); cv2.fillPoly(a, [full], 1., cv2.LINE_AA, 4); lo, hi = np.zeros_like(a), np.zeros_like(a); cv2.fillPoly(hi, [np.concatenate([up, mid[::-1]])], 1., cv2.LINE_AA, 4); L, D = (np.float32(v) for v in TONES[tone]); C[:] = D; C += (L - D) * hi[..., None]; v = np.zeros_like(a)
        for u in np.linspace(.12, .8, 7):
            i = int(u * 59); j = min(i + 11, 59)
            for sg in (-1, 1): p = np.float32([[t[i], bend[i]], [t[j], bend[j] + sg * wide[j] * .82]]); cv2.polylines(v, [P(p[:, 0], p[:, 1])], False, .55, max(1, round(s * .009)), cv2.LINE_AA, 4)
        st = P(np.linspace(-.13, .97, 40), .05 * np.sin(np.pi * np.clip(np.linspace(-.13, .97, 40), 0, 1))); cv2.polylines(v, [st], False, 1., max(1, round(s * .02)), cv2.LINE_AA, 4); stem = np.zeros_like(a); cv2.polylines(stem, [st], False, 1., max(1, round(s * .02)), cv2.LINE_AA, 4); a = np.maximum(a, stem); C += (np.float32([150, 226, 190]) - C) * (v * .75)[..., None]
        g = np.dstack([C * a[..., None], a]); g = cv2.resize(g, (n // q, w // q), interpolation=cv2.INTER_AREA); G[k] = cv2.GaussianBlur(g, (0, 0), blur * K) if blur else g
    return G[k]


def one(size, tone, blur, turn, flip): return leaf(size, tone, blur), turn, max(abs(np.cos(flip)), .16)


def leaves(L, t):
    for e in L:
        r = np.random.default_rng(e.get("seed", 1)); n, near = e["n"], e.get("near", 0); lo, hi = e.get("size", [38, 105]); y0, y1 = e.get("y", [80, 1500]); v0, v1 = e.get("speed", [520, 1050])
        for i in range(n + near):
            b, y, z, sp, ph, w, tone, fr = r.random(8); tone = int(tone * 4); big = i >= n; born = e["at"] + (e["to"] - e["at"]) * b; u = t - born
            if u < 0 or t < e["at"]: continue
            size, blur = (230 + 190 * z, 9 + 8 * z) if big else (lo + (hi - lo) * z ** 1.6, 1.6 if z < .2 else 0); v = (v0 + (v1 - v0) * sp) * (1.7 if big else .75 + .5 * z); x = -260 + v * u
            if x > 1340: continue
            yy = y0 + (y1 - y0) * y + e.get("rise", -70) * u + (26 + 60 * z) * np.sin(2.6 * u * (1 + .5 * w) + 6.28 * ph); g, turn, fl = one(size, tone, blur, 40 * np.sin(2.1 * u + 6 * ph) + 200 * (w - .5) * u + 360 * ph, 3.6 * (.5 + w) * u + 6.28 * ph); yield "front" if big or fr < e.get("front", .5) else "back", g, x * K, yy * K, 1, turn, .92 if big else 1, 1, fl


def items(L, t, extra=()):
    """What words.put needs of everything that is there at time t: (layer, picture, x, y, scale, turn, strength, squash)."""
    for lay, g, x, y, sc, turn, a, sq, fl in leaves(extra, t):          # a leaf turns over about its own length, so it gets narrower across
        yield lay, squeeze(g, fl), x, y, sc, turn, a, 1
    for i in L:
        n = len(i["chars"]); go = i.get("go", "blow"); lay = i.get("layer", "back"); wind = i.get("wind", 1); tail = {"blow": 1.5 + .03 * n, "fade": i.get("fout", .25), "cut": 0}[go]
        if not i["at"] - 1e-6 <= t < i["to"] + tail: continue
        for k, (ch, x, y, size, b) in enumerate(i["chars"]):
            v = t - b + 1e-6
            if v < 0: continue
            g, late = ink(ch, size, "ink_on" if lay == "front" else "ink"); p = min(v / i.get("write", .2), 1); sc = 1 + .07 * np.exp(-v / .08) + i.get("grow", .006) * v; turn, a, sq = i.get("turn", 0), 1., 1.
            if p < 1: g = g * np.clip((p * 1.16 - late) / .1 + .3, 0, 1)[..., None]
            q = t - i["to"] - .035 * (k if wind > 0 else n - 1 - k)
            if go == "blow" and q > 0:
                e = q / .5; X, Y = x + wind * (90 * e + 330 * e * e), y - 95 * e + 26 * np.sin(5 * e + k)
                if k % 2 == 0 or n < 5:
                    f = q / 1.05
                    if .12 < f < 1: s, turn2, fl = one(size * .42, (k + ord(ch)) % 4, 0, -20 + 160 * f + 50 * k, 5 * f + k); yield lay, squeeze(s, fl), (x + wind * (60 * f + 1050 * f * f)) * K, (y - 230 * f + 50 * np.sin(6 * f + k)) * K, 1, turn2, ease((f - .12) / .15) * ease((1 - f) / .3), 1
                if e >= 1: continue
                a = 1 - ease((e - .15) / .8); turn += wind * (38 + 9 * (k % 3)) * e * e; sc *= 1 - .3 * e; sq = max(np.cos(1.35 * e), .1); x, y = X, Y
            if go == "fade" and q > 0: a = 1 - ease((t - i["to"]) / tail)
            if a > .004: yield lay, g, x * K, y * K, sc, turn, a, sq


def squeeze(g, f):
    """The leaf seen more or less from its edge."""
    h, w = g.shape[:2]; n = max(round(h * f), 3); return g if n >= h - 1 else cv2.resize(g, (w, n), interpolation=cv2.INTER_AREA)


def write(T, text, x, y, size, v, gap=1.02, a=1.):
    """A name written on the picture: v seconds after the brush began; x is the middle."""
    n = len(text)
    for k, ch in enumerate(text):
        u = v - .07 * k
        if u > 0: g, late = ink(ch, size, "ink_on"); g = g * np.clip((min(u / .16, 1) * 1.16 - late) / .1 + .3, 0, 1)[..., None] if u < .16 else g; words.put(T, g, (x + (k - (n - 1) / 2) * size * gap) * K, y * K, 1 + .1 * np.exp(-u / .06), 0, a)
