"""Cut the live film of シルエット (KANA-BOON, NARUTO 疾風傳): the band as Team 7, leaves, brush writing, and the last picture as the photo in the team's frame.

Built on ../kakumei/render.py (same plan.json, same usage: film.py plan.json OUT.mp4 [--range a,b | --stills t1,t2,...], or OUT.wav --sound); what is new in the plan:
  kin, leaves   see brush.py
  duo    [{at, to, come, go, cells: [{at, poly: [[x, y], ...], play: [[out time, film, second of it, fx, fy, zoom], ...], from: "left"/"right"/"top"/"cut", creep, name: [text, x, y, size]}, ...]}, ...]
         a page of slanted fields that come in one after the other: a drawn figure beside the member who looks like it
  smoke  [[at, x, y, size], ...]      the white puff of a shadow clone
  photo  {at, back, folder}           at `at` the picture stops; in `back` seconds the lens goes back until it is the photo in the frame (pictures of plate.py)
  title  {at}                         the anime's title comes after the photo
"""
import cv2, json, numpy as np, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(here, "..", "kakumei")]
import words, brush, render as R
from words import W, H, K, ease

P, FPS = R.P, R.FPS; base_lay, base_picture, base_view = R.lay, R.picture, R.view; ST = {}; R.kinetic.items = lambda L, t: brush.items(L, t, [] if ST.get("bare") else P.get("leaves", [])); R.RED, R.TEAL = np.float32([38, 132, 255]), np.float32([255, 255, 255])
PUFF = np.random.default_rng(11).random((30, 6))


def edge(poly, dx=0, dy=0): return np.int32(np.round((np.float64(poly) + [dx, dy]) * K * 16))


def duo(T, p, t):
    a, b = R.moves(p, t); x = R.side(p, a, b); G = T.copy() if x or p.get("over") else np.zeros_like(T); names = []; M = np.zeros((H, W), np.float32)
    for n, c in enumerate(p["cells"]):
        v = t - c["at"]
        if v < -1e-6: continue
        q = np.float64(c["poly"]); x0, y0 = np.floor(q.min(0)); x1, y1 = np.ceil(q.max(0)); w, h = round((x1 - x0) * K), round((y1 - y0) * K); i = [i for i, s in enumerate(c["play"]) if s[0] <= t + 1e-6 or i == 0][-1]; at, film, sec, fx, fy, z = c["play"][i]; f = R.clip(film, f"{p['at']}/{n}").at(round((sec + max(t - at, 0)) * FPS)); f = R.cut(f, R.window(f.shape, z * (1 + c.get("creep", .03) * (t - at)), fx, fy, w, h), w, h).astype(np.float32)
        if len(c["play"]) > 1 and i and t - at < .14: f += (255 - f) * (.75 * (1 - (t - at) / .14)) ** 1.5          # a short light when the figure in the field changes
        e = float(np.exp(-(v * FPS + .4) / 1.7)) if c.get("from", "cut") != "cut" else 0; e = 0 if e < .004 else e; dx = {"left": -1, "right": 1}.get(c.get("from"), 0) * e * 1080; dy = -e * 1920 if c.get("from") == "top" else 0; f = R.whip(f, dx * .1 * K); m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [edge(q, dx, dy)], 1., cv2.LINE_AA, 4); s = np.float32([[1, 0, (x0 + dx) * K], [0, 1, (y0 + dy) * K]]); f = cv2.warpAffine(f, s, (W, H), borderMode=cv2.BORDER_REPLICATE); G += (f - G) * m[..., None]
        for wide, col in ((17, (12, 10, 14)), (5, tuple(float(k) for k in R.RED) if n % 2 == 0 else (255., 255., 255.))):
            L = np.zeros((H, W), np.float32); cv2.polylines(L, [edge(q, dx, dy)], True, 1., max(1, round(wide * K)), cv2.LINE_AA, 4); G += (np.float32(col) - G) * L[..., None]
        if "name" in c: names.append((c, v))
    for c, v in names: brush.write(G, *c["name"], v - .1)
    if x:
        n = round(x * W); M = np.zeros_like(T); (M.__setitem__((slice(None), slice(n, None)), G[:, :W - n]), M.__setitem__((slice(None), slice(0, n)), T[:, W - n:])) if n > 0 else (M.__setitem__((slice(None), slice(0, W + n)), G[:, -n:]), M.__setitem__((slice(None), slice(W + n, None)), T[:, :-n])) if n else None; a2, b2 = R.moves(p, t - 1 / FPS); G = R.whip(M if n else G, (x - R.side(p, a2, b2)) * W * .55)
    T[:] = G


