"""Cut a live clip to a short reel: bar-exact sound joins, picture cuts of their own, slow crops that follow the stage.

SCALE=2 in the environment draws 2160x3840 (every length in the plan stays in pixels of 1080x1920).
usage: render.py cut.json OUT.mp4 [--range a,b | --stills t1,t2,...]      sound: render.py cut.json OUT.wav --sound
cut.json: clips  {name: [file, camera time of its first frame]}           30 fps working clips of the camera original
          sound  [[from, to, gain dB], ...]                               camera seconds, joined with crossfades of "joins" seconds (default "crossfade", .03)
          tails  {"0": [lead, tail]}                               part 0 starts fading lead s before its cut and runs on tail s; a third number makes the fade (1 - x) to that power
          shots  [[out time, camera time, {options}], ...]                camera time null = stay in step with the sound
          words  [{at, to, style, text, x, y}, ...]                 out times, see words.py (set ROUND_FONT to the font file)
          shake  {at, to, jolt, tremble, turn, zoom}                    out times: a knock (px) that dies away, then a nervous tremble (px, degrees) under a slight zoom that hides the edges
          anime  [{at, to, box: [top, height], feather: [top, bottom], op, fin, fout, segs: [[file, start, length, fx, zoom, fy, frames to play before holding], ...]}, ...]    out times: drawn clips double-exposed over the ceiling (or wherever the box is)
                 slide: [in, out]                              -1 / 1: comes in from / leaves to the left / right within .2 s, 0: fades; line: "top" / "bottom", a white rule on that edge
          wavs   {"2": [file, time of its start]}                       a sound part that comes from another recording; null instead of a file: silence
          options: dissolve (s, the shot before fades under this one), zoom, cx, cy (number, or [[camera time, value], ...] for a move), track (npy of [t, x, y] the crop follows), bw
"""
import cv2, json, numpy as np, os, subprocess, sys

sys.path.insert(0, __file__.rsplit("/", 1)[0]); P = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else ""; FPS = 30; K = int(os.environ.get("SCALE", 1)); W, H = 1080 * K, 1920 * K; SR = 48000; XF = P.get("crossfade", .03)
START = np.cumsum([0] + [b - a for a, b, _ in P["sound"]]); END = float(START[-1])


def camera(t):
    """Camera time that is heard at output time t."""
    i = min(int(np.searchsorted(START, t + 1e-3, "right")) - 1, len(P["sound"]) - 1); return P["sound"][i][0] + t - START[i]


def sound():
    out = np.zeros((round(END * SR), 2)); J = P.get("joins") or [XF] * (len(P["sound"]) - 1); N = [round(j * SR / 2) for j in J]; ramp = lambda n: np.sin(np.linspace(0, np.pi / 2, 2 * n))
    for i, (a, b, g) in enumerate(P["sound"]):
        p, q = N[i - 1] if i else 0, N[i] if i < len(N) else 0; wav, base = (P.get("wavs") or {}).get(str(i), [P["wav"], 0]); a -= base; b -= base; p = min(p, round(a * SR)); A, B = round(a * SR) - p, round(b * SR) + q; tail = (P.get("tails") or {}).get(str(i))
        if tail: B = round((b + tail[1]) * SR)  # the music runs on under the next part while it fades
        x = np.zeros((B - A, 2)) if wav is None else np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", wav, "-af", f"atrim=start_sample={A}:end_sample={B}", "-ac", "2", "-f", "f64le", "-"], capture_output=True, check=True).stdout).reshape(-1, 2) * 10 ** (g / 20)
        w = np.ones(len(x)); s = round(START[i] * SR) - (round(a * SR) - A)
        if i: w[:2 * p] = ramp(p)
        else: w[:round(.02 * SR)] = np.linspace(0, 1, round(.02 * SR))
        if tail: m = round((tail[0] + tail[1]) * SR); k = np.linspace(0, 1, m); w[-m:] *= (1 - k) ** tail[2] if len(tail) > 2 else np.sqrt(np.clip(1 - k ** 2, 0, 1))
        elif q: w[-2 * q:] = ramp(q)[::-1]
        x = x * w[:, None]; k = max(0, -s); e = min(len(out), s + len(x)); out[s + k:e] += x[k:e - s]
    m = round(P.get("fade_out", .05) * SR); out[-m:] *= np.linspace(1, 0, m)[:, None]; print("sound %.3f s, peak %.3f, joins at %s" % (END, np.abs(out).max(), START[1:-1].round(3).tolist()))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", OUT], input=np.clip(out, -1, 1).tobytes(), check=True)


