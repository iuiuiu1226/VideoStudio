"""Pictures for the ending of film.py.      usage: plate.py FRAME.png TITLE.png OUT_FOLDER
FRAME: the scene with the team's photo in the hand (2622x1206, a picture of the recording); TITLE: the anime's title on its sky (cut to 2140x1074).
OUT: plate.png (the scene laid out in 2160x3840, its photo still in it), hand.png (the thumb that lies on the frame), quad.json (corners of the photo, px of 1080x1920), sky.png, logo.png"""
import cv2, json, numpy as np, os, sys

frame, title, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); a = cv2.imread(frame); W, H = 2160, 3840; x0, x1, top = 650, 1850, 760; s = W / (x1 - x0); y0, y1 = 50, 1125
q = (np.float32([[198, 305], [960, 150], [1062, 715], [308, 872]]) + [620, 80] - [x0, y0]) * s + [0, top]; json.dump((q / 2).tolist(), open(out + "/quad.json", "w"))
def lay(im, edge=420):
    """The scene across the picture; above and below it runs out into its own blurred colours."""
    r = cv2.resize(im[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(cv2.resize(cv2.resize(r, (7, 12), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 160).astype(np.float32) * .82; h = len(r); f = np.ones((h, 1, 1), np.float32); f[:edge, 0, 0] = np.linspace(0, 1, edge); f[-edge:, 0, 0] = np.linspace(1, 0, edge); b[top:top + h] += (r - b[top:top + h]) * f; return b
cv2.imwrite(out + "/plate.png", np.clip(lay(a), 0, 255).astype(np.uint8)); th = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(th, [np.int32([[200, 800], [236, 728], [262, 700], [288, 700], [302, 722], [301, 770], [290, 815], [262, 858], [245, 870], [200, 900]]) + [620, 80]], 255, cv2.LINE_AA)
t = cv2.resize(th[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); r = cv2.resize(a[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); g = np.zeros((H, W, 4), np.uint8); g[top:top + len(r), :, :3] = r; g[top:top + len(r), :, 3] = cv2.GaussianBlur(t, (0, 0), 2.2); cv2.imwrite(out + "/hand.png", g)
# the title: letters with their blue shadow, cut from the painted sky; the sky itself is drawn again for the tall picture
b = cv2.imread(title); hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); cv2.imwrite(out + "/title_src.png", b); print("plate drawn", b.shape)
x0, x1, y0, y1 = 120, 1970, 40, 966; s = W / (x1 - x0); g = cv2.resize(b[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); h = len(g); top = round(H * .47 - h * .5); f = np.ones((h, 1), np.float32); n = 170; f[:n, 0] = np.linspace(0, 1, n); f[-70:, 0] = np.linspace(1, 0, 70); f = f * f * (3 - 2 * f)
logo = np.zeros((H, W, 4), np.uint8); logo[top:top + h, :, :3] = g; logo[top:top + h, :, 3] = np.round(f * 255); cv2.imwrite(out + "/logo.png", logo)
side = np.float32(b[:, 30:220]).mean(1); side = cv2.GaussianBlur(side.reshape(-1, 1, 3), (0, 0), 40)[:, 0]; row = (np.arange(H) - top) / s + y0; row = np.where(row < y0, y0 + (row - y0) * .12, np.where(row > y1, y1 + (row - y1) * .1, row)); sky = np.stack([np.interp(row, np.arange(len(side)), side[:, k]) for k in range(3)], 1)
dark = np.interp(np.arange(H), [0, top, top + h, H], [.42, 1, 1, .5])[:, None]; tex = np.random.default_rng(2).normal(0, 1, (H // 24, W // 40)).astype(np.float32); tex = cv2.resize(cv2.GaussianBlur(tex, (0, 0), 1.1), (W, H), interpolation=cv2.INTER_CUBIC); cv2.imwrite(out + "/sky.png", np.clip((sky * dark)[:, None] * (1 + .09 * tex[..., None]), 0, 255).astype(np.uint8))
