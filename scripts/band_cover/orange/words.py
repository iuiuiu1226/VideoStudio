"""Lyrics, spoken lines and the title as picture layers. Text items: {"at": s, "to": s, "style": name, "text": [..lines..], "x": 0-1, "y": 0-1}; "cut": the title is there from its first picture, a film line until its last"""
import cv2, os, numpy as np
from PIL import Image, ImageDraw, ImageFont

K = int(os.environ.get("SCALE", 1)); W, H, Q = 1080 * K, 1920 * K, 2
ROUND = os.environ.get("ROUND_FONT", "Huninn.ttf"); BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
ORANGE, WHITE, PINK, BLUE, INK = ((255, 214, 92), (255, 122, 24)), ((255, 255, 255), (255, 255, 255)), ((255, 236, 244), (255, 120, 178)), ((226, 250, 255), (74, 178, 255)), (28, 16, 12)
# per line: font, face index, size, fill (top, bottom), outline px, extra weight px, slant
STYLE = {"lyric": [(ROUND, 0, 74, ORANGE, 7, 1.6, 0), (ROUND, 0, 42, WHITE, 5, .6, 0)],
         "crowd": [(BLACK, 3, 86, WHITE, 9, 0, .12), (BLACK, 3, 44, WHITE, 6, 0, .12)], "band": [(BLACK, 3, 118, BLUE, 11, 0, .12), (BLACK, 3, 44, WHITE, 6, 0, .12)], "singer": [(BLACK, 3, 124, PINK, 11, 0, .12)],
         "band_long": [(BLACK, 3, 78, BLUE, 9, 0, .12), (BLACK, 3, 44, WHITE, 6, 0, .12)],
         "film": [(ROUND, 0, 68, WHITE, 7, 1.4, 0)],
         "note": [(BLACK, 3, 74, WHITE, 8, 0, .12), (BLACK, 3, 108, PINK, 10, 0, .12)],
         "title": [(ROUND, 0, 60, WHITE, 6, 1.1, 0), (ROUND, 0, 152, ORANGE, 12, 3.4, 0), (ROUND, 0, 60, WHITE, 6, 1.1, 0)]}
STYLE = {k: [(f, i, z * K, c, o * K, w * K, s) for f, i, z, c, o, w, s in v] for k, v in STYLE.items()}


def line(t, s):
    path, ix, size, (a, b), out, fat, slant = s; f = ImageFont.truetype(path, round(size * Q), index=ix); x0, y0, x1, y1 = f.getbbox(t, stroke_width=0); fit = 840 * K * Q / (x1 - x0)  # keep clear of the sides that Instagram trims
    if fit < 1: return line(t, (path, ix, int(size * fit), (a, b), out, fat, slant))
    p = round((out + fat + 14 * K) * Q); w, h = x1 - x0 + 2 * p, round(size * Q * 1.25) + 2 * p
    def mask(k): m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((p - x0, p), t, 255, font=f, stroke_width=round(k * Q)); return np.array(m, np.float32) / 255
    core, edge = mask(fat), mask(fat + out); g = np.clip((np.arange(h) - p - .2 * size * Q) / (.85 * size * Q), 0, 1)[:, None, None]; col = np.array(a)[None, None] * (1 - g) + np.array(b)[None, None] * g
    glow = cv2.GaussianBlur(edge, (0, 0), 7 * Q * K) * .55; A = 1 - (1 - glow) * (1 - edge); C = np.broadcast_to(np.array(INK, np.float32), (h, w, 3)) * (1 - core[..., None]) + col * core[..., None]; L = np.dstack([C * A[..., None], A]).astype(np.float32)
    if slant: e = round(slant * h); L = cv2.warpAffine(L, np.float32([[1, -slant, e], [0, 1, 0]]), (w + e, h), flags=cv2.INTER_LINEAR)
    return cv2.resize(L, (L.shape[1] // Q, L.shape[0] // Q), interpolation=cv2.INTER_AREA), size


def block(style, text):
    R = [line(t, s) for t, s in zip(text, STYLE[style])]; w = max(r.shape[1] for r, _ in R); y = 0; put = []
    for r, size in R: put.append((r, y)); y += round(size * 1.32)
    h = max(a + r.shape[0] for r, a in put); out = np.zeros((h, w, 4), np.float32)
    for r, a in put: x = (w - r.shape[1]) // 2; v = out[a:a + r.shape[0], x:x + r.shape[1]]; v[:] = r + v * (1 - r[..., 3:])
    return out[..., [2, 1, 0, 3]]


CACHE = {}


def draw(im, items, t):
    for k, i in enumerate(items):
        if not i["at"] <= t < i["to"]: continue
        L = CACHE.setdefault(k, block(i["style"], i["text"])); u, v = t - i["at"], 9 if i.get("cut") and i["style"] == "film" else i["to"] - t; on = i["at"] and not (i.get("cut") and i["style"] == "title"); pop = i["style"] in ("crowd", "singer", "band", "band_long", "note"); a = min(1, (u + 1 / 30) / .16) if on and not pop else 1; a = min(a, v / (.1 if pop else .22)); s = 1 + .22 * np.exp(-u / .045) if pop else 1; dy = 0 if pop or not on else 14 * K * np.exp(-u / .07)
        h, w = L.shape[:2]; M = np.float32([[s, 0, i.get("x", .5) * W - s * w / 2], [0, s, i["y"] * H - s * h / 2 + dy]]); y0, y1 = max(0, int(M[1, 2]) - 2), min(H, int(M[1, 2] + s * h) + 3); M[1, 2] -= y0
        z = cv2.warpAffine(L, M, (W, y1 - y0), flags=cv2.INTER_LINEAR) * max(0, a); r = im[y0:y1].astype(np.float32); im[y0:y1] = np.clip(r * (1 - z[..., 3:]) + z[..., :3], 0, 255).astype(np.uint8)
    return im
