"""How the room moves in a stretch of a handheld film, so that something can be stood in it.      usage: track.py FILM.mp4 PEOPLE.mp4 FROM TO REF OUT.json      (seconds; REF: the picture the place is measured in)
OUT.json: {"first": n, "m": [[a, b, tx, ty], ...]}: x' = a x - b y + tx, y' = b x + a y + ty takes a point of the film from picture REF to picture n, n + 1, ... The people do not count, nor the ceiling and the floor, which are nearer than the wall behind the band (PEOPLE: film of matte.py)."""
import cv2, json, numpy as np, sys

film, who, a, b, ref, out = sys.argv[1:7]; a, b, ref = (round(float(v) * 30) for v in (a, b, ref)); c, w = cv2.VideoCapture(film), cv2.VideoCapture(who); c.set(1, a); w.set(1, a); G = []
for _ in range(a, b):
    f = cv2.cvtColor(c.read()[1], cv2.COLOR_BGR2GRAY); s = 720 / f.shape[1]; g = cv2.createCLAHE(3, (8, 8)).apply(cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)); m = cv2.resize(w.read()[1][..., 0], g.shape[::-1]); G.append((g, 255 - cv2.dilate((m > 40).astype(np.uint8) * 255, np.ones((41, 41)))))


def step(i, j):
    """Movement from picture i to j."""
    (p, mp), (q, _) = G[i], G[j]; mp = mp.copy(); mp[int(len(mp) * .64):] = 0; mp[:int(len(mp) * .3)] = 0; x = cv2.goodFeaturesToTrack(p, 900, .004, 7, mask=mp); y, ok, _ = cv2.calcOpticalFlowPyrLK(p, q, x, None, winSize=(31, 31), maxLevel=5); z, ok2, _ = cv2.calcOpticalFlowPyrLK(q, p, y, None, winSize=(31, 31), maxLevel=5)
    good = (ok[:, 0] & ok2[:, 0]).astype(bool) & (np.abs(x - z).max((1, 2)) < 1.); M, inl = cv2.estimateAffinePartial2D(x[good], y[good], ransacReprojThreshold=2.); return np.vstack([M, [0, 0, 1]]), int(inl.sum()), len(x)


r = ref - a; T = {r: np.eye(3)}; worst = 1.
for d in (1, -1):
    i = r
    while 0 <= i + d < len(G): M, n, of = step(i, i + d); worst = min(worst, n / of); T[i + d] = M @ T[i]; i += d
S = np.diag([1 / s, 1 / s, 1]); T = [S @ T[i] @ np.linalg.inv(S) for i in range(len(G))]; json.dump({"first": a, "m": [[round(float(v), 6) for v in (M[0, 0], M[1, 0], M[0, 2], M[1, 2])] for M in T]}, open(out, "w")); print(len(T), "pictures; fewest points that agree:", round(worst, 2), "; end", [round(float(v), 2) for v in (T[-1][0, 0], T[-1][0, 2], T[-1][1, 2])])
