"""Pictures of the official film made ready for ghosts.py.      usage: ghost_cut.py KIND OUT_FOLDER SOURCE [first last]
figure  SOURCE: folder with f_000.png and m_000.png (picture and mask, BiRefNet): the figure is solid, the shine round it stays light
cut     SOURCE: the same folder, by the mask alone, without the green of the background between the fingers; a number after it: hair darker than this (blue + green + red) that the mask took for night; "green": leave the green in (Momo's earrings); "cap": fingers and hair that the film's upper edge cuts off get a round end; "fire": red shine round it instead of violet
face    SOURCE: film: the red face of Turbo Granny, pictures in LIST ("32,33,42"), laid over each other so that only the hair moves; it dissolves to the sides and the dark stays half see-through
saucer  SOURCE: film: the rim of the flying saucer, solid"""
import cv2, glob, numpy as np, os, sys

kind, out, src = sys.argv[1:4]; os.makedirs(out, exist_ok=True); sm = lambda v, a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((v - a) / (b - a), 0, 1)); blur = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)
def save(n, c, a, g): cv2.imwrite(f"{out}/c_{n:03d}.png", (np.clip(np.dstack([c * a[..., None], a]), 0, 1) * 255 + .5).astype(np.uint8)); cv2.imwrite(f"{out}/g_{n:03d}.png", (np.clip(g, 0, 1) * 255 + .5).astype(np.uint8))
def whole(m, crumb, hole):
    """The mask without crumbs and without holes smaller than these."""
    m = (m > .5).astype(np.uint8)
    for v, least in ((0, hole), (1, crumb)):
        n, L, st, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=4); small = [i for i in range(1, n) if st[i, 4] < least]; m[np.isin(L, small)] = 1 - v
    return m.astype(np.float32)


if kind == "cut":
    for n, p in enumerate(sorted(glob.glob(src + "/f_*.png"))):
        f = cv2.imread(p); m = cv2.imread(p.replace("f_", "m_"), 0).astype(np.float32) / 255
        green = "green" in sys.argv[4:]
        if "cap" in sys.argv[4:]:
            f, m = (cv2.copyMakeBorder(v, 90, 0, 0, 0, cv2.BORDER_REPLICATE) for v in (f, m)); on = np.flatnonzero(np.diff(np.r_[0, m[90] > .5, 0])); print(n, "cut off at the top:", [(int(a), int(b)) for a, b in zip(on[::2], on[1::2])]); Y, X = np.mgrid[:90, :f.shape[1]].astype(np.float32); top = np.zeros_like(m[:90])
            for a, b in zip(on[::2], on[1::2]): r = (b - a) / 2; high = min(r, 78); big = (r * r + high * high) / (2 * high); top = np.maximum(top, np.clip(big - np.hypot(X - (a + b - 1) / 2, Y - 90 - big + high) + .5, 0, 1))  # an arc over the gap
            m[:90] = top
        if len(sys.argv) > 4 and sys.argv[4].isdigit():
            s = cv2.GaussianBlur(cv2.medianBlur(f, 9), (0, 0), 1.5).astype(np.float32).sum(2); near = cv2.dilate((m > .5).astype(np.uint8), np.ones((331, 331))) > 0; near[len(f) * 2 // 5:] = False; hair = blur(whole((s < float(sys.argv[4])) & near, 20000, 9000), 1.6); solid = hair > .9; f[solid & (f.max(2) > 45) & (m < .3)] = np.median(f[solid], 0); m = np.maximum(m, hair); m = np.maximum(m, blur(cv2.morphologyEx((m > .4).astype(np.float32), cv2.MORPH_CLOSE, np.ones((13, 13))), 1.))
        f = f.astype(np.float32) / 255; q = blur(f, .8); m *= 1 - (not green) * sm(q[..., 1] - np.maximum(q[..., 0], q[..., 2]), .03, .07); body = whole(m, 9000, 60); a = np.clip(blur(cv2.erode(body, np.ones((3, 3))), 1.) * .5 + sm(m, .35, .8) * .5 * cv2.dilate(body, np.ones((5, 5))) + .5 * (cv2.erode(body, np.ones((9, 9))) > .5), 0, 1); low = (1 - sm(np.arange(len(f), dtype=np.float32) / len(f), .84, 1))[:, None]; a *= low; halo = blur(body, 26)[..., None] * (1 - a[..., None]); save(n, f, a, halo * low[..., None] * np.float32([.1, .2, 1.] if "fire" in sys.argv[4:] else [1., .55, .62]) * (.75 if "fire" in sys.argv[4:] else .55))
elif kind == "face":
    I = [int(v) for v in sys.argv[4].split(",")]; c = cv2.VideoCapture(src); F = []
    for i in I: c.set(1, i); F.append(c.read()[1])
    ref = F[len(F) // 2]; orb = cv2.ORB_create(3000); k0, d0 = orb.detectAndCompute(ref[:, 300:1850], None); h, w = ref.shape[:2]; Y, X = np.mgrid[:h, :w].astype(np.float32); X /= w; Y /= h
    for n, f in enumerate(F):
        k1, d1 = orb.detectAndCompute(f[:, 300:1850], None); q = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, True).match(d1, d0), key=lambda v: v.distance)[:500]; p1, p0 = (np.float32([k[getattr(v, s)].pt for v in q]) + [300, 0] for k, s in ((k1, "queryIdx"), (k0, "trainIdx"))); M, ok = cv2.estimateAffinePartial2D(p1, p0, ransacReprojThreshold=3); f = cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255; print(I[n], round(float(M[0, 0]), 3), int(ok.sum()))
        red = f[..., 2]; mid = np.abs(X - .5) * 2; soft = (1 - sm(mid, .66, .95)) * sm(Y, 0, .3) * (1 - sm(Y, .82, 1)); inner = (1 - sm(np.hypot((X - .5) / .36, (Y - .55) / .6), .8, 1.05)); a = np.maximum(sm(blur(red, 1), .25, .6), .72 * inner) * soft; save(n, f, a, np.zeros_like(f))
