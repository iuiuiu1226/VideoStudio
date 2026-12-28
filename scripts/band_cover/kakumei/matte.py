"""Cut the people out of a film: how much each point belongs to a person (white) or to the stage behind (black), picture by picture.

Robust Video Matting (rvm_mobilenetv3_fp32.onnx), which carries what it saw from one picture to the next, so edges stay calm.
usage: matte.py MODEL.onnx FILM.mp4 OUT.mp4 WIDTH FIRST COUNT [part of the size it works at, default .8]
Starts 12 pictures early so that the first ones are settled. OUT: grey film, WIDTH wide.
"""
import cv2, numpy as np, onnxruntime as ort, os, subprocess, sys

model, film, out, W, first, count = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:7]); part = float(sys.argv[7]) if len(sys.argv) > 7 else .8
so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get("THREADS", 2)); so.enable_cpu_mem_arena = False; net = ort.InferenceSession(model, so, providers=["CPUExecutionProvider"])
c = cv2.VideoCapture(film); n = int(c.get(7)); count = min(count, n - first); early = min(12, first); c.set(1, first - early); H = round(c.get(4) / c.get(3) * W / 2) * 2
e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-g", "15", "-bf", "0", "-threads", "1", "-color_range", "tv", out], stdin=subprocess.PIPE)
st = [np.zeros((1, 1, 1, 1), np.float32)] * 4
for k in range(early + count):
    f = cv2.resize(c.read()[1], (W, H), interpolation=cv2.INTER_AREA); x = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None] / 255
    r = net.run(["pha", "r1o", "r2o", "r3o", "r4o"], dict(src=x, r1i=st[0], r2i=st[1], r3i=st[2], r4i=st[3], downsample_ratio=np.float32([part]))); st = r[1:]
    if k >= early: e.stdin.write((np.clip(r[0][0, 0], 0, 1) * 255 + .5).astype(np.uint8).tobytes())
e.stdin.close(); assert e.wait() == 0; print(out, count, "pictures", flush=True)
