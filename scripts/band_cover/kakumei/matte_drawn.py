"""Cut drawn figures out of a short anime clip, so that lettering can stand behind them (BiRefNet; a picture that repeats is worked out once).
usage: matte_drawn.py MODEL.onnx CLIP.mp4 OUT.mp4 [n: only every n-th picture, as PNG next to OUT, for a look]"""
import cv2, numpy as np, onnxruntime as ort, os, subprocess, sys, time

model, clip, out = sys.argv[1:4]; look = int(sys.argv[4]) if len(sys.argv) > 4 else 0
so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get("THREADS", 2)); so.enable_cpu_mem_arena = False; net = ort.InferenceSession(model, so, providers=["CPUExecutionProvider"]); name = net.get_inputs()[0].name; c = cv2.VideoCapture(clip); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
W, H = 1068, 600; last = lastm = None; e = None; n = 0; t = time.time()
if not look: e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-g", "15", "-bf", "0", "-color_range", "tv", out], stdin=subprocess.PIPE)
for k, f in enumerate(F):
    if look and k % look: continue
    s = cv2.resize(f, (160, 90), interpolation=cv2.INTER_AREA).astype(np.float32)
    if last is None or np.abs(s - last).mean() > .45:
        x = cv2.cvtColor(cv2.resize(f, (1024, 1024), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; x = ((x - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]; r = net.run(None, {name: x})[-1][0, 0]
        if r.min() < 0 or r.max() > 1: r = 1 / (1 + np.exp(-r))
        lastm = cv2.resize(r.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); last = s; n += 1
    m = (np.clip(lastm, 0, 1) * 255 + .5).astype(np.uint8)
    if look: g = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA); a = m[..., None] / 255.; cv2.imwrite(f"{out}_{k:03d}.png", (g * a + np.float32([200, 60, 20]) * (1 - a)).astype(np.uint8))
    else: e.stdin.write(m.tobytes())
if e: e.stdin.close(); assert e.wait() == 0
print(out, len(F), "pictures,", n, "different", round(time.time() - t, 1), "s", flush=True)