elif kind == "figure":
    for n, p in enumerate(sorted(glob.glob(src + "/f_*.png"))):
        f = cv2.imread(p).astype(np.float32) / 255; m = cv2.imread(p.replace("f_", "m_"), 0).astype(np.float32) / 255; q = blur(f, .8); red = q[..., 2]; r = sm(red, .13, .2)  # night, trees and shine have next to no red in them, the figure has; the model settles what is in between
        black = sm(.2 - q[..., 0], 0, .04); black[int(len(f) * .72):] = 0; body = whole(np.maximum(np.maximum(r, black), m * (red > .1)), 9000, 5000); a = blur(cv2.erode(body, np.ones((3, 3))), .9)  # black: lines and collar; low down it would be the trees
        bg = np.median(f[:120].reshape(-1, 3), 0); v = np.clip((f[..., 1] - bg[1]) * 1.5, 0, 1) * blur(cv2.dilate(body, np.ones((61, 61))), 14) * (1 - a); save(n, f, a, v[..., None] * np.float32([1., .82, .12]))
else:
    c = cv2.VideoCapture(src); a0, b0 = int(sys.argv[4]), int(sys.argv[5]); c.set(1, a0)
    for n in range(b0 - a0):
        f = c.read()[1].astype(np.float32) / 255; h, w = f.shape[:2]; Y, X = np.mgrid[:h, :w].astype(np.float32); X /= w; Y /= h
        edge = np.interp(X[0], [0, .325, .35, .4, .45, .52, .6, .7, .8, .9, 1.], [-.1, -.02, .06, .115, .13, .15, .172, .186, .182, .165, .13]); save(n, f, sm(edge[None] - Y, 0, .006) * sm(X, .318, .33), np.zeros_like(f))
print(out, len(glob.glob(out + "/c_*.png")))
