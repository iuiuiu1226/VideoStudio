"""Cut the drumstick-throw short to the sound of the reference reel.
usage: cut.py CLIPDIR OUT.mp4 [--sheet PREFIX]   CLIPDIR/0/v is the reference recording, 1..7/v the band clips.
Times called T are seconds in the reference recording; the film starts at T0."""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, OUT = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30
T0, T1 = 0.70, 21.90
HDR = "setparams=color_trc=bt709,zscale=w=1080:h=1920:f=lanczos:pin=bt2020:p=bt709:tin=bt709:t=bt709:min=bt2020nc:m=bt709:rin=tv:r=tv:d=error_diffusion,format=yuv420p,"
# throw: name, film start, release on the kick sound K, moment of release in the drummer clip, cut to the catcher, pan (+1 camera goes right)
# catch: clip, moment the camera arrives, film time of the arrival L, speed of the whip, end of usable footage, film end
SHOTS = [
 dict(kind="throw", a=0.70, K=1.62, src=5.10, b=1.90, pan=+1),
 dict(kind="catch", a=1.90, clip=3, s=1.53, L=2.18, v=1.6, end=2.70, b=5.43, pan=+1, freeze=True),
 dict(kind="throw", a=5.43, K=6.68, src=10.04, b=6.96, pan=-1),
 dict(kind="catch", a=6.96, clip=1, s=1.60, L=7.18, v=1.0, end=2.95, b=9.43, pan=-1),
 dict(kind="throw", a=9.43, K=10.25, src=19.26, b=10.52, pan=-1),
 dict(kind="catch", a=10.52, clip=2, s=0.98, L=10.74, v=1.6, end=2.27, b=12.85, pan=-1),
 dict(kind="throw", a=12.85, K=14.63, src=35.40, b=14.92, pan=+1),
 dict(kind="catch", a=14.92, clip=5, s=1.42, L=15.20, v=1.4, end=2.13, b=17.02, pan=+1, back=0.38),
 dict(kind="throw", a=17.02, K=19.26, src=48.21, b=19.53, pan=+1, settle=-1),
 dict(kind="catch", a=19.53, clip=4, s=0.80, L=20.02, v=1.0, end=2.28, b=21.90, pan=+1),
]
N = round((T1 - T0) * FPS); FA, FB = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else (0, N); 
for s in SHOTS: s['fa'], s['fb'] = round((s['a'] - T0) * FPS), round((s['b'] - T0) * FPS)          # cuts on whole frames
VEL = [0.08, 0.20, 0.34]          # share of the width the picture moves in each whip frame

TITLE = "POV：當鼓手不爽的時候"; FONT = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 3); SIZE, MID = 76, 296     # one line, middle of the text at this height

def title():
    """The title as (colour, opacity, top, bottom): white with a thin dark edge and a soft shadow, inside what Instagram shows."""
    f = ImageFont.truetype(FONT[0], SIZE, index=FONT[1]); assert f.getname()[0].endswith("TC"), f.getname()
    m = Image.new("L", (W, H)); s = Image.new("L", (W, H)); at = (W // 2, MID)
    ImageDraw.Draw(m).text(at, TITLE, 255, f, "mm"); ImageDraw.Draw(s).text(at, TITLE, 255, f, "mm", stroke_width=5)
    glow = np.asarray(s.filter(ImageFilter.GaussianBlur(11)), np.float32) / 255 * .55; m = np.asarray(m, np.float32) / 255; s = np.asarray(s, np.float32) / 255
    a = np.maximum(np.maximum(glow, s * .92), m); c = np.where(a > 0, m / np.maximum(a, 1e-6), 0) * 255; ys = np.where(a.max(1) > .002)[0]; y0, y1 = ys[0], ys[-1] + 1
    xs = np.where(s.max(0) > .5)[0]; print("title x %d-%d, y %d-%d" % (xs[0], xs[-1], np.where(s.max(1) > .5)[0][0], np.where(s.max(1) > .5)[0][-1]))
    return c[y0:y1, :, None], a[y0:y1, :, None], y0, y1

ZOOM = {3: "w=1242:h=2208"}, {3: "crop=1080:1920:50:0,"}             # the first catcher stands tall: a closer, lower crop leaves room for the title

def load(clip, a, b):
    """60 fps RGB frames of one clip between a and b, as (first time, array)."""
    a = max(0, a); vf = ("" if clip == 6 else HDR.replace("w=1080:h=1920", ZOOM[0].get(clip, "w=1080:h=1920")) + ZOOM[1].get(clip, "")) + "fps=60" + (",scale=1080:1920:flags=lanczos,unsharp=5:5:0.35:5:5:0" if clip == 6 else "")
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.4f}", "-i", f"{D}/{clip}/v", "-t", f"{b - a:.4f}", "-an", "-vf", vf + ",scale=in_color_matrix=bt709:in_range=tv",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, check=True).stdout
    return a, np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)

