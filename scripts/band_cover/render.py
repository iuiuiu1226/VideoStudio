#!/usr/bin/env python3
"""Render a band cover reel: live footage + motion (beat pulses, punch-ins, shake, flashes)
+ anime double-exposure overlays, piped into ffmpeg for subtitles and encoding.

usage: render.py plan.json band.mp4 beats.json track.json subs.ass sources.json out.mp4
       render.py ... out_prefix --stills 1.5,20.3,...   (only write PNG stills with subtitles)
       render.py ... out.mp4 --range 33.4,42            (only render that part, as a preview)

plan.json    edit plan (overlays, punch-ins, flashes, sections, end/fades). Optional keys:
             "audio":     {"src": name, "offset": s, "gain_db": g}  take the soundtrack from
                          another recording (offset = its time minus band time)
             "cutaways":  [{"t0","t1","src","offset","cx","cy","z0","z1","cx1","cy1","focus":[ta,tb]}]
                          replace the base picture with another camera (e.g. a wide shot)
             cutaway "feet": src_y, "feet_y": out_y  lift the picture so that source row lands on
                          that output row (the gap below is mirrored); "floor_blur": [y0,y1]
                          fades into a blur between those rows
             overlay "box": [y, h], "feather": [top, bottom]  where the anime band sits
             "moves":     [{"t0","t1","z0","z1","cx","cy","snap"}] fixed-centre zoom ramps
                          on the band footage
             "stickers":  [{"t0","t1","segs":[[src,start,dur,x,y,w,h(,speed)]],"cx","cy","w","rot"(,"bounce")}]
                          small white-framed photo cards that pop in and bounce on the beat
             "logos":     [{"src","t1","cx","cy","fade":[t0,t1],"rise":[t0,t1,w0,w1],"grow":[t0,t1,w2],
                          "swell":[[beat times], amount]}]  transparent PNG that floats in and slowly grows;
                          not darkened by "to_black"
             "to_black":  [t0, t1]  smooth fade of the picture to black under the logo
             "crf", "maxrate", "bufsize"  encoder settings (default crf 18, uncapped)
             "audio_bitrate"  default 192k
             "src_scale": camera files are this many times 720x1280 (default 1); plan coordinates stay in 720p
             "upscale":   "linear" (default), "cubic" or "lanczos": how the 720p camera picture is enlarged
             overlay segs: [src, start, dur, x, y, h(, speed)]
beats.json   {"beats": [...seconds], "accent_parity": 0|1}
track.json   smoothed vocalist head positions for punch-in segments (track_seg.py)
sources.json {"name": "path.mp4", ...} overlay / cutaway / audio sources (CFR, timeline from 0)
"""
import json
import subprocess
import sys

import cv2
import numpy as np

OUT_W, OUT_H, FPS = 1080, 1920, 30
SRC_W, SRC_H = 720, 1280          # plan coordinates; the camera files may be larger (plan "src_scale")
OV_Y, OV_H = 240, 1440          # overlay band: 3:4 region centred vertically
FEATHER = 200


def ffmpeg_reader(cmd, w, h):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    n = w * h * 3

    def read():
        b = p.stdout.read(n)
        if len(b) < n:
            return None
        return np.frombuffer(b, np.uint8).reshape(h, w, 3)
    return p, read


