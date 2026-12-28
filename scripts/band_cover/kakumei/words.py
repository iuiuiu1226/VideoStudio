"""Lettering like the song's lyric film with the anime: big characters that stand behind the performers, circle them, or lie on paper charms.

An item (times in seconds of the film, lengths in px of 1080x1920):
  at, to     when it is there                      layer  "back" (behind the people), "front", or "ring" (each character by its depth)
  chars      [[character, x, y, size, turn in degrees, seconds after `at`, style name], ...]    "slip:文字" is a paper charm, size = its height
  head       1: x, y count from the singer's head, which the whole group follows
  come, go   how characters arrive (pop slam drop rise left right spin flick fade cut) and leave (fade fly sink cut); fin, fout: seconds
  grow       size gained per second     drift  [x, y] per second     sway  [degrees, turns per second] for charms     wave  [px, per second, step between characters]
  ring       {text, times, cx, cy, rx, ry, speed, size, style}: the character that is sung passes in front, the others circle behind
STYLE: see plan.py; keys of a style: face, fill (one colour, or a list from top to bottom), fa, line [colour, px], line2, glow [colour, px, strength], dots [colour, px], cast [x, y, colour], split px, shade, wear
"""
import cv2, os, numpy as np
from PIL import Image, ImageDraw, ImageFont

K = float(os.environ.get("SCALE", 1)); W, H = round(1080 * K), round(1920 * K); FD = os.environ["FONT_DIR"]
FONT = {"pop": ("DelaGothicOne_400Regular.ttf", 0), "sharp": ("ReggaeOne_400Regular.ttf", 0), "rock": ("RocknRollOne_400Regular.ttf", 0), "mincho": ("ShipporiMinchoB1_800ExtraBold.ttf", 0), "thin": ("ShipporiMinchoB1_600SemiBold.ttf", 0), "brush": ("YujiBoku_400Regular.ttf", 0), "deco": ("KaiseiDecol_700Bold.ttf", 0), "zh": ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 3), "small": ("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 0)}
STYLE, GL = {}, {}; ease = lambda v: float(np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)))
bgr = lambda c: np.float32([int(c[i:i + 2], 16) for i in (5, 3, 1)]); al = lambda a: a[..., None]
font = lambda face, px: ImageFont.truetype(os.path.join(FD, FONT[face][0]), max(1, round(px)), index=FONT[face][1])
B = lambda x, r: cv2.GaussianBlur(x, (0, 0), max(r * K, .3))


def mask(c, s, face, n, q=2):
    im = Image.new("L", (n * q, n * q)); f = font(face, s * q); d = ImageDraw.Draw(im); x0, y0, x1, y1 = d.textbbox((0, 0), c, font=f, anchor="ms"); small = c in "っょゃゅぁぃぅぇぉッョャュァィゥェォ…、。"
    o = n * q / 2; d.text((o, o + .38 * s * q) if small or face in ("zh", "serif_zh") else (o - (x0 + x1) / 2, o - (y0 + y1) / 2 * .8 + .38 * s * q * .2), c, 255, font=f, anchor="ms"); return np.array(im, np.float32) / 255


def fat(a, px):
    """The shape grown by px on all sides."""
    d = cv2.distanceTransform((a < .5).astype(np.uint8), cv2.DIST_L2, 5); return np.maximum(a, np.clip(px + .5 - d, 0, 1))


