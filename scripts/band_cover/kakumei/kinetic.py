"""Lyrics as big white mincho characters that arrive as they are sung (the way of the band's reference reel): no colour, one phrase at a time.

An item (seconds of the film, px of 1080x1920):
  at, to     when it is there               layer   "back" (behind the people) or "front"
  chars      [[character, x, y, size, second it is sung, how it arrives, width(, degrees it is turned)], ...]    width: 1 as drawn, .7 narrow (the character looks taller)
             arrives: slit (a thin line opens into the character), ghost (grey twin first), slam (from far too large), soak (out of a blur), strips (slices slide together)
  go         slit, strips, tilt, soak, cut: how it leaves, in `fout` seconds
  outline    seconds at which the characters are only an outline for two pictures
  cast       [x, y, px per second]: a dark twin behind, that slowly moves away       lines  [[x0, y0, x1, y1, second it is drawn], ...] hairlines       grow, drift, wave: as in words.py
"""
import cv2, numpy as np
import words
from words import K, ease, glyph

words.STYLE.update(kin=dict(face="mincho", fill="#ffffff", shade=.62), kin_line=dict(face="mincho", line=["#ffffff", 3.5], shade=.4), kin_grey=dict(face="mincho", fill="#8d8896", fa=.75, shade=.3), kin_dark=dict(face="mincho", fill="#0e0914", fa=.62, shade=0), small_jp=dict(face="mincho", fill="#ffffff", shade=1.), small_zh=dict(face="serif_zh", fill="#ffffff", shade=1.))
words.FONT.setdefault("serif_zh", ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 3)); SL = {}


def sliced(g, v, key):
    """The glyph in slices, pushed sideways by up to v (0 whole, 1 torn apart)."""
    if v < .02: return g
    k = (key, round(v * 24))
    if k not in SL:
        n = g.shape[0]; r = np.random.default_rng(ord(key[0])); m = round(n * .5); o = np.zeros((n, n + 2 * m, 4), np.float32); cut = np.sort(r.integers(round(n * .15), round(n * .85), 7)); cut = [0, *cut, n]
        for i in range(len(cut) - 1): d = round((1 if i % 2 else -1) * r.uniform(.35, 1) * v * m * .9); o[cut[i]:cut[i + 1], m + d:m + d + n] = g[cut[i]:cut[i + 1]]
        SL[k] = o
    return SL[k]


def hair(x0, y0, x1, y1): return np.full((max(round(abs(y1 - y0) * K), max(round(1.6 * K), 1)), max(round(abs(x1 - x0) * K), max(round(1.6 * K), 1)), 4), (190, 190, 190, .75), np.float32)


def items(L, t):
    """What words.put needs of every character that is there at time t: (layer, picture, x, y, scale, turn, strength, squash)."""
    for i in L:
        if not i["at"] - 1e-6 <= t < i["to"] - 1e-6: continue
        lay = i.get("layer", "back"); fo = i.get("fout", .16); go = i.get("go", "slit"); q = 0 if go == "cut" else 1 - float(np.clip((i["to"] - t) / fo, 0, 1)); u = t - i["at"]; line = any(b - 1e-6 <= t < b + .066 for b in i.get("outline", [])); g_ = 1 + i.get("grow", 0) * u; dx, dy = [d * u for d in i.get("drift", (0, 0))]
        X = [c[1] for c in i["chars"]]; Y = [c[2] for c in i["chars"]]; mx, my = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2; last = max(c[4] for c in i["chars"])
        for x0, y0, x1, y1, b in i.get("lines", []):
            if t < b: continue
            e = 1 - np.exp(-(t - b) / .07); a, c = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e; yield lay, hair(x0, y0, a, c), ((x0 + a) / 2 + dx) * K, ((y0 + c) / 2 + dy) * K, 1, 0, 1 - q, 1
        for k, (ch, x, y, size, b, how, wide, *more) in enumerate(i["chars"]):
            v = t - b + 1e-6
            if v < 0: continue
            x, y = (mx + (x - mx) * g_ + dx), (my + (y - my) * g_ + dy); e = float(np.exp(-v / .055)); sc = g_ / 1; sq = wide; tear = 0.; a = 1.; st = "kin_line" if line else "kin"; turn = more[0] if more else 0
            if "wave" in i: h, f_, p_ = i["wave"]; y += h * np.sin(2 * np.pi * f_ * t + k * p_); turn += h * .12 * np.cos(2 * np.pi * f_ * t + k * p_)
            if how == "slit": sq = wide * max(1 - 1.02 * np.exp(-v / .045), .035); sc *= 1 + .3 * e; st = "kin_grey" if v < .034 else st
            if how == "slam": sc *= 1 + 1.7 * float(np.exp(-v / .06)); a = min(1, .35 + v / .12)
            if how == "strips": tear = float(np.exp(-v / .05)); a = min(1, .5 + v / .1)
            if how == "ghost":
                if v < .1: yield lay, glyph(ch, size, "kin_grey"), (x + size * .05) * K, (y + size * .09) * K, sc, turn, .8, sq
                if v < .034: continue
                y -= size * .05 * e; a = min(1, .55 + v / .15)
            if how == "soak": s = float(np.clip(v / .3, 0, 1)); a = ease(s * 1.15); sc *= 1.12 - .12 * ease(s)
            if q > 0:
                if go == "slit": sq *= max(1 - q ** .6, .03); sc *= 1 + .25 * q; a *= 1 - max(q - .75, 0) * 4
                if go == "strips": tear = max(tear, q ** 1.4); a *= 1 - ease((q - .35) / .65)
                if go == "tilt": turn -= 34 * q * q; x -= 700 * q * q; y += 420 * q * q; a *= 1 - ease((q - .5) / .5)
                if go == "soak": a *= 1 - ease(q)
            if "cast" in i and not line:
                cx, cy, vel = i["cast"]; f = 1 + vel * max(t - last, 0) / max(np.hypot(cx, cy), 1); w = min(1, v / .12) * (1 - q); lag = sc * (1.06 if how == "slam" and v < .25 else 1); yield lay, glyph(ch, size, "kin_dark"), (x + cx * f) * K, (y + cy * f) * K, lag, turn, w, sq
            p = glyph(ch, size, st); r = 0
            if how == "soak" and v < .3: r = round((1 - v / .3) * 5); 
            if go == "soak" and q > 0: r = max(r, round(q * 5))
            if r: key = (ch, size, st, r); SL.setdefault(key, cv2.GaussianBlur(p, (0, 0), size * .011 * r * K)); p = SL[key]
            yield lay, sliced(p, tear, (ch, size, st)), x * K, y * K, sc, turn, a, sq