class OverlayClip:
    """Plays an overlay's sub-segments back to back; holds the last frame if they run short."""

    def __init__(self, ov, sources):
        self.ov, self.sources = ov, sources
        self.H = ov.get("box", [OV_Y, OV_H])[1]
        self.seg_i, self.proc, self.read, self.left, self.last = -1, None, None, 0, None

    def still(self, dt):
        """The single frame shown dt seconds into the overlay."""
        for i, seg in enumerate(self.ov["segs"]):
            out_du = seg[2] / (seg[6] if len(seg) > 6 else 1.0)
            if dt < out_du or i == len(self.ov["segs"]) - 1:
                self._open(i)
                for _ in range(max(1, min(int(dt * FPS) + 1, int(round(out_du * FPS))))):
                    f = self.read()
                    self.last = f if f is not None else self.last
                self.close()
                return self.last
            dt -= out_du

    def _open(self, i):
        if self.proc:
            self.proc.kill()
        src, st, du, x, y, h = self.ov["segs"][i][:6]
        speed = self.ov["segs"][i][6] if len(self.ov["segs"][i]) > 6 else 1.0
        w = int(round(h * OUT_W / self.H))
        out_du = du / speed
        vf = (f"setpts=(PTS-STARTPTS)/{speed},crop={w}:{h}:{x}:{y},"
              f"scale={OUT_W}:{self.H}:flags=lanczos,unsharp=5:5:0.45:5:5:0,fps={FPS}")
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{st:.3f}", "-i", self.sources[src],
               "-t", f"{out_du + 0.2:.3f}", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
        self.proc, self.read = ffmpeg_reader(cmd, OUT_W, self.H)
        self.left = int(round(out_du * FPS))
        self.seg_i = i

    def next(self):
        while self.left <= 0:
            if self.seg_i + 1 >= len(self.ov["segs"]):
                return self.last
            self._open(self.seg_i + 1)
        f = self.read()
        self.left -= 1
        if f is not None:
            self.last = f
        return self.last

    def close(self):
        if self.proc:
            self.proc.kill()


class StickerClip(OverlayClip):
    """A small moving photo card; segments are cropped to the card's own aspect ratio."""

    def __init__(self, st, sources):
        w, h = st["segs"][0][5:7]
        self.W = int(st["w"]) // 2 * 2
        self.size_h = int(round(self.W * h / w)) // 2 * 2
        super().__init__({"segs": [[*g[:3], g[3:7], None, None, *g[7:]] for g in st["segs"]]}, sources)

    def _open(self, i):
        if self.proc:
            self.proc.kill()
        g = self.ov["segs"][i]
        (src, st, du), (x, y, w, h) = g[:3], g[3]
        speed = g[6] if len(g) > 6 else 1.0
        out_du = du / speed
        vf = (f"setpts=(PTS-STARTPTS)/{speed},crop={w}:{h}:{x}:{y},"
              f"scale={self.W}:{self.size_h}:flags=lanczos,fps={FPS}")
        self.proc, self.read = ffmpeg_reader(
            ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{st:.3f}", "-i", self.sources[src],
             "-t", f"{out_du + 0.2:.3f}", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
            self.W, self.size_h)
        self.left = int(round(out_du * FPS))
        self.seg_i = i


def rounded(h, w, r):
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - 1 - r, h - 1), 255, -1)
    cv2.rectangle(m, (0, r), (w - 1, h - 1 - r), 255, -1)
    for x, y in ((r, r), (w - 1 - r, r), (r, h - 1 - r), (w - 1 - r, h - 1 - r)):
        cv2.circle(m, (x, y), r, 255, -1)
    return m