def drawn(play, t, who, y0, y1, full):
    """As in render.py; a fifth value of the entry lets the lens go slowly into the picture (share a second), so that a held drawing never stands still."""
    i = [i for i, p in enumerate(play) if p[0] <= t + 1e-6 or i == 0][-1]; at, film, sec, fx, push = (list(play[i]) + [0])[:5]; u = max(t - at, 0); f = R.clip(film, who).at(round((sec + u) * FPS)); a, b = round(y0 * K), round(y1 * K)
    return R.cut(f, R.window(f.shape, 1 + push * u, .5 + (fx - .5) * full, .5, W, b - a), W, b - a).astype(np.float32), a, b


def veil(T, t):
    """A drawn scene laid half transparent over the live picture, which goes soft below it: it covers something (a hand on a phone) and carries over into the next shot.
    veil [{at, to, film, sec, fx: [[t, v], ...], rows: [top, bottom], feather, much, over: [x, y, radius, much], soft, fin, fout}]"""
    for v in P.get("veil", []):
        if not v["at"] <= t < v["to"]: continue
        a = ease((t - v["at"]) / v["fin"]) * (1 - ease((t - v["to"] + v["fout"]) / v["fout"])); y0, y1 = (round(y * K) for y in v["rows"]); f = R.clip(v["film"], "veil").at(round((v["sec"] + t - v["at"]) * FPS)); f = R.cut(f, R.window(f.shape, 1 + .03 * (t - v["at"]), R.val(v["fx"], t), .5, W, y1 - y0), W, y1 - y0).astype(np.float32)
        y, x = np.mgrid[y0:y1, 0:W].astype(np.float32) / K; ox, oy, rad, most = v["over"]; A = v["much"] + (most - v["much"]) * np.exp(-((x - ox) ** 2 + (y - oy) ** 2) / rad ** 2 * .7); e = np.clip((y - v["rows"][0]) / v["feather"], 0, 1); A *= a * e * e * (3 - 2 * e)
        G = T[y0:y1]; G += ((cv2.GaussianBlur(G, (0, 0), .01 + v["soft"] * K * a) - G) * (e * e * (3 - 2 * e))[..., None]) if a > .02 else 0; G += (f - G) * A[..., None]


def lay(T, t):
    veil(T, t); base_lay(T, t)
    for p in P.get("duo", []):
        if p["at"] - 1e-6 <= t < p["to"] - 1e-6: duo(T, p, t)


def smoke(T, t):
    for at, x, y, size in P.get("smoke", []):
        v = t - at
        if not 0 <= v < .62: continue
        q = .5; h, w = round(H * q), round(W * q); k = K * q; a, C = np.zeros((h, w), np.float32), np.zeros((h, w, 3), np.float32); out = 1 - np.exp(-v / .07); gone = ease((v - .16) / .46)
        for r_, th, sz, ph, dl, up in PUFF[PUFF[:, 5].argsort()[::-1]]:
            d = size * (.62 * r_ ** .6) * (.55 + .45 * out + .5 * gone); cx, cy = x + d * np.cos(6.283 * th), y + d * .8 * np.sin(6.283 * th) - 70 * gone * up; r = size * (.13 + .17 * sz) * (.35 + .65 * out) * (1 - .55 * gone * (.6 + dl)); r = max(r, 1); m, l = np.zeros_like(a), np.zeros_like(a); f = lambda im, X, Y, RR: cv2.circle(im, (int(X * k * 16), int(Y * k * 16)), int(max(RR, 1) * k * 16), 1., -1, cv2.LINE_AA, 4); f(m, cx, cy, r); f(l, cx - .1 * r, cy - .13 * r, .86 * r); C += (np.float32([238, 230, 224]) - C) * m[..., None]; C += (np.float32([255, 254, 253]) - C) * (l * m)[..., None]; a = np.maximum(a, m)
        C = cv2.GaussianBlur(C, (0, 0), 7 * k); a = cv2.GaussianBlur(a, (0, 0), (3 + 16 * gone) * k + .3) * (1 - ease((v - .24) / .38)); T += (cv2.resize(C, (W, H), interpolation=cv2.INTER_LINEAR) - T) * cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]




