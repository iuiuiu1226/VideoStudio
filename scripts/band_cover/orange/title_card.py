"""The film's title animation from a landscape screen recording as an upright 1080x1920 clip: the logo across the width, the feathers of its left and right side turned to fill the top and the bottom, the recording's subtitle line left out.
usage: title_card.py RECORDING OUT.mp4 FROM LENGTH X WIDTH HEIGHT      (X, WIDTH, HEIGHT: where the picture lies in the recording)"""
import cv2, numpy as np, os, subprocess, sys

src, out = sys.argv[1:3]; a, n = float(sys.argv[3]), float(sys.argv[4]); x, w, h = map(int, sys.argv[5:8]); K = int(os.environ.get("SCALE", 1)); W, H = 1080 * K, 1920 * K; ff = ["ffmpeg", "-nostdin", "-v", "error"]
r = subprocess.Popen(ff + ["-ss", str(a - 2), "-i", src, "-ss", "2", "-t", str(n), "-an", "-vf", f"crop={w}:{h}:{x}:0,fps=30,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
e = subprocess.Popen(ff + ["-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-crf", "10", "-g", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
L, SUB = .205, .85   # left edge of the part around the logo; the subtitle line starts below this height
s = W / (w * (1 - 2 * L)); mh = round(h * s); y0 = H // 2 - round(.47 * mh); step = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); Y = np.arange(H, dtype=np.float32)[:, None, None]; k = 0
strip = round(w * .235); sh = round(strip * W / h)
while True:
    b = r.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3); c = f[:int(h * SUB)]
    im = np.broadcast_to(np.percentile(c[::8, ::8].reshape(-1, 3), 85, axis=0).astype(np.float32), (H, W, 3)).copy()   # the paper's own white
    top, bot = (cv2.resize(cv2.rotate(q, cv2.ROTATE_90_CLOCKWISE), (W, sh), interpolation=cv2.INTER_AREA).astype(np.float32) for q in (f[:, :strip], f[:, w - strip:]))
    m = step((sh - Y[:sh]) / (280 * K)); im[:sh] = im[:sh] * (1 - m) + top * m; m = step((Y[:sh] + 1) / (280 * K)); im[H - sh:] = im[H - sh:] * (1 - m) + bot * m
    p = cv2.warpAffine(f, np.float32([[s, 0, -w * L * s], [0, s, y0]]), (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); m = step((Y - y0) / (190 * K)) * step((y0 + mh * SUB - Y) / (150 * K)); im = im * (1 - m) + p * m
    e.stdin.write((im + .5).clip(0, 255).astype(np.uint8).tobytes()); k += 1
e.stdin.close(); e.wait(); print(k, "pictures, logo part %.3f x" % s)