def paste_sticker(out, img, st, scale, rot, dy, alpha):
    """Draw a white-framed, softly shadowed photo card centred at (cx, cy)."""
    b, foot, pad = 14, 34, 40
    h, w = img.shape[:2]
    H, W = h + b + foot + 2 * pad, w + 2 * b + 2 * pad
    card = np.full((H, W, 3), 255, np.uint8)
    card[pad + b:pad + b + h, pad + b:pad + b + w] = img
    m = np.zeros((H, W), np.uint8)
    m[pad:H - pad, pad:W - pad] = rounded(H - 2 * pad, W - 2 * pad, 16)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, scale)
    R = int(np.ceil(np.hypot(H, W) * max(scale, 0.05))) // 2 + 2
    M[0, 2] += R - W / 2
    M[1, 2] += R - H / 2
    card = cv2.warpAffine(card, M, (2 * R, 2 * R), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    m = cv2.warpAffine(m, M, (2 * R, 2 * R), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
    sh = np.roll(cv2.GaussianBlur(m, (0, 0), 12), 10, axis=0) * 0.45
    x0, y0 = int(round(st["cx"])) - R, int(round(st["cy"] + dy)) - R
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(OUT_W, x0 + 2 * R), min(OUT_H, y0 + 2 * R)
    if xa >= xb or ya >= yb:
        return
    cut = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    a, s = (m[cut] * alpha)[..., None], (sh[cut] * alpha)[..., None]
    reg = out[ya:yb, xa:xb].astype(np.float32) * (1 - s)
    out[ya:yb, xa:xb] = (reg * (1 - a) + card[cut].astype(np.float32) * a).astype(np.uint8)


def smooth(t, t0, t1):
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return u * u * u * (u * (6 * u - 15) + 10)


def logo_state(lg, t):
    """Width, centre and opacity at time t: one continuous fade-in and growth, with a light swell on the beats."""
    (r0, r1, w0, w1), (g0, g1, w2) = lg["rise"], lg["grow"]
    u = min(1.0, max(0.0, (t - r0) / (r1 - r0)))
    w = w0 + (w1 - w0) * (1 - (1 - u) ** 3)
    v = min(1.0, max(0.0, (t - g0) / (g1 - g0)))
    w += (w2 - w1) * v * v * (2 - v)                    # eases in, still moving at the end
    times, amount = lg.get("swell", [[], 0])
    for b in times:
        if b - 0.08 < t < b + 0.32:
            w *= 1 + amount * np.sin(np.pi * (t - b + 0.08) / 0.4) ** 2
    return w, lg["cx"], lg["cy"], smooth(t, *lg["fade"])


def paste_logo(out, mips, state):
    """Draw a transparent PNG at sub-pixel size and position, with a soft shadow."""
    w, cx, cy, alpha = state
    if w < 4 or alpha <= 0:
        return
    img = next((m for m in mips if m.shape[1] >= w), mips[-1])
    k = w / img.shape[1]
    M = np.float32([[k, 0, cx - w / 2], [0, k, cy - img.shape[0] * k / 2]])
    im = cv2.warpAffine(img, M, (OUT_W, OUT_H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = im[..., 3:] * alpha
    sh = np.roll(cv2.GaussianBlur(a[..., 0], (0, 0), 12), 8, axis=0)[..., None] * 0.45
    out[:] = np.clip(out * (1 - sh) * (1 - a) + im[..., :3] * alpha, 0, 255).astype(np.uint8)


def logo_mips(path):
    """Premultiplied copies of the logo, smallest first, so shrinking stays smooth."""
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32)
    im[..., 3] /= 255
    im[..., :3] *= im[..., 3:]
    return [cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) for f in (0.2, 0.35, 0.5)] + [im]


def grab(path, t, k=1):
    """One source frame at time t."""
    p, read = ffmpeg_reader(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                             "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], int(SRC_W * k), int(SRC_H * k))
    f = read()
    p.wait()
    return f


def feather_mask(h, top, bottom):
    yy = np.arange(h, dtype=np.float32)
    m = np.ones(h, np.float32)
    if top:
        m = np.minimum(m, yy / top)
    if bottom:
        m = np.minimum(m, (h - 1 - yy) / bottom)
    m = np.clip(m, 0, 1)
    return (m * m * (3 - 2 * m))[:, None, None]


def floor_blur(img, y0, y1):
    """Fade the picture below y0 into a slightly darker blur, complete at y1."""
    small = cv2.resize(img, (OUT_W // 6, OUT_H // 6), interpolation=cv2.INTER_AREA)
    blur = cv2.resize(cv2.GaussianBlur(small, (0, 0), sigmaX=45, sigmaY=14), (OUT_W, OUT_H), interpolation=cv2.INTER_CUBIC)
    a = np.clip((np.arange(y0, OUT_H, dtype=np.float32) - y0) / (y1 - y0), 0, 1)
    a = (a * a * (3 - 2 * a))[:, None, None]
    img[y0:] = (img[y0:] * (1 - a) + blur[y0:].astype(np.float32) * (1 - 0.18 * a) * a).astype(np.uint8)
    return img


def main():
    plan_p, band_p, beats_p, track_p, ass_p, src_p, out_p = sys.argv[1:8]
    plan = json.load(open(plan_p))
    beats = json.load(open(beats_p))
    track = json.load(open(track_p))
    sources = json.load(open(src_p))
    END = plan["end"]
    K = plan.get("src_scale", 1)     # camera files are K x 720p
    nframes = int(round(END * FPS))

    beat_t = np.array(beats["beats"])
    accents = beat_t[beats["accent_parity"]::2]

    def section(t):
        for a, b, name in plan["sections"]:
            if a <= t < b:
                return name
        return "verse"

    amp = {"verse": 0.022, "pre": 0.034, "chorus": 0.05, "end": 0.0}
    amp.update(plan.get("amp", {}))

    def pulse(t):
        k = np.searchsorted(accents, t + 1e-6) - 1
        if k < 0:
            return 0.0, 0
        d = t - accents[k]
        if d > 0.4:
            return 0.0, k
        return amp[section(accents[k])] * np.exp(-d / 0.11), k

    punches = plan["punches"]

    def punch(t):
        for t0, t1, z in punches:
            if t0 <= t < t1:
                tr = track[f"{t0:.2f}"]
                i = min(int((t - t0) * FPS), len(tr["xy"]) - 1)
                hx, hy = tr["xy"][i]
                snap = 1 + 0.07 * np.exp(-(t - t0) / 0.07)
                return z * snap, hx, hy
        return None

    cuts = plan.get("cutaways", [])
    cut_readers = [None] * len(cuts)

    def cutaway(t):
        for i, c in enumerate(cuts):
            if c["t0"] <= t < c["t1"]:
                return i, c
        return None, None

    def move(t):
        for m in plan.get("moves", []):
            if m["t0"] <= t < m["t1"]:
                u = (t - m["t0"]) / (m["t1"] - m["t0"])
                u = u * u * (3 - 2 * u)
                z = m["z0"] + (m["z1"] - m["z0"]) * u
                if m.get("snap"):
                    z *= 1 + 0.06 * np.exp(-(t - m["t0"]) / 0.07)
                return z, m["cx"], m["cy"]
        return None

    def flash(t):
        v = 0.0
        for f in plan["flashes"]:
            if 0 <= t - f < 0.3:
                v = max(v, 0.7 * np.exp(-(t - f) / 0.09))
        return v

    ovs = plan["overlays"]
    boxes = [o.get("box", [OV_Y, OV_H]) for o in ovs]
    masks = [feather_mask(b[1], *o.get("feather", [FEATHER, FEATHER])) for o, b in zip(ovs, boxes)]
    clips = [None] * len(ovs)

    def ov_alpha(o, t):
        a = o["op"]
        if "boost" in o and o["boost"][0] <= t < o["boost"][1]:
            a = o["boost"][2]
        fin, fout = o.get("fin", 0), o.get("fout", 0)
        if fin > 0:
            a *= min(1, (t - o["t0"]) / fin)
        if fout > 0:
            a *= min(1, (o["t1"] - t) / fout)
        return max(0.0, a)

    stills = [float(x) for x in sys.argv[9].split(",")] if sys.argv[8:9] == ["--stills"] else None

    span = [float(x) for x in sys.argv[9].split(",")] if sys.argv[8:9] == ["--range"] else [0.0, END]
    stickers = plan.get("stickers", [])
    st_clips = [None] * len(stickers)

    logos = [(lg, logo_mips(sources[lg["src"]])) for lg in plan.get("logos", [])]

    rng = np.random.default_rng(7)
    upscale = {"linear": cv2.INTER_LINEAR, "cubic": cv2.INTER_CUBIC,
               "lanczos": cv2.INTER_LANCZOS4}[plan.get("upscale", "linear")]

    def compose(t, fr, c, ov_frame, st_frame):
        # ---- camera move -------------------------------------------------
        zbase = 1.06 + 0.025 * np.sin(2 * np.pi * t / 7.0)
        p, k = pulse(t)
        cx, cy = SRC_W / 2 + 10 * np.sin(2 * np.pi * t / 11.0), SRC_H / 2 + 8 * np.sin(2 * np.pi * t / 13.0)
        z = zbase * (1 + p)
        shake = 1.0
        if c is not None:
            u = (t - c["t0"]) / (c["t1"] - c["t0"])
            z = (c["z0"] + (c["z1"] - c["z0"]) * u) * (1 + p * 0.6)
            cx = c["cx"] + (c.get("cx1", c["cx"]) - c["cx"]) * u
            cy = c["cy"] + (c.get("cy1", c["cy"]) - c["cy"]) * u
            shake = 0.5
        else:
            mv = move(t)
            if mv:
                zm, cx, cy = mv
                z = zm * (1 + p * 0.7)
            pu = punch(t)
            if pu:
                zp, hx, hy = pu
                z = zp * (1 + p * 0.6)
                cx, cy = hx, hy + (SRC_H / z) * 0.16
        rot, dx, dy = 0.0, 0.0, 0.0
        if section(t) == "chorus" and p > 0:
            s = 1 if k % 2 == 0 else -1
            e = p / amp["chorus"] * shake
            rot = 0.7 * s * e
            dx, dy = 7 * s * e, 4 * e * (rng.random() - 0.5)
        hw, hh = SRC_W / (2 * z), SRC_H / (2 * z)
        cx = float(np.clip(cx + dx, hw, SRC_W - hw))
        if c is not None and "feet" in c:
            cy = max(hh, c["feet"] - (c["feet_y"] - OUT_H / 2) / (OUT_W / SRC_W * z) + dy)
        else:
            cy = float(np.clip(cy + dy, hh, SRC_H - hh))
        sc = (OUT_W / SRC_W) * z
        M = cv2.getRotationMatrix2D((cx, cy), rot, sc)
        M[0, 2] += OUT_W / 2 - cx
        M[1, 2] += OUT_H / 2 - cy
        if K != 1:
            M[:, :2] /= K
        out = cv2.warpAffine(fr, M, (OUT_W, OUT_H), flags=upscale, borderMode=cv2.BORDER_REFLECT)
        if c is not None and "focus" in c:
            ta, tb = c["focus"]
            blur = 1.0 if t < ta else max(0.0, 1 - (t - ta) / (tb - ta))
            if blur > 0.02:
                sig = 14 * blur * blur
                out = cv2.GaussianBlur(out, (0, 0), sig)

        if c is not None and "floor_blur" in c:
            out = floor_blur(out, *c["floor_blur"])

        # ---- anime overlay -----------------------------------------------
        for i, o in enumerate(ovs):
            if o["t0"] <= t < o["t1"]:
                a_img = ov_frame(i, o)
                a = ov_alpha(o, t)
                if a_img is not None and a > 0:
                    y, h = boxes[i]
                    band = out[y:y + h].astype(np.float32)
                    al = masks[i] * a
                    out[y:y + h] = (band * (1 - al) + a_img.astype(np.float32) * al).astype(np.uint8)

        # ---- photo stickers ----------------------------------------------
        for i, s in enumerate(stickers):
            if s["t0"] <= t < s["t1"]:
                img = st_frame(i, s)
                if img is not None:
                    d = t - s["t0"]
                    pop = 1 - np.exp(-d / 0.07) * np.cos(d * 16)       # springy pop-in
                    sway = 1.6 * np.sin(2 * np.pi * (t / 1.7 + i * 0.37))
                    bp = p * s.get("bounce", 1.0)
                    paste_sticker(out, img, s, max(0.05, pop) * (1 + bp * 1.1), s.get("rot", 0) + sway,
                                  -bp * 260, min(1.0, d / 0.06 + 0.3))

        # ---- flash / end fade --------------------------------------------
        fl = flash(t)
        if fl > 0:
            out = cv2.addWeighted(out, 1 - fl, np.full_like(out, 255), fl, 0)
        if t >= plan["video_fade_at"]:
            g = max(0.0, 1 - (t - plan["video_fade_at"]) / (END - plan["video_fade_at"]))
            out = (out.astype(np.float32) * g).astype(np.uint8)
        if "to_black" in plan and t > plan["to_black"][0]:
            out = (out.astype(np.float32) * (1 - smooth(t, *plan["to_black"]))).astype(np.uint8)
        for lg, img in logos:
            if lg["fade"][0] <= t < lg["t1"]:
                paste_logo(out, img, logo_state(lg, t))
        return out

    if stills:
        for t in stills:
            ci, c = cutaway(t)
            fr = grab(sources[c["src"]], t + c.get("offset", 0), K) if c else grab(band_p, t, K)
            out = compose(t, fr, c, lambda i, o: OverlayClip(o, sources).still(t - o["t0"]),
                          lambda i, s: StickerClip(s, sources).still(t - s["t0"]))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{OUT_W}x{OUT_H}", "-i", "-", "-vf", f"setpts=PTS+{t}/TB,ass={ass_p}",
                            "-frames:v", "1", f"{out_p}{t:05.2f}.png"], input=out.tobytes(), check=True)
        return

    band_proc, band_read = ffmpeg_reader(
        ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{span[0]:.3f}", "-i", band_p,
         "-t", f"{span[1] - span[0] + 0.2:.3f}",
         "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], int(SRC_W * K), int(SRC_H * K))

    au = plan.get("audio")
    if au:
        a_in = ["-ss", f"{au.get('offset', 0) + span[0]:.3f}", "-i", sources[au["src"]]]
        gain = f"volume={au.get('gain_db', 0)}dB,"
    else:
        a_in, gain = ["-ss", f"{span[0]:.3f}", "-i", band_p], ""
    af = (f"{gain}afade=t=out:st={plan['audio_fade_at'] - span[0]:.3f}:d={plan['audio_fade_dur']},"
          f"aresample=48000,apad=whole_dur={span[1] - span[0]:.3f}")
    vf = (f"setpts=PTS+{span[0]}/TB,ass={ass_p},setpts=PTS-STARTPTS,format=yuv420p,setsar=1")
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS), "-i", "-",
         *a_in, "-map", "0:v", "-map", "1:a:0", "-t", f"{span[1] - span[0]:.3f}",
         "-vf", vf, "-af", af,
         "-c:v", "libx264", "-preset", "slow", "-crf", str(plan.get("crf", 18)),
         *(["-maxrate", plan["maxrate"], "-bufsize", plan["bufsize"]] if "maxrate" in plan else []),
         "-profile:v", "high",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "aac", "-b:a", plan.get("audio_bitrate", "192k"), "-movflags", "+faststart", out_p],
        stdin=subprocess.PIPE)

    def ov_frame(i, o):
        if clips[i] is None:
            clips[i] = OverlayClip(o, sources)
        return clips[i].next()

    def st_frame(i, s):
        if st_clips[i] is None:
            st_clips[i] = StickerClip(s, sources)
        return st_clips[i].next()

    last = None
    for n in range(int(round(span[0] * FPS)), min(nframes, int(round(span[1] * FPS)))):
        t = n / FPS
        fr = band_read()
        if fr is None:
            fr = last
        last = fr

        # ---- cutaway to another camera ------------------------------------
        ci, c = cutaway(t)
        for j, r in enumerate(cut_readers):
            if r and j != ci:
                r[0].kill()
                cut_readers[j] = False
        if c is not None:
            if cut_readers[ci] is None:
                dur = c["t1"] - max(t, c["t0"])
                cut_readers[ci] = ffmpeg_reader(
                    ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{(t if t - c['t0'] > 0.04 else c['t0']) + c.get('offset', 0):.3f}",
                     "-i", sources[c["src"]], "-t", f"{dur + 0.2:.3f}", "-vf", f"fps={FPS}",
                     "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], int(SRC_W * K), int(SRC_H * K))
                cut_readers[ci] = (cut_readers[ci][0], cut_readers[ci][1], [None])
            proc_c, read_c, hold = cut_readers[ci]
            fc = read_c()
            if fc is not None:
                hold[0] = fc
            if hold[0] is not None:
                fr = hold[0]

        out = compose(t, fr, c, ov_frame, st_frame)
        for i, s in enumerate(stickers):
            if st_clips[i] and t >= s["t1"]:
                st_clips[i].close()
                st_clips[i] = False
        for i, o in enumerate(ovs):
            if clips[i] and t >= o["t1"]:
                clips[i].close()
                clips[i] = False

        enc.stdin.write(out.tobytes())
        if n % 150 == 0:
            print(f"frame {n}/{nframes}", flush=True)

    enc.stdin.close()
    enc.wait()
    band_proc.kill()
    for c in clips + st_clips:
        if c:
            c.close()
    for r in cut_readers:
        if r:
            r[0].kill()
    print("done", out_p)


if __name__ == "__main__":
    main()
