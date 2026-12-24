"""Cut the anime logo out of its polka-dot card. Usage: make_logo.py CARD_FRAME.png OUT.png (960 x 440 frame at 235.2 s of the anime clip)"""
import cv2, sys, numpy as np
im = cv2.imread(sys.argv[1]).astype(np.float32)[4:436, 92:870]; bg = im[210:225, 20:40].mean((0, 1)); lo = cv2.resize(im[95:300, 60:700], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
a = ((np.abs(lo - bg).max(2) > 26) & ~(np.abs(lo - np.float32([178, 160, 245])).max(2) < 48)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(a); a = np.isin(l, [i for i in range(1, n) if st[i, 4] > 2600]).astype(np.uint8)
a |= cv2.dilate((lo.max(2) < 120).astype(np.uint8), np.ones((7, 7), np.uint8)); cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = np.zeros(a.shape, np.uint8); [cv2.drawContours(m, [c], -1, 255, -1) for c in cs if cv2.contourArea(c) > 60]
m = cv2.GaussianBlur(m, (0, 0), 1.3); y, x = np.where(m > 20); s = slice(y.min(), y.max() + 1), slice(x.min(), x.max() + 1); lo = np.clip(lo + .5 * (lo - cv2.GaussianBlur(lo, (0, 0), 2)), 0, 255); cv2.imwrite(sys.argv[2], np.dstack([lo, m.astype(np.float32)])[s].astype(np.uint8)); print(m[s].shape)
