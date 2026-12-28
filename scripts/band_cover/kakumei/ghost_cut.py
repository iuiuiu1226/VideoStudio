"""Pictures of the official film made ready for ghosts.py.      usage: ghost_cut.py KIND OUT_FOLDER SOURCE [first last]
figure  SOURCE: folder with f_000.png and m_000.png (picture and mask, BiRefNet): the figure is solid, the shine round it stays light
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


if kind == "figure":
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