GRADE = np.clip(255 * (lambda x: x + .10 * (x - .5) * 4 * x * (1 - x))((np.arange(256) / 255.) ** .84), 0, 255).astype(np.uint8)
def grade(im):
    im = cv2.LUT(im, GRADE); g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); return cv2.addWeighted(im, 1.10, g, -.10, 0)

def pick(buf, t, n=1):
    a, f = buf; i = int(np.clip(round((t - a) * 60), 0, len(f) - 1)); n = min(n, len(f) - i)
    return f[i] if n <= 1 else np.mean(f[i:i + n], axis=0, dtype=np.float32).round().astype(np.uint8)

def slide(img, x, blur):
    """Move the picture x px sideways (mirrored beyond its edge) with a horizontal motion blur."""
    p = int(abs(x)) + int(blur) + 2; big = cv2.copyMakeBorder(img, 0, 0, min(p, W - 1), min(p, W - 1), cv2.BORDER_REFLECT_101); m = min(p, W - 1)
    if blur >= 2: big = cv2.blur(big, (int(blur) | 1, 1))
    s = int(np.clip(m - round(x), 0, 2 * m)); return big[:, s:s + W]

def source(s):
    k = s["kind"]
    if k == "throw": return 6, s["src"] + s["a"] - s["K"] - .05, s["src"] + s["b"] - s["K"] + .15
    return s["clip"], 0, 3.1

def shot(s, buf, T, n):
    k = s["kind"]
    if k == "throw":
        im = grade(pick(buf, s["src"] + T - s["K"])); left = s["fb"] - n                    # frames until the cut
        if left <= len(VEL):
            j = len(VEL) - left; x = sum(VEL[:j + 1]) * W; return slide(im, -s["pan"] * x, VEL[j] * W * .75)
        j = n - s["fa"]
        if s.get("settle") and j < 5: back = [.34, .24, .14, .07, .02]; return slide(im, s["settle"] * sum(back[j + 1:]) * W * .8, back[j] * W * .6)
        return im
    if T < s["L"]:                                                                                  # still panning: blend the frames a slower shutter would have caught
        im = pick(buf, s["s"] - (s["L"] - T) * s["v"], max(2, round(2 * s["v"]))); j = n - s["fa"]
        return slide(im, 0, (.16, .08)[j] * W) if j < 2 else im
    back = s.get("back", 0); hold = s["b"] - back - s["L"]; avail = s["end"] - s["s"]; t = T - s["L"]
    if s.get("freeze"):                                                                             # short clip, long hold: slow down, then keep the last picture with a slight push in
        im = pick(buf, s["s"] + min(t if t < .3 else .3 + (t - .3) / 2, avail)); z = 1 + .05 * t / hold
        return cv2.warpAffine(im, np.float32([[z, 0, .45 * W * (1 - z)], [0, z, .10 * H * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC)
    if t >= hold: return pick(buf, s["end"] + t - hold, 2)
    x = float(np.clip(2 * avail - hold, 0, hold))                                                   # real speed first, then half speed so the pose lasts until the beat
    return pick(buf, s["s"] + (t if t < x else x + (t - x) / 2))

TC, TA, TY0, TY1 = title()
def lettered(im):
    im = im.copy(); im[TY0:TY1] = (im[TY0:TY1] * (1 - TA) + TC * TA).round().astype(np.uint8); return im

def frames():
    bufs = None; prev = None; cur = max(i for i, s in enumerate(SHOTS) if s["fa"] <= FA); buf = load(*source(SHOTS[cur]))
    for n in range(FA, FB):
        T = T0 + n / FPS + 1e-4
        if cur + 1 < len(SHOTS) and n >= SHOTS[cur + 1]["fa"]: cur += 1; buf = load(*source(SHOTS[cur])) if bufs is None else bufs; bufs = None
        im = shot(SHOTS[cur], buf, T, n)
        if cur + 1 < len(SHOTS) and SHOTS[cur]["kind"] == "throw" and n + 1 == SHOTS[cur + 1]["fa"]:   # last frame of the throw already holds a little of the next picture
            bufs = load(*source(SHOTS[cur + 1])); nx = SHOTS[cur + 1]; im = cv2.addWeighted(im, .6, slide(pick(bufs, nx["s"] - (nx["L"] - T) * nx["v"], 2), 0, .2 * W), .4, 0)
        yield n, T, lettered(im)

af = f"atrim={T0}:{T1},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={T1 - T0 - .03:.3f}:d=0.03"
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + (["-i", f"{D}/0/v", "-map", "0:v", "-map", "1:a:0", "-af", af] if FA == 0 and FB == N else []) + [
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
    "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-frames:v", str(FB - FA), OUT], stdin=subprocess.PIPE)
for n, T, im in frames(): enc.stdin.write(np.ascontiguousarray(im).tobytes())
enc.stdin.close(); sys.exit(enc.wait())
