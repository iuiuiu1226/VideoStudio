"""An upright 1080x1920 opening from one landscape drawn shot: the face across the width with a slow push in, on a dark blurred enlargement of itself; the small subtitle of the shot is painted out, because it is set anew by words.py.
usage: cold_open.py PICTURE_OR_CLIP OUT.mp4 LENGTH LEFT WIDTH [TEXT_X0 TEXT_Y0 TEXT_X1 TEXT_Y1]      (picture pixels; PICTURE holds only the drawn shot)"""
import cv2, numpy as np, subprocess, sys

def pictures(p):
    if p.lower().endswith((".png", ".jpg")): return [cv2.imread(p)]
    c, F = cv2.VideoCapture(p), []
    while True:
        ok, f = c.read()
        if not ok: return F
        F.append(f)


SRC = pictures(sys.argv[1]); src = SRC[0]; out, n, x0, w = sys.argv[2], round(float(sys.argv[3]) * 30), *map(float, sys.argv[4:6]); W, H, MID = 1080, 1920, 900; h = src.shape[0]
def clean(src):
    if len(sys.argv) < 7: return src
    a, b, c, d = map(int, sys.argv[6:10]); g = src[b:d, a:c].astype(np.int16); m = np.zeros(src.shape[:2], np.uint8); q = (g.min(2) > 175) & (g.max(2) - g.min(2) < 40); m[b:d, a:c] = cv2.dilate(q.astype(np.uint8) * 255, np.ones((7, 7))); return cv2.inpaint(src, m, 4, cv2.INPAINT_TELEA)


s = W / w; band = round(h * s); y0 = MID - band // 2; step = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); Y = np.arange(H, dtype=np.float32)[:, None, None]; mask = step((Y - y0) / 90) * step((y0 + band - Y) / 90)
def back(src): z = H / h * 1.05; bg = cv2.warpAffine(src, np.float32([[z, 0, W / 2 - z * (x0 + w / 2)], [0, z, -h * z * .025]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); bg = cv2.GaussianBlur(cv2.resize(bg, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 11); bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC); return bg.astype(np.float32) * .42


e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-crf", "8", "-g", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
for k in range(n):
    if k < len(SRC): src = clean(SRC[k]); bg = back(src)
    u = k / (n - 1); r = s * (1 + .075 * u); cx, cy = x0 + w / 2, h * .42; M = np.float32([[r, 0, W / 2 - r * cx], [0, r, y0 + s * cy - r * cy]])
    p = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); p = np.clip(p + .55 * (p - cv2.GaussianBlur(p, (0, 0), 1.6)), 0, 255); e.stdin.write((bg * (1 - mask) + p * mask + .5).clip(0, 255).astype(np.uint8).tobytes())
e.stdin.close(); e.wait(); print(n, "pictures, %.2f x, band %d-%d" % (s, y0, y0 + band))
