"""Fit a colour table (.cube) that turns a camera original (HDR or not) into the colours of the compressed copy the edit was approved with.
usage: match_colour.py ORIGINAL COPY OUT.cube [shift in frames, copy = original + shift]
Both files show the same frames, so the table comes from pixel pairs: a smooth polynomial of the original's R'G'B', which cannot band or tint colours seen in the footage."""
import json, subprocess, sys
import cv2, numpy as np
from itertools import combinations_with_replacement
A, B, OUT = sys.argv[1:4]; SH = int(sys.argv[4]) if len(sys.argv) > 4 else 0; w, h, N = 180, 320, 33
v = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_space,nb_frames:format=duration", "-of", "json", A], capture_output=True, text=True).stdout)
mat = "bt2020" if "2020" in v["streams"][0].get("color_space", "") else "bt709"; dur = float(v["format"]["duration"])
def frame(p, t, m):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.4f}", "-i", p, "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area:in_color_matrix={m},format=rgb48le", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint16); return cv2.GaussianBlur(a.reshape(h, w, 3).astype(np.float32) / 65535, (0, 0), 1.2) if a.size == w * h * 3 else None
from concurrent.futures import ThreadPoolExecutor
def pair(t):
    a, b = frame(A, t, mat), frame(B, t + SH / 30, "bt709")
    if a is None or b is None: return None
    ga, gb = a.mean(2).ravel(), b.mean(2).ravel(); c = np.corrcoef(np.argsort(np.argsort(ga)), np.argsort(np.argsort(gb)))[0, 1]
    e = cv2.Laplacian(a.mean(2), cv2.CV_32F); ok = np.abs(e) < np.quantile(np.abs(e), .7); return (a[ok], b[ok], c)
with ThreadPoolExecutor(4) as ex: R = [r for r in ex.map(pair, np.linspace(1, dur - 1.5, 48)) if r]
cs = np.array([r[2] for r in R]); R = [r for r in R if r[2] > np.median(cs) - .03]; X = np.concatenate([r[0] for r in R]); Y = np.concatenate([r[1] for r in R]); print(f"{len(R)} frame pairs, {len(X)} pixels, {mat}")
T = [c for d in range(5) for c in combinations_with_replacement(range(3), d)]
F = lambda x: np.stack([np.prod(x[:, c], 1) if c else np.ones(len(x), np.float32) for c in T], 1).astype(np.float64)
rng = np.random.default_rng(1); q = (X * 12).astype(int); key = q[:, 0] * 169 + q[:, 1] * 13 + q[:, 2]; cnt = np.bincount(key, minlength=2197); W = 1 / np.sqrt(cnt[key])       # rare colours (stage lights) count as well
for it in range(4):
    f = F(X) * W[:, None]; M = np.linalg.solve(f.T @ f + 1e-4 * len(X) / 1e3 * np.eye(len(T)), f.T @ (Y * W[:, None])); e = np.abs(F(X) @ M - Y).max(1); W = W * np.where(e < 3 * np.median(e) + .01, 1, .3)
print("median error %.2f, 90 %% %.2f (of 255)" % (np.median(e) * 255, np.quantile(e, .9) * 255))
from scipy.ndimage import gaussian_filter
R0 = Y - F(X) @ M; ok = np.abs(R0).max(1) < 4 * np.median(e) + .02; pos = X[ok] * (N - 1); i0 = np.minimum(pos.astype(int), N - 2); fr = pos - i0; S = np.zeros((N ** 3, 3)); C = np.zeros(N ** 3)
for k in range(8):                                                        # what the polynomial misses (deep blacks, clipped lights): local mean of the rest, fading to 0 where the footage has no such colour
    o = np.array([k & 1, k >> 1 & 1, k >> 2]); w8 = np.prod(np.where(o, fr, 1 - fr), 1); j = i0 + o; j = j[:, 0] + N * j[:, 1] + N * N * j[:, 2]; C += np.bincount(j, w8, N ** 3)
    for c in range(3): S[:, c] += np.bincount(j, w8 * R0[ok][:, c], N ** 3)
gs = lambda a: gaussian_filter(a.reshape(N, N, N), .7).ravel(); D = np.stack([gs(S[:, c]) for c in range(3)], 1) / (gs(C)[:, None] + 15)
g = np.linspace(0, 1, N, dtype=np.float32); b, gg, r = np.meshgrid(g, g, g, indexing="ij"); L = np.clip(F(np.stack([r.ravel(), gg.ravel(), b.ravel()], 1)) @ M + D, 0, 1)
open(OUT, "w").write(f"LUT_3D_SIZE {N}\n" + "\n".join("%.6f %.6f %.6f" % tuple(x) for x in L) + "\n")