class Clip:
    def __init__(s, path): s.c = cv2.VideoCapture(path); s.n = int(s.c.get(7)); s.i = -1; s.f = None
    def at(s, k):
        k = min(max(k, 0), s.n - 1)
        if k < s.i or k > s.i + 40: s.c.set(1, k); s.i = k - 1
        while s.i < k: s.f = s.c.read()[1]; s.i += 1
        return s.f


CL = {k: (Clip(v[0]), v[1]) for k, v in P["clips"].items()} if MODE != "--sound" else {}; TR = {}


def val(v, t):
    if not isinstance(v, list): return v
    T, V = zip(*v); i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); u = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1); return V[i] + (V[i + 1] - V[i]) * u * u * (3 - 2 * u)


def shake(t):
    """Extra movement of the picture at out time t, as a matrix in picture pixels."""
    q = P["shake"]; u = t - q["at"]; ease = lambda v: float(np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))); on = ease(u / .07 + .4) * ease((q["to"] - t) / 1.2) if u > -.028 else 0
    v = u + 3; n = lambda a, b, c: .6 * np.sin(2 * np.pi * a * v + c) + .4 * np.sin(2 * np.pi * b * v + 2.1 * c); d = np.exp(-max(u, 0) / .2); s = np.sin(2 * np.pi * 7.5 * u); T = q["tremble"]
    x = K * on * (q["jolt"] * .55 * d * s + T * n(6.1, 9.3, .4)); y = K * on * (-q["jolt"] * d * np.cos(2 * np.pi * 7.5 * u) + T * n(7.3, 10.7, 1.7)); return cv2.getRotationMatrix2D((W / 2, H / 2), on * q["turn"] * (1.6 * d * s + n(5.2, 8.1, 2.9)), 1 + q["zoom"] * on) + np.float32([[0, 0, x], [0, 0, y]])


def ease(v): v = float(np.clip(v, 0, 1)); return v * v * (3 - 2 * v)


