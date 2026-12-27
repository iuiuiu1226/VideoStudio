"""Lyrics that move like the song's official video: upright mincho columns, one or two characters large, the rest small, falling in, glowing, going out of focus.

An item is one column, row or framed group:
  at, to      out times          x, y   centre of the (first) column, top of the text, as parts of the picture; for rows y is the middle
  text        a string, or a list of columns (first one on the right) or rows
  kind        "col" (default), "row", "type" (rows typed letter by letter), "zh" (translation, one row), "en" (English rows)
  size, big   px of 1080 for the small characters; big: {index: px} for others
  slant       lean of the characters (default .2 for big columns)          step   seconds between characters        dim  time from which it goes out of focus
  frame       "thin" / "violet": a box around it                            turn   [[time, degrees], ...] turns the whole item (upside down: 180)
  drift       px per second that it sinks
"""
import cv2, os, numpy as np
from PIL import Image, ImageDraw, ImageFont

K = int(os.environ.get("SCALE", 1)); W, H = 1080 * K, 1920 * K; FD = os.environ["FONT_DIR"]; NOTO = "/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc"
FONT = {"thin": (FD + "/Shippori-500.ttf", 0), "bold": (FD + "/Shippori-600.ttf", 0), "zh": (NOTO % "SemiBold", 3), "en": ("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", 0), "sans": ("/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf", 0)}
VIOLET = np.array([255, 150, 214], np.float32); SMALL = "っょゃゅぁぃぅぇぉッョャュァィゥェォ"; MARK = "、。"
ease = lambda v: float(np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))); GL = {}


def glyph(c, size, slant, face, glow, flat=False):
    """Premultiplied BGRA picture of one character, sharp and out of focus, centred in a square cell with a margin."""
    key = (c, size, slant, face, glow, flat)
    if key in GL: return GL[key]
    q = 2; s = size * K; m = round(s * .45 + 26 * K); n = round(s + 2 * m); f = ImageFont.truetype(FONT[face][0], round(s * q), index=FONT[face][1]); im = Image.new("L", (n * q, n * q)); d = ImageDraw.Draw(im); o = n * q / 2
    if face in ("en", "sans"): d.text((m * q, o), c, 255, font=f, anchor="ls")
    else:
        dx, dy = (0, 0) if flat else (.12 * s * q, -.1 * s * q) if c in SMALL else (.58 * s * q, -.56 * s * q) if c in MARK else (0, 0); d.text((o + dx, o + dy + .38 * s * q), c, 255, font=f, anchor="ms")
    a = np.array(im, np.float32) / 255
    if slant: a = cv2.warpAffine(a, np.float32([[1, -slant, slant * o], [0, 1, 0]]), a.shape[::-1])
    a = cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA); B = lambda x, r: cv2.GaussianBlur(x, (0, 0), r * K)
    dark = np.clip(B(a, 2.5) * .9 + B(a, 11) * 1.1, 0, .82) if face in ("zh", "thin", "sans") else np.clip(B(a, 3) * .55 + B(a, 11) * .75, 0, .72); vio = np.clip(B(a, 5) * .5 + B(a, 15) * 1.1, 0, .85) * glow; al = lambda t: t[..., None]; out = []
    for core, dk, vi in ((a, dark, vio), (B(a, 2.5 + size * .028) * .9, dark * .45, B(vio, 6) * .8)):
        C = np.zeros((n, n, 3), np.float32); A = dk.copy(); C = C * (1 - al(vi)) + VIOLET * al(vi); A = A * (1 - vi) + vi; C = C * (1 - al(core)) + 255 * al(core); A = A * (1 - core) + core; out.append(np.dstack([C, A]))
    GL[key] = out; return out


def put(Z, g, x, y, a):
    """Lay a premultiplied picture with its middle at x, y (px) on the layer."""
    h = Z.shape[0]; n, w = g.shape[:2]; fx, fy = x - w / 2, y - n / 2; ix, iy = int(np.floor(fx)), int(np.floor(fy)); x0, y0, x1, y1 = max(ix, 0), max(iy, 0), min(ix + w, W), min(iy + n, h)
    if x1 <= x0 or y1 <= y0 or a <= .004: return
    if fx - ix > .02 or fy - iy > .02: g = cv2.warpAffine(g, np.float32([[1, 0, fx - ix], [0, 1, fy - iy]]), (w, n))
    g = g[y0 - iy:y1 - iy, x0 - ix:x1 - ix] * a; v = Z[y0:y1, x0:x1]; v *= 1 - g[..., 3:]; v += g


def layout(i):
    """[(character, size, x, y, face, order)] in px of 1080, relative to the item's x, y."""
    kind = i.get("kind", "col"); T = i["text"] if isinstance(i["text"], list) else [i["text"]]; out = []; k = 0; s0 = i["size"]; big = {int(a): b for a, b in i.get("big", {}).items()}; face = i.get("face", "bold" if big or s0 > 100 else "thin")
    if kind == "col":
        gap = i.get("gap", s0 * 1.42); lead = i.get("lead", 1.06)
        for c, t in enumerate(T):
            y = 0
            for ch in t: s = big.get(k, s0); out.append((ch, s, -c * gap, y + s * lead / 2, face, k)); y += s * lead * (.62 if ch in MARK else 1); k += 1
    elif kind in ("row", "type"):
        for r, t in enumerate(T):
            for n, ch in enumerate(t): out.append((ch, s0, s0 * (.5 + n * 1.02), r * s0 * 1.45, face, k)); k += 1
    elif kind == "zh":
        pace = s0 * 1.14
        for r, t in enumerate(T):
            for n, ch in enumerate(t): out.append((ch, s0, (n - (len(t) - 1) / 2) * pace, r * s0 * 1.4, "zh", k)); k += 1
    else:
        face = i.get("face", "en"); f = ImageFont.truetype(FONT[face][0], 200)
        for r, t in enumerate(T):
            tot = f.getlength(t) / 200 * s0; x = -tot / 2
            for n, ch in enumerate(t):
                if ch != " ": out.append((ch, s0, x + f.getlength(t[:n]) / 200 * s0, r * s0 * 1.25, face, k))
                k += 1
    return out


