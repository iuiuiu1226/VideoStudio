"""Take the flashing out of a drawn scene: the pictures of a clip in the order given.      usage: steady.py CLIP.mp4 OUT.mp4 0-5,11-15,...   or   steady.py CLIP.mp4 OUT.mp4 blue   (only pictures that are bluer than red)"""
import cv2, subprocess, sys

c = cv2.VideoCapture(sys.argv[1]); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
if sys.argv[3] == "blue": k = [i for i, f in enumerate(F) if f[..., 0].mean() > f[..., 2].mean() * 1.15]
else: k = [i for r in sys.argv[3].split(",") for i in range(int(r.split("-")[0]), int(r.split("-")[1]) + 1)]
h, w = F[0].shape[:2]; e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", "superfast", "-crf", "12", "-g", "15", "-bf", "0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sys.argv[2]], stdin=subprocess.PIPE)
for i in k: e.stdin.write(F[i].tobytes())
e.stdin.close(); assert e.wait() == 0; print(sys.argv[2], len(k), "of", len(F), "pictures:", k)