def anime(im, p, t):
    if not p["at"] <= t < p["to"]: return
    (y, h), (a, b), u, k, n = [v * K for v in p["box"]], [v * K for v in p.get("feather", [110, 230])], t - p["at"], 0, p["segs"]
    while k < len(n) - 1 and u >= n[k][2] - 1e-6: u -= n[k][2]; k += 1
    f, st, du, fx, zo, fy, pl = (n[k] + [.5, None])[:7]; zo = zo[0] + (zo[1] - zo[0]) * u / du if isinstance(zo, list) else zo; c = CL.setdefault("anime " + f, (Clip(f), 1e9))[0]; f = c.at(round((st + min(u, (pl / FPS if pl else du) - 1 / FPS)) * FPS)); fh, fw = f.shape[:2]; z = max(W / fw, h / fh) * zo; x = np.clip(fx * fw - W / z / 2, 0, fw - W / z); y0 = np.clip(fy * fh - h / z / 2, 0, fh - h / z)
    f = cv2.warpAffine(f, np.float32([[z, 0, -x * z], [0, z, -y0 * z]]), (W, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); r = np.arange(h); m = np.array([ease(v / max(a, 1)) * ease((h - 1 - v) / max(b, 1)) for v in r], np.float32)[:, None, None]
    m = m * p.get("op", .72) * ease((t - p["at"] + 1 / FPS) / p.get("fin", .2)) * ease((p["to"] - t) / p.get("fout", .3)); e = {"top": slice(0, 5 * K), "bottom": slice(h - 5 * K, h)}.get(p.get("line"))
    if e: f[e] = 255
    if "slide" in p:
        i, o = p["slide"]; u, v = (t - p["at"] + 1 / FPS) / .2, (p["to"] - t) / .2; go = lambda w: W * max(0, 1 - w) ** 3; x = i * go(u) if u < 1 else o * go(v); w = abs(i * go(u + .16) - x if u < 1 else o * go(v + .16) - x)
        if w > 3: f = cv2.blur(f, (int(w * .5) | 1, 1))
        if x: M = np.float32([[1, 0, x], [0, 1, 0]]); f = cv2.warpAffine(f, M, (W, h)); m = cv2.warpAffine(np.broadcast_to(m, (h, W, 1)).copy(), M, (W, h))[..., None]
    q = im[y:y + h]; q[:] = np.clip(q * (1 - m) + f * m + .5, 0, 255).astype(np.uint8)


def picture(t):
    k = [i for i, s in enumerate(P["shots"]) if s[0] <= t + 1e-6][-1]; im = live(t, k); s = P["shots"][k]; d = s[2].get("dissolve", 0)
    if d and t < s[0] + d: v = ease((t - s[0] + .5 / FPS) / d); im = cv2.addWeighted(live(s[0] - 1 / FPS, k - 1), 1 - v, im, v, 0)
    for p in P.get("anime", []): anime(im, p, t)
    if P.get("words"): import words; im = words.draw(np.ascontiguousarray(im), P["words"], t)
    return im


def live(t, k):
    t0, src, o = P["shots"][k]; ct = camera(t) if src is None else src + t - t0
    name = next(n for n, (c, a) in CL.items() if a - 1e-3 <= ct < a + c.n / FPS - 1e-3); c, a = CL[name]; f = c.at(round((ct - a) * FPS)); h, w = f.shape[:2]
    z = val(o.get("zoom", 1), ct); cx, cy = val(o.get("cx", .5), ct), val(o.get("cy", .5), ct)
    if "track" in o:
        r = TR.setdefault(o["track"], np.load(o["track"])); g = np.exp(-.5 * ((r[:, 0] - ct) / o.get("smooth", .3)) ** 2); g /= g.sum(); m = val(o.get("follow", 1), ct); cx = cx * (1 - m) + (g @ r[:, 1] + o.get("dx", 0)) * m; cy = cy * (1 - m) + (g @ r[:, 2] + o.get("dy", 0)) * m
    cw, ch = w / z, h / z; x = np.clip(cx * w - cw / 2, 0, w - cw); y = np.clip(cy * h - ch / 2, 0, h - ch); s = W / cw
    if s < .7:
        f = cv2.GaussianBlur(f, (0, 0), .32 / s)
    M = np.float64([[s, 0, -x * s], [0, s, -y * s], [0, 0, 1]]); q = P.get("shake"); warp = lambda m: cv2.warpAffine(f, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if q and q["at"] - .03 < t < q["to"]:
        im = np.zeros((H, W, 3), np.float32)
        for e in np.linspace(-.008, .008, 9): im += warp(shake(t + e) @ M)
        im = (im / 9).round().astype(np.uint8)
    else: im = warp(M[:2])
    if o.get("bw"): g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); im = cv2.merge([g, g, g])
    return im


if __name__ == "__main__":
    if MODE == "--sound": sound(); sys.exit()
    if MODE == "--stills":
        for t in map(float, sys.argv[4].split(",")): cv2.imwrite(f"{OUT}_{t:06.2f}.png", picture(t))
        sys.exit()
    a, b = map(float, sys.argv[4].split(",")) if MODE == "--range" else (0, END); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", P.get("preset", "medium"), "-crf", os.environ.get("CRF", str(P.get("crf", 17))), "-threads", "2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", OUT], stdin=subprocess.PIPE)
    for n in range(round(a * FPS), round(b * FPS)): e.stdin.write(picture(n / FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