def draw(im, items, t):
    for i in items:
        if not i["at"] - .001 <= t < i["to"]: continue
        L = i.setdefault("_l", layout(i)); kind = i.get("kind", "col"); big = bool(i.get("big")); slant = i.get("slant", .2 if big else 0); glow = i.get("glow", 1 if big else .35 if kind == "en" else 0); step = i.get("step", .07 if kind in ("col", "type") else .012); u = t - i["at"] + 1 / 60; left = i["to"] - t; go = 1 - ease(left / i.get("out", .3)); foc = ease((t - i["dim"]) / .35) if "dim" in i else 0
        layer = np.zeros((H, W, 4), np.float32) if i.get("turn") else None; ox, oy = i["x"] * W, i["y"] * H; dy = i.get("drift", 0) * u; items_px = []
        for ch, s, x, y, face, k in L:
            v = u - (k * step if kind != "en" else (k * 7919 % 13) / 13 * .5)
            if v <= 0 or ch in " 　": continue
            if kind == "type": e, fall, blur = 1, 0, 0
            elif kind in ("zh", "en"): e, fall, blur = ease(v / .25), 0, 1 - ease(v / .3)
            else: e, fall, blur = ease(v / .13), -(s * .32 + 16) * np.exp(-v / .075), 1 - ease(v / .24)
            blur = max(blur, go, foc); a = e * (1 - go) * (1 - .38 * foc); g = glyph(ch, s, slant if face in ("thin", "bold") else 0, face, glow, kind != "col"); g = g[0] if blur < .02 else g[1] if blur > .98 else g[0] * (1 - blur) + g[1] * blur; px, py = ox + x * K, oy + (y + fall + dy) * K
            if face in ("en", "sans"): m = round(s * K * .45 + 26 * K); px += g.shape[1] / 2 - m
            items_px.append((g, px, py, a))
        if kind == "type" and go < .5 and L:
            k = min(int(u / step), len(L) - 1); ch, s, x, y, face, _ = L[k]
            if u < len(L) * step + .5 and (t * 3 % 1 < .6 or u < len(L) * step): items_px.append((glyph("_", s, 0, "en", 0)[0], ox + (x + s * .55) * K + s * K * .2, oy + (y + dy + s * .3) * K, 1))
        box = None
        if i.get("frame"):
            X = [x for _, _, x, _, _, _ in L]; Y = [y for _, _, _, y, _, _ in L]; s = i["size"]; p = s * .72; a = ease(u / .3) * (1 - go) * (.75 if i["frame"] == "thin" else .95); w, h = max(X) - min(X) + 2 * p, max(Y) - min(Y) + 2 * p + s * .15; q = 6 * K; b = np.zeros((round(h * K) + 2 * q + 2, round(w * K) + 2 * q + 2, 4), np.float32); th = max(1, round(1.6 * K)); fill = VIOLET * .42 if i["frame"] == "violet" else np.zeros(3); fa = .5 if i["frame"] == "violet" else .22
            b[q:-q, q:-q, :3] = fill * fa; b[q:-q, q:-q, 3] = fa; l = np.zeros(b.shape[:2], np.float32); cv2.rectangle(l, (q, q), (b.shape[1] - q - 1, b.shape[0] - q - 1), 1, th); b = b * (1 - l[..., None]) + np.float32([255, 255, 255, 1]) * l[..., None]; box = (b, ox + (max(X) + min(X)) / 2 * K, oy + ((max(Y) + min(Y)) / 2 + dy) * K, a)
        P = ([box] if box else []) + items_px
        if layer is None:
            if not P: continue
            y0 = max(0, int(min(q[2] - q[0].shape[0] / 2 for q in P)) - 2); y1 = min(H, int(max(q[2] + q[0].shape[0] / 2 for q in P)) + 3)
            if y1 <= y0: continue
            Z = np.zeros((y1 - y0, W, 4), np.float32)
            for g, px, py, a in P: put(Z, g, px, py - y0, a)
            r = im[y0:y1]; r[:] = np.clip(r * (1 - Z[..., 3:]) + Z[..., :3] + .5, 0, 255).astype(np.uint8)
        else:
            for g, px, py, a in P: put(layer, g, px, py, a)
            q = i["turn"]; ang = q[0][1]
            for (ta, da), (tb, db) in zip(q, q[1:] + [[1e9, q[-1][1]]]):
                if t >= ta: ang = da if tb == 1e9 else da + (db - da) * ease((t - (tb - .22)) / .22)
            cx, cy = (box[1], box[2]) if box else (ox, oy + (min(l[3] for l in L) + max(l[3] for l in L)) / 2 * K); M = cv2.getRotationMatrix2D((cx, cy), ang, 1); layer = cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_LINEAR); im[:] = np.clip(im * (1 - layer[..., 3:]) + layer[..., :3] + .5, 0, 255).astype(np.uint8)
    return im
