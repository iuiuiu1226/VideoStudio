"""An upright 1080x1920 opening from a landscape drawn scene in an upright screen recording: the faces across the width, on a dark blurred enlargement of the same picture. The recording's own subtitle and the app's buttons stay outside the crop; words.py sets the line anew below.
usage: cold_open.py RECORDING OUT.mp4 FROM LENGTH TOP HEIGHT SHARE_W SHARE_H "0:LEFT,2.57:LEFT,..."
TOP, HEIGHT: rows of the drawn picture; SHARE_W, SHARE_H: part of its width and height (from the top) that is used; LEFT: left edge (0-1) of the crop from that second on"""
import cv2, numpy as np, os, subprocess, sys

src, out = sys.argv[1:3]; a, n = map(float, sys.argv[3:5]); top, h = map(int, sys.argv[5:7]); qw, qh = map(float, sys.argv[7:9]); LEFT = [tuple(map(float, x.split(":"))) for x in sys.argv[9].split(",")]; K = int(os.environ.get("SCALE", 1)); W, H, MID = 1080 * K, 1920 * K, 850 * K; ff = ["ffmpeg", "-nostdin", "-v", "error"]
w = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().strip(","))
r = subprocess.Popen(ff + ["-ss", str(a - 2), "-i", src, "-ss", "2", "-t", str(n), "-an", "-vf", f"fps=30,crop={w}:{h}:0:{top},format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
e = subprocess.Popen(ff + ["-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-crf", "8", "-g", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
s = W / (w * qw); use = int(h * qh); band = round(use * s); y0 = MID - band // 2; step = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); Y = np.arange(H, dtype=np.float32)[:, None, None]; mask = step((Y - y0) / (60 * K)) * step((y0 + band - 1 - Y) / (26 * K)); k = 0; q = 4 * K
while True:
    b = r.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3)[:use]; x = w * [v for t, v in LEFT if t <= k / 30 + 1e-3][-1]
    z = H / use; g = cv2.warpAffine(f, np.float32([[z / q, 0, W / q / 2 - z / q * (x + w * qw / 2)], [0, z / q, 0]]), (W // q, H // q), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT); bg = cv2.resize(cv2.GaussianBlur(g, (0, 0), 34), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * .38
    p = cv2.warpAffine(f, np.float32([[s, 0, -s * x], [0, s, y0]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); p = np.clip(p + .4 * (p - cv2.GaussianBlur(p, (0, 0), 1.4 * K)), 0, 255)
    e.stdin.write((bg * (1 - mask) + p * mask + .5).clip(0, 255).astype(np.uint8).tobytes()); k += 1
e.stdin.close(); e.wait(); print(k, "pictures, %.2f x, picture rows %d-%d" % (s, y0, y0 + band))