def beat(t):
    """Number of the beat at t, with its fraction."""
    b = ST.setdefault("beats", None) or ST.__setitem__("beats", json.load(open(P["sway"]["beats"]))) or ST["beats"]; return float(np.interp(t, b, range(len(b))))


def sway(t):
    """The live picture swings like someone who moves with the song: a pendulum whose foot is below the picture, to one side and back in four beats; over sixteen beats the lens goes to the singer and back."""
    o = P.get("sway")
    if not o: return np.eye(3)
    a, n, k = R.val(o["much"], t), beat(t), R.shot(t)[2]; near = 0 if k.get("smear") else .45 if "zoom" in k else 1; th = np.radians(o["turn"]) * a * np.sin(np.pi * n / 2); c, d = np.cos(th), np.sin(th); px, py = 540 * K, o["foot"] * K; turn = np.float64([[c, -d, px - c * px + d * py], [d, c, py - d * px - c * py], [0, 0, 1]])
    at = lambda z, x, y: np.float64([[z, 0, x * K * (1 - z)], [0, z, y * K * (1 - z)], [0, 0, 1]]); x = R.val(o["singer"], t) * 1080 if near == 1 else 540; return turn @ at(o["margin"], 540, 960) @ at(1 + o["near"] * a * near * (1 - np.cos(np.pi * n / 8)) / 2, x, 800)


def view(t): sh, M = base_view(t); return sh, (sway(t) @ np.vstack([M, [0, 0, 1]]))[:2]


def lens(t):
    """As in render.py, with the swing."""
    k = R.shot(t)[2]; sh, M = base_view(t); L = [M]
    if k.get("smear"): u = t - .5 / FPS; Z = R.window(sh, *(R.val(k.get(n, d), u) for n, d in (("zoom", 1), ("cx", .5), ("cy", .5)))); L = L if abs(M[0, 0] / Z[0, 0] - 1) < .002 else [Z + (M - Z) * i for i in np.linspace(0, 1, 9)]
    return [(sway(t) @ np.vstack([m, [0, 0, 1]]))[:2] for m in L]


