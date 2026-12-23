# Constrained pink-hair tracker for punch-in segments. Outputs smoothed head (x,y) per frame (30fps).
import sys, json, subprocess, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, median_filter
src, out = sys.argv[1], sys.argv[2]
segs = json.loads(sys.argv[3])  # [[t0,t1,seedx,seedy], ...]
W, H = 720, 1280; FPS = 30
res = {}
for t0, t1, sx, sy in segs:
    n = int(round((t1 - t0) * FPS)) + 2
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    pts = []; cx, cy = sx, sy
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        x0, x1 = int(max(0, cx - 170)), int(min(W, cx + 170)); y0, y1 = int(max(0, cy - 200)), int(min(H, cy + 200))
        hsv = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
        h, s, v = hsv[..., 0].astype(int), hsv[..., 1], hsv[..., 2]
        m = (((h >= 158) | (h <= 4)) & (s > 80) & (v > 110)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        nl, lab, st, cen = cv2.connectedComponentsWithStats(m)
        best = None
        for j in range(1, nl):
            a = st[j, cv2.CC_STAT_AREA]
            if a < 400: continue
            ccx, ccy = cen[j][0] + x0, st[j, cv2.CC_STAT_TOP] + y0 + 40
            d = np.hypot(ccx - cx, ccy - cy)
            sc = a / (1 + d / 60)
            if best is None or sc > best[0]: best = (sc, ccx, ccy)
        if best is not None:
            cx, cy = 0.6 * cx + 0.4 * best[1], 0.6 * cy + 0.4 * best[2]; pts.append([cx, cy, 1])
        else:
            pts.append([cx, cy, 0])
    p.kill()
    a = np.array(pts, float)
    for k in (0, 1):
        a[:, k] = gaussian_filter1d(median_filter(a[:, k], 9, mode="nearest"), 5, mode="nearest")
    res[f"{t0:.2f}"] = {"t0": t0, "xy": a[:, :2].round(1).tolist(), "found": float(a[:, 2].mean())}
    print(t0, t1, "found", round(float(a[:, 2].mean()), 2), "x range", a[:, 0].min().round(), a[:, 0].max().round(), "y range", a[:, 1].min().round(), a[:, 1].max().round())
json.dump(res, open(out, "w"))
