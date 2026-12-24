"""Remove stutter from phone footage. A 24 fps clip stored at 30 fps repeats every fifth frame; this rebuilds evenly spaced frames.

smooth.py range IN.mp4 OUT.mp4 start end [speed]    24 -> 30 fps rebuild of a stretch (seconds), by optical flow between the real frames; speed .8 = slower
smooth.py single IN.mp4 OUTDIR NAME k1,k2,..  one in-between picture for each single repeated frame, saved as OUTDIR/NAME_k.png
"""
import cv2, os, subprocess, sys, numpy as np
cv2.setNumThreads(1); DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gray = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)


def flow(a, b):
    """Motion from a to b, measured at 720 pixels wide so that 4K footage is as quick and steady as small clips."""
    h, w = a.shape[:2]; s = max(1, w / 720); z = lambda f: cv2.resize(gray(f), (round(w / s), round(h / s)), interpolation=cv2.INTER_AREA) if s > 1 else gray(f)
    f = DIS.calc(z(a), z(b), None); return cv2.resize(f, (w, h), interpolation=cv2.INTER_LINEAR) * np.float32(s) if s > 1 else f


def between(a, b, k, flows=None):
    """Picture a fraction k of the way from a to b: both warped towards the middle, then mixed."""
    k = np.float32(k); h, w = a.shape[:2]; f, r = flows or (flow(a, b), flow(b, a)); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    p = cv2.remap(a, x - k * f[..., 0], y - k * f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); q = cv2.remap(b, x - (1 - k) * r[..., 0], y - (1 - k) * r[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(p, float(1 - k), q, float(k), 0), (f, r)


def read(path, i0, i1):
    c = cv2.VideoCapture(path); c.set(1, i0); out = []
    for _ in range(i0, i1):
        ok, f = c.read()
        if not ok: break
        out.append(f)
    return out


class Stretch:
    """Frames i0.. of a clip, read forwards as they are needed: 4K frames do not all fit in memory."""
    def __init__(s, path, i0): s.c = cv2.VideoCapture(path); s.c.set(1, i0); s.i = -1; s.f = {}
    def __getitem__(s, k):
        while s.i < k:
            ok, f = s.c.read(); s.i += 1; s.f[s.i] = f; s.f.pop(s.i - 4, None)
        return s.f[k]


if __name__ == "__main__":
    if sys.argv[1] == "range":
        a, b = (round(float(v) * 30) for v in sys.argv[4:6]); sp = float(sys.argv[6]) if len(sys.argv) > 6 else 1; c = cv2.VideoCapture(sys.argv[2]); c.set(1, a); s = []
        while len(s) < b + 12 - a:
            ok, f = c.read()
            if not ok: break
            s.append(cv2.resize(gray(f), (180, 320), interpolation=cv2.INTER_AREA).astype(np.float32))
        F = Stretch(sys.argv[2], a); n = len(s); w, h = int(c.get(3)), int(c.get(4))
        d = np.array([9.] + [np.abs(p - q).mean() for p, q in zip(s[1:], s)]); med = np.array([np.median(d[max(0, i - 7):i + 8]) for i in range(len(d))]); q = d / np.maximum(med, .3); k = int(np.argmin(q[1:7])) + 1; rep = [k]
        while k + 6 < len(q): k += min((4, 5, 6), key=lambda g: q[k + g] + (0 if g == 5 else .45)); rep.append(k)      # every fifth frame is a repeat, even where flashing lights hide it
        keep = [i for i in range(n) if i not in rep]
        m, c0 = np.polyfit(np.arange(len(keep)), keep, 1); print("real frames %d of %d, spacing %.3f (24 fps = 1.25)" % (len(keep), n, m))
        e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "8", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "1", sys.argv[3]], stdin=subprocess.PIPE); last, fl = None, None
        for j in range(int((b - a) / sp)):
            u = np.clip((j * sp - c0) / m, 0, len(keep) - 1.001); i = int(u); k = u - i
            if k < .06 or k > .94: out = F[keep[i + (k > .5)]]
            else: fl = fl if last == i else None; out, fl = between(F[keep[i]], F[keep[i + 1]], k, fl); last = i
            e.stdin.write(out.tobytes())
        e.stdin.close(); sys.exit(e.wait())
    os.makedirs(sys.argv[3], exist_ok=True)
    for k in map(int, sys.argv[5].split(",")): f = read(sys.argv[2], k - 1, k + 2); cv2.imwrite(f"{sys.argv[3]}/{sys.argv[4]}_{k}.png", between(f[0], f[2], .5)[0])