def slip(text, h):
    """A yellow paper charm like the ones on the band's heads: red frame, brush letters, a seal."""
    s = h * K; w = s * .3; m = round(26 * K); q = 2; n, k = round(s) + 2 * m, round(w) + 2 * m; X = lambda v: v * q; im = Image.new("RGB", (k * q, n * q), (236, 214, 120)); d = ImageDraw.Draw(im); red = (176, 22, 26); rng = np.random.default_rng(len(text) * 7 + ord(text[0]))
    for i, g in ((.055, .018), (.095, .007)): d.rectangle([X(m + w * i), X(m + w * i), X(m + w - w * i), X(m + s - w * i)], outline=red, width=max(1, round(X(w * g * 1.3))))
    c = min(.6 * w, .8 * s / (len(text) + .4)); f = font("brush", X(c * 1.12)); y = m + (s - c * len(text)) / 2 + c / 2 - w * .06
    for ch in text: x0, y0, x1, y1 = d.textbbox((0, 0), ch, font=f, anchor="mm"); d.text((X(m + w / 2) - (x0 + x1) / 2, X(y) - (y0 + y1) / 2 * .7), ch, red, font=f, anchor="mm"); y += c
    r = w * .1; d.rectangle([X(m + w * .5 - r), X(m + s - w * .36), X(m + w * .5 + r), X(m + s - w * .36 + 2 * r)], fill=red); a = np.array(im, np.float32)[..., ::-1]; a = cv2.resize(a, (k, n), interpolation=cv2.INTER_AREA)
    a *= al(cv2.resize(rng.normal(1, .06, (max(n // 9, 2), max(k // 9, 2))).astype(np.float32), (k, n), interpolation=cv2.INTER_CUBIC)); p = np.zeros((n, k), np.float32); p[m:n - m, m:k - m] = 1; sh = np.clip(B(p, 9) * .55, 0, 1); g = np.zeros((n, k, 4), np.float32); g[..., :3] = np.clip(a, 0, 255) * al(p); g[..., 3] = np.maximum(p, sh); return g


def glyph(c, size, name):
    """Picture of one character, colours already multiplied by how solid they are (light has colour and no solidity)."""
    key = (c, round(size), name)
    if key in GL: return GL[key]
    if c.startswith("slip:"): GL[key] = slip(c[5:], size); return GL[key]
    S = STYLE[name]; s = size * K; m = round(s * .22 + (34 + (S["glow"][1] * 1.6 if "glow" in S else 0)) * K); n = round(s * 1.1) + 2 * m; q = 2 if s < 330 else 1; big = mask(c, s, S["face"], n, q); small = lambda a: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA) if q > 1 else a
    if S.get("wear"): r = np.random.default_rng(ord(c)); v = cv2.resize(r.random((max(int(n / K / 7), 4),) * 2).astype(np.float32), (n * q, n * q), interpolation=cv2.INTER_CUBIC); big = big * np.clip((v - S["wear"]) * 9 + .5, 0, 1)
    a = small(big); C = np.zeros((n, n, 3), np.float32); A = np.zeros((n, n), np.float32); y = np.clip((np.arange(n) - m) / max(n - 2 * m, 1), 0, 1)
    def over(sh, col, al_=1.):
        nonlocal C, A
        v = sh * al_; C = C * (1 - al(v)) + col * al(v); A = A * (1 - v) + v
    out = max([S[k][1] for k in ("line", "line2") if k in S] + [0]); body = small(fat(big, out * K * q)) if out else a
    if S.get("shade", .5): A = np.clip(B(body, 4) * .6 + B(body, 14) * .7, 0, 1) * S.get("shade", .5)
    if "cast" in S:
        x, yy, col = S["cast"]; N = max(int(max(abs(x), abs(yy)) * K), 1); u = np.zeros_like(a)
        for i in range(1, N + 1): u = np.maximum(u, cv2.warpAffine(body, np.float32([[1, 0, x * K * i / N], [0, 1, yy * K * i / N]]), (n, n)))
        over(u, bgr(col))
    if "glow" in S: col, r, k = S["glow"]; src = np.clip(body - a * (0 if S.get("fill") else .75), 0, 1) if out and not S.get("fill") else body; C = C + bgr(col) * al(np.clip(B(src, r * .3) * .7 + B(src, r) * 1.1, 0, 1.2) * k)
    if "line2" in S: over(small(fat(big, S["line2"][1] * K * q)), bgr(S["line2"][0]))
    if "line" in S: w = S["line"][1]; o = small(fat(big, w * K * q)); over(np.clip(o - (0 if S.get("fill") else small(np.clip(big, 0, 1)) * .98), 0, 1), bgr(S["line"][0]))
    if S.get("split"):
        p = S["split"] * K
        for dx, col in ((-p, "#00f0ff"), (p, "#ff1060")): over(cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, 0]]), (n, n)), bgr(col), .85)
    if S.get("fill"):
        f = [bgr(v) for v in ([S["fill"]] if isinstance(S["fill"], str) else S["fill"])]; col = f[0] if len(f) == 1 else np.stack([np.interp(y, np.linspace(0, 1, len(f)), [v[i] for v in f]) for i in range(3)], -1).astype(np.float32)[:, None]
        if "dots" in S: cd, p = bgr(S["dots"][0]), S["dots"][1] * K; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); u, v = (xx + yy) / p, (xx - yy) / p; r = np.hypot(u - np.round(u), v - np.round(v)); d = np.clip((.16 + .5 * y[:, None] - r) * p * .7 + .5, 0, 1); col = col * (1 - al(d)) + cd * al(d)
        over(a, col, S.get("fa", 1))
    GL[key] = np.dstack([C, A]).astype(np.float32); return GL[key]


