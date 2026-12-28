"""Where the singer's head (pink wig) is in every picture of the close film.      usage: track_head.py FILM.mp4 PEOPLE.mp4 OUT.npy
OUT: x, y (parts of the picture; y is the middle of the hair above the face), found (0/1), one row per picture at 30 fps."""
import cv2, numpy as np, sys
from scipy.ndimage import median_filter

c, m = cv2.VideoCapture(sys.argv[1]), cv2.VideoCapture(sys.argv[2]); n = min(int(c.get(7)), int(m.get(7))); R = np.zeros((n, 3)); W, H = 360, 640; last = None
for k in range(n):
    f = cv2.resize(c.read()[1], (W, H), interpolation=cv2.INTER_AREA); a = cv2.resize(m.read()[1][..., 0], (W, H), interpolation=cv2.INTER_AREA); h, s, v = cv2.split(cv2.cvtColor(f, cv2.COLOR_BGR2HSV)); q = ((((h > 155) | (h < 5)) & (s > 60) & (v > 90)) & (a > 120)).astype(np.uint8); q = cv2.morphologyEx(cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); N, _, st, ce = cv2.connectedComponentsWithStats(q); best = None
    for j in range(1, N):
        x, y, w, hh, ar = st[j]
        if ar < 60 or y > .7 * H: continue
        d = 0 if last is None else np.hypot(ce[j][0] - last[0], y + w * .45 - last[1]); sc = ar / (1 + d / 60)
        if best is None or sc > best[0]: top = q[y:y + max(int(hh * .4), 4), x:x + w]; xs = np.nonzero(top)[1]; best = (sc, x + xs.mean(), y + min(w, hh) * .45)
    if best: last = best[1:]; R[k] = best[1] / W, best[2] / H, 1
ok = R[:, 2] > 0; i = np.arange(n)
for j in (0, 1): R[:, j] = median_filter(np.interp(i, i[ok], R[ok, j]), 7, mode="nearest")
np.save(sys.argv[3], R); print("found in", int(ok.sum()), "of", n); gaps = np.flatnonzero(np.diff(np.r_[1, ok, 1].astype(int))); print("missing:", [(round(a / 30, 1), round(b / 30, 1)) for a, b in zip(gaps[::2], gaps[1::2]) if b - a > 9])
