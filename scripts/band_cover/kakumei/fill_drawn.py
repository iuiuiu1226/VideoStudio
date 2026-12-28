"""Dark hair in front of a dark sky: matte_drawn.py finds its bright outline but not the inside. Fill what an outline (nearly) closes in.      usage: fill_drawn.py MASK.mp4 OUT.mp4 [gap in px, default 22]"""
import cv2, numpy as np, subprocess, sys

c = cv2.VideoCapture(sys.argv[1]); W, H = int(c.get(3)), int(c.get(4)); g = int(sys.argv[3]) if len(sys.argv) > 3 else 22; n = filled = 0; K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g, g))
e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-g", "15", "-bf", "0", "-color_range", "tv", sys.argv[2]], stdin=subprocess.PIPE)
while True:
    ok, f = c.read()
    if not ok: break
    m = f[..., 0]; b = cv2.copyMakeBorder((m > 70).astype(np.uint8), g, g, g, g, cv2.BORDER_CONSTANT); q = cv2.morphologyEx(b, cv2.MORPH_CLOSE, K); N, L, st, _ = cv2.connectedComponentsWithStats(1 - q); inside = np.zeros_like(q)
    for j in range(1, N):
        if st[j][0] > 0 and st[j][1] > 0 and st[j][0] + st[j][2] < q.shape[1] and st[j][1] + st[j][3] < q.shape[0]: inside[L == j] = 1
    big = cv2.morphologyEx(cv2.dilate(inside, K) & (q | inside), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); out = np.maximum(m, cv2.GaussianBlur((big * 255).astype(np.uint8)[g:-g, g:-g], (0, 0), 1.2)); filled += int(big.sum() > 400); n += 1; e.stdin.write(out.tobytes())
e.stdin.close(); assert e.wait() == 0; print(sys.argv[2], n, "pictures,", filled, "with something filled")