def put(T, g, x, y, sc=1., turn=0., a=1., squash=1.):
    """Lay a glyph on picture T (float, colours) with its middle at x, y."""
    if a <= .004 or sc <= .01: return
    h, w = g.shape[:2]; c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); M = np.float32([[c * sc * squash, -s * sc], [s * sc * squash, c * sc]]); bw, bh = np.abs(M) @ np.float32([w, h]); x0, y0 = max(int(np.floor(x - bw / 2)), 0), max(int(np.floor(y - bh / 2)), 0); x1, y1 = min(int(np.ceil(x + bw / 2)) + 1, T.shape[1]), min(int(np.ceil(y + bh / 2)) + 1, T.shape[0])
    if x1 <= x0 or y1 <= y0: return
    o = np.float32([x - x0, y - y0]) - M @ np.float32([(w - 1) / 2, (h - 1) / 2]); p = cv2.warpAffine(g, np.c_[M, o], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR if sc > .6 else cv2.INTER_AREA) * a; r = T[y0:y1, x0:x1]; r *= 1 - p[..., 3:]; r += p[..., :3]


def arrive(how, v, fin, size):
    """x, y, scale, turn, strength of a character v seconds after it is due."""
    e = np.exp(-v / (fin / 3)); a = ease((v + .02) / (fin * .5))
    return {"pop": (0, 0, 1 + .22 * np.sin(min(v / fin, 1) * np.pi) - .7 * e, 0, a), "slam": (0, 0, 1 + 1.3 * e, 0, a), "drop": (0, -size * .7 * e, 1, 0, a), "rise": (0, size * .6 * e, 1, 0, a), "left": (-420 * e, 0, 1, 0, a), "right": (420 * e, 0, 1, 0, a), "spin": (0, 0, 1 - .5 * e, -150 * e, a), "flick": (0, 0, 1, 0, 1 if v > .2 else (1, .15, .85, .25, 1, .5)[min(int(v / .2 * 6), 5)]), "fade": (0, 0, 1, 0, ease(v / fin)), "cut": (0, 0, 1, 0, 1)}[how]