def ending(t):
    """The last picture becomes the photo in the frame; then the anime's title."""
    p, o = P.get("photo"), P["title"]; D = (p or o)["folder"]; L = lambda n, f=1: ST.setdefault(n, None) if ST.get(n) is not None else ST.__setitem__(n, cv2.resize(cv2.imread(f"{D}/{n}.png", f), (W, H), interpolation=cv2.INTER_AREA if K < 2 else cv2.INTER_LINEAR).astype(np.float32)) or ST[n]; u = t - (p or o)["at"]; T = np.zeros((H, W, 3), np.float32); q1 = ease((t - o["at"]) / .55)
    if q1 < 1 and not p: ST["bare"] = 1; T = base_picture(min(t, o["last"])).astype(np.float32); ST.pop("bare")          # no photo: the band's last picture passes into the title
    elif q1 < 1:
        if "live" not in ST: ST["live"] = base_picture(p["at"]).astype(np.float32); ST["quad"] = np.float32(json.load(open(D + "/quad.json")))
        F = ST["live"]; e = ease((u - .1) / p["back"]); e = 1 - (1 - e) ** 1.4; y0, y1 = p["part"]; c = np.float32([[0, y0], [1080, y0], [1080, y1], [0, y1]]); q = ST["quad"]; c0 = (q.mean(0) - 540) * 0; now = c + (q - c) * e; z = 1 + .02 * max(u - p["back"], 0); now = (now - [540, 900]) * z + [540, 900] + c0; X = cv2.getPerspectiveTransform(q * K, np.float32(now) * K); Y = cv2.getPerspectiveTransform(c * K, np.float32(now) * K); wp = lambda im, M, b=cv2.BORDER_REPLICATE: cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=b)
        plate, hand = wp(L("plate"), X), wp(L("hand", -1), X, cv2.BORDER_CONSTANT); one = np.zeros((H, W), np.float32); cv2.fillConvexPoly(one, np.int32(np.round(now * K * 16)), 1., cv2.LINE_AA, 4); live = wp(F, Y); T = plate + (live - plate) * one[..., None]; th = hand[..., 3:] / 255; T += (hand[..., :3] - T) * th; g = ease((e - .02) / .3)
        if g < 1: T += (live - T) * (1 - g)
        T += (255 - T) * max(0, 1 - u / .22) ** 1.6 * .92
        if "name" in p: brush.write(T, *p["name"], u - p["back"] * .8, 1.06)
    if q1 > 0:
        v = t - o["at"]; bg, lg = L("sky"), L("logo", -1); B = bg.copy(); s = 1.05 - .05 * ease(v / .9) + .008 * v; M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H * .47 * (1 - s)]]); g = cv2.warpAffine(lg, M, (W, H), flags=cv2.INTER_LINEAR); al = g[..., 3:] / 255 * ease((v - .12) / .45); B += (g[..., :3] - B) * al; r = np.random.default_rng(3).random((60, 5)); em = np.zeros((H // 2, W // 2), np.float32)
        for x, y, z, sp, ph in r: yy = (y - v * (.05 + .1 * sp)) % 1; cv2.circle(em, (int((x * 1080 + 26 * np.sin(2 * v + 6 * ph)) * K / 2 * 16), int(yy * 1920 * K / 2 * 16)), int((1.5 + 4 * z) * K / 2 * 16), float(.35 + .6 * z) * (.6 + .4 * np.sin(9 * v + 6 * ph)), -1, cv2.LINE_AA, 4)
        em = cv2.GaussianBlur(em, (0, 0), 1.1 * K) + cv2.GaussianBlur(em, (0, 0), 6 * K) * 1.2; B += cv2.resize(np.clip(em, 0, 1), (W, H))[..., None] * np.float32([70, 170, 255]) * (1 - al * .8); T = T * (1 - q1) + B * q1
    for lay_, g, x, y, sc, turn, a, sq, fl in brush.leaves(P.get("leaves", []), t): words.put(T, brush.squeeze(g, fl), x, y, sc, turn, a, 1)
    k = P.get("black", 0); T *= ease((P["end"] - 1 / FPS - t) / k) if k and t > P["end"] - k else 1
    return np.clip(T + .5, 0, 255).astype(np.uint8)


def picture(t):
    if "title" in P and t >= P.get("photo", P["title"])["at"] - 1e-6: return ending(t)
    T = base_picture(t)
    if any(0 <= t - s[0] < .62 for s in P.get("smoke", [])): T = T.astype(np.float32); smoke(T, t); T = np.clip(T + .5, 0, 255).astype(np.uint8)
    return T


R.lay, R.view, R.lens, R.drawn = lay, view, lens, drawn; R.TOP = 0          # the panels start at the very top of the picture
if __name__ == "__main__":
    OUT, MODE = R.OUT, R.MODE; END = P["end"]
    if MODE == "--sound": subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", P["wav"], "-af", f"atrim=0:{P['sound_to']},afade=t=in:d=0.02,afade=t=out:st={P['sound_to'] - P['fade_out']}:d={P['fade_out']}:curve=qsin,apad=whole_dur={END}", "-c:a", "pcm_s16le", OUT], check=True); sys.exit()
    if MODE == "--stills":
        for t in map(float, sys.argv[4].split(",")): cv2.imwrite(f"{OUT}_{t:06.2f}.png", picture(t))
        sys.exit()
    a, b = map(float, sys.argv[4].split(",")) if MODE == "--range" else (0, END); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", P.get("preset", "medium"), "-crf", os.environ.get("CRF", "17"), "-threads", "2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", OUT], stdin=subprocess.PIPE)
    for n in range(round(a * FPS), round(b * FPS)): e.stdin.write(picture(n / FPS).tobytes())
    e.stdin.close(); sys.exit(e.wait())
