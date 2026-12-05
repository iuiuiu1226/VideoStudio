"""Soften nasolabial folds through a whole clip.
usage: process_video.py <tools_dir> <model_dir> <input> <cut_seconds> <out.mkv> [preview_dir]"""
import sys, subprocess, json, numpy as np, cv2
sys.path.insert(0, sys.argv[1]); from facelm import FaceLM; from retouch import retouch_face
MODELS, IN, CUT, OUT = sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
PREV = sys.argv[6] if len(sys.argv) > 6 else None
W, H, FPS = 1080, 1920, 60
import os
# default = video 1 settings; video 2 used RETOUCH_KW='{"strength":0.6,"valley":0.14,"width":0.14,"max_lift":40,"ext_bot":0.6}'
KW = dict(strength=1.0, valley=0.12, width=0.12, max_lift=30.0)
KW.update(json.loads(os.environ.get("RETOUCH_KW", "{}")))

def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-t", f"{CUT}", "-map", "0:v:0",
                          "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()

# ---- pass 1: landmarks ----
f = FaceLM(MODELS, det_conf=0.55)
dets = [f(fr) for fr in frames()]
N = len(dets)

# ---- tracking (greedy, by nose tip) ----
tracks = []          # each: {"f": [frame idx], "p": [pts], "s": [score]}
for i, faces in enumerate(dets):
    used = set()
    for fc in sorted(faces, key=lambda d: -d["score"]):
        pts = fc["pts"]; fw = np.linalg.norm(pts[234] - pts[454])
        best, bd = None, 0.6 * fw
        for ti, t in enumerate(tracks):
            if ti in used or i - t["f"][-1] > 12 or t["f"][-1] == i: continue
            d = np.linalg.norm(t["p"][-1][1] - pts[1])
            if d < bd: best, bd = ti, d
        if best is None: tracks.append({"f": [], "p": [], "s": []}); best = len(tracks) - 1
        used.add(best); t = tracks[best]; t["f"].append(i); t["p"].append(pts); t["s"].append(fc["score"])

# ---- filter, interpolate gaps, smooth, fade ----
per_frame = [[] for _ in range(N)]
summary = []
for t in tracks:
    fr = np.array(t["f"]); P = np.stack(t["p"])
    fw_med = float(np.median(np.linalg.norm(P[:, 234] - P[:, 454], axis=1)))
    keep = len(fr) >= 12 and np.mean(t["s"]) >= 0.6 and fw_med >= 50
    summary.append(dict(frames=f"{fr[0]}-{fr[-1]}", n=len(fr), score=round(float(np.mean(t["s"])), 2),
                        fw=round(fw_med), nose=[int(v) for v in P[len(P) // 2, 1]], kept=bool(keep)))
    if not keep: continue
    a, b = fr[0], fr[-1]; idx = np.arange(a, b + 1)
    full = np.empty((len(idx),) + P.shape[1:], np.float32)
    for k in range(P.shape[1]):
        for c in range(2): full[:, k, c] = np.interp(idx, fr, P[:, k, c])
    sm = cv2.GaussianBlur(full.reshape(len(idx), -1), (1, 9), 1.6, borderType=cv2.BORDER_REPLICATE).reshape(full.shape) \
        if len(idx) >= 9 else full
    ramp = 8
    for j, i in enumerate(idx):
        fade = 1.0
        if a > 0: fade = min(fade, (j + 1) / ramp)
        if b < N - 1: fade = min(fade, (len(idx) - j) / ramp)
        per_frame[i].append((sm[j], min(1.0, fade)))
print(json.dumps({"frames": N, "tracks": summary}, ensure_ascii=False))

# ---- pass 2: retouch + encode (video near-lossless, original audio as PCM) ----
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-i", IN, "-map", "0:v", "-map", "1:a:0", "-t", f"{CUT}",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                        "-c:a", "pcm_s16le", OUT], stdin=subprocess.PIPE)
for i, fr in enumerate(frames()):
    out = fr.copy()
    for pts, fade in per_frame[i]: retouch_face(out, pts, fade=fade, **KW)
    if PREV and i % 60 == 30:
        cv2.imwrite(f"{PREV}/f{i:04d}.jpg", cv2.cvtColor(np.hstack([fr, out]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait()
print("done", OUT)