def items(L, t, head):
    """Every character that is there at time t: (depth, glyph, x, y, scale, turn, strength, squash)."""
    for i in L:
        if not i["at"] - 1e-6 <= t < i["to"] - 1e-6: continue
        u = t - i["at"]; left = i["to"] - t; fo = i.get("fout", .18); q = 1 - ease(left / fo) if fo else 0; go = i.get("go", "fade"); ox, oy = head(t, i.get("smooth", .5)) if i.get("head") else (0, 0)
        if "lim" in i: ox = np.clip(ox, *i["lim"])
        if "ring" in i:
            r = i["ring"]
            for k, ch in enumerate(r["text"]):
                if ch == " ": continue
                p = np.pi / 2 + r["speed"] * (t - r["times"][k]); d = np.sin(p)
                if not -1.35 < p - np.pi / 2 < 4.4: continue
                sc = .62 + .38 * (d + 1) / 2; e = ease((p - np.pi / 2 + 1.35) / .35) * ease((4.4 - p + np.pi / 2) / .5); st = r["style"][r["mark"].count(ch) > 0] if isinstance(r["style"], list) else r["style"]; yield ("front" if d > 0 else "back"), glyph(ch, r["size"], st), (ox + r["cx"] + r["rx"] * np.cos(p)) * K, (oy + r["cy"] + r["ry"] * d) * K, sc, 9 * np.cos(p), e * (1 - q) * (.72 + .28 * (d + 1) / 2), 1
            continue
        X = [c[1] for c in i["chars"]]; Y = [c[2] for c in i["chars"]]; cx, cy = (max(X) + min(X)) / 2, (max(Y) + min(Y)) / 2; g = 1 + i.get("grow", 0) * u; dx, dy = i.get("drift", (0, 0))
        for k, (ch, x, y, size, turn, wait, st) in enumerate(i["chars"]):
            v = u - wait
            if v < -1e-6: continue
            ax, ay, sc, at_, a = arrive(i.get("come", "pop"), v, i.get("fin", .16), size); sq = 1
            if "sway" in i: at_ += i["sway"][0] * np.sin(2 * np.pi * i["sway"][1] * t + k * 1.7); sq = 1 - .22 * (1 + np.sin(2 * np.pi * i["sway"][1] * .8 * t + k * 2.3)) / 2
            if "wave" in i: ay += i["wave"][0] * np.sin(2 * np.pi * i["wave"][1] * t + k * i["wave"][2])
            if go == "fly": sc *= 1 + .6 * q
            if go == "sink": ay += 120 * q * q
            yield i.get("layer", "back"), glyph(ch, size, st), (ox + cx + (x - cx) * g + dx * u + ax) * K, (oy + cy + (y - cy) * g + dy * u + ay) * K, sc * g, turn + at_, a * (1 - q) * i.get("op", 1), sq


def lifted(T, L, t, y, size, style="zh"):
    """A spoken line [from, to, text, from when it is sucked up]: its characters fly up to the saucer one after the other."""
    for a, b, text, up in L:
        if up is None or t < up: zh(T, [[a, b if up is None else 1e9, text]], t, y, size, style); continue
        own = text.isascii(); w = [font(STYLE[style]["face"], size * 4).getlength(c) / 4 if own else size * 1.08 for c in text]; N = len(text)
        for n, ch in enumerate(text):
            v = np.clip((t - up - .2 * abs(n - (N - 1) / 2) / (N / 2)) / .42, 0, 1); x = 540 - sum(w) / 2 + sum(w[:n]) + w[n] / 2; e = v ** 2.2
            if ch != " " and v < 1: put(T, glyph(ch, size, style), (x + (540 - x) * e) * K, (y + (230 - y) * e) * K, 1 - .6 * e, (40 if n % 2 else -40) * e, 1 - ease((v - .8) / .2))


def zh(T, L, t, y=1468, size=46, style="zh"):
    """A small line (the translation, or the words of the song above it), always in the same place."""
    for a, b, text in L:
        if not a - 1e-6 <= t < b - 1e-6: continue
        e = ease((t - a + .03) / .14) * ease((b - t) / .12); rows = text.split("\n")
        for r, row in enumerate(rows):
            own = row.isascii(); w = [font(STYLE[style]["face"], size * 4).getlength(c) / 4 if own else size * 1.08 for c in row]          # Latin letters keep the widths of the font
            for n, ch in enumerate(row):
                if ch != " ": put(T, glyph(ch, size, style), (540 - sum(w) / 2 + sum(w[:n]) + w[n] / 2) * K, (y + (r - (len(rows) - 1) / 2) * size * 1.36) * K, 1, 0, e)
