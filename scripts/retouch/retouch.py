"""Soften nasolabial folds given MediaPipe face-mesh landmarks (468/478 pts, image coords).

Method: inside a soft band along each fold, fill narrow dark valleys with a
morphological closing (black top-hat) on a lightly pre-blurred luminance and
add that lift back. It only ever brightens creases, keeps skin texture, and
never paints over lips, nostrils or non-skin pixels (hair, mic, teeth)."""
import cv2, numpy as np

FOLD_L = [203, 206, 216, 212]
FOLD_R = [423, 426, 436, 432]
LIPS = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
NOSE = [48, 64, 98, 97, 2, 326, 327, 294, 278, 219, 439, 129, 358]

def gblur(a, s):
    k = int(s * 3) * 2 + 1
    return cv2.GaussianBlur(a, (k, k), s)

def _poly_mask(pts, idx, shape, ox, oy, hull=False):
    m = np.zeros(shape, np.float32); p = pts[idx] - [ox, oy]
    if hull: p = cv2.convexHull(p.astype(np.float32)).reshape(-1, 2)
    cv2.fillPoly(m, [np.round(p * 4).astype(np.int32)], 1.0, lineType=cv2.LINE_AA, shift=2)
    return m

def fold_mask(pts, shape, ox, oy, fw, width=0.11, ext_top=0.30, ext_bot=0.35):
    m = np.zeros(shape, np.float32)
    for path in (FOLD_L, FOLD_R):
        p = pts[path].copy()
        top = p[0] + (p[0] - p[1]) * ext_top
        bot = p[-1] + (p[-1] - p[-2]) * ext_bot
        poly = np.vstack([top, p, bot]) - [ox, oy]
        cv2.polylines(m, [np.round(poly * 4).astype(np.int32)], False, 1.0, thickness=max(2, int(fw * width)),
                      lineType=cv2.LINE_AA, shift=2)
    m = gblur(m, fw * 0.03)
    k = np.ones((3, 3), np.uint8)
    lips = gblur(cv2.dilate(_poly_mask(pts, LIPS, shape, ox, oy), k, iterations=max(1, int(fw * 0.02))), fw * 0.012)
    nose = gblur(cv2.dilate(_poly_mask(pts, NOSE, shape, ox, oy, hull=True), k, iterations=max(1, int(fw * 0.01))), fw * 0.015)
    return np.clip(m * (1 - lips) * (1 - nose), 0, 1), np.clip(lips + nose, 0, 1)

def retouch_face(img, pts, strength=1.0, fade=1.0, width=0.11, valley=0.075, max_lift=28.0, ext_top=0.30, ext_bot=0.35, line_thresh=4.0):
    """img: HxWx3 uint8 RGB, modified in place. pts: Nx2 float landmarks. Returns (box, mask) or None."""
    H, W = img.shape[:2]
    fw = float(np.linalg.norm(pts[234] - pts[454]))
    if fw < 40 or strength * fade <= 0: return None
    x0, y0 = int(max(0, pts[:, 0].min() - fw * 0.15)), int(max(0, pts[1, 1] - fw * 0.35))
    x1, y1 = int(min(W, pts[:, 0].max() + fw * 0.15)), int(min(H, pts[152, 1] + fw * 0.05))
    if x1 - x0 < 10 or y1 - y0 < 10: return None
    crop = img[y0:y1, x0:x1]
    M, protect = fold_mask(pts, crop.shape[:2], x0, y0, fw, width, ext_top, ext_bot)
    if M.max() < 1e-3: return None
    lab = cv2.cvtColor(crop, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[..., 0]
    sel = M > 0.5
    skin = np.median(lab[sel], axis=0) if sel.sum() > 20 else np.median(lab.reshape(-1, 3), axis=0)
    # skin-likeness judged on a blurred copy, so a thin, redder crease core still counts as skin
    labb = gblur(lab, fw * 0.025)
    dchroma = ((labb[..., 1:] - skin[1:]) ** 2).sum(-1)
    w = np.exp(-dchroma / (2 * 16.0 ** 2)) * (labb[..., 0] > skin[0] * 0.45)   # not hair/teeth/mic
    Ls = gblur(L, max(0.7, fw * 0.004))                                 # ignore pore-scale texture
    ks = max(3, int(fw * valley) | 1)
    closed = cv2.morphologyEx(Ls, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks)))
    lift = gblur(closed - Ls, max(0.6, fw * 0.004))
    # thin crease cores are deeper in L than in the blurred Ls: fill what is clearly darker than its
    # immediate surroundings (threshold keeps normal pores/texture), capped by the closing envelope
    Lr = gblur(L, max(1.0, fw * 0.012))
    core = np.clip(Lr - L - line_thresh, 0, None)
    lift = np.clip(np.minimum(lift + core, np.clip(closed - L, 0, None)), 0, max_lift * 255 / 100)
    a = strength * fade * M * gblur(w.astype(np.float32), fw * 0.01)
    lab[..., 0] = np.clip(L + a * lift, 0, 255)
    # lifted crease pixels take on the surrounding skin colour instead of turning pale
    ss = fw * 0.05; ws = w.astype(np.float32) * (1 - protect)
    ab_ref = gblur(lab[..., 1:] * ws[..., None], ss) / (gblur(ws, ss)[..., None] + 1e-4)
    t = (a * np.clip(lift / (8 * 255 / 100), 0, 1))[..., None]
    lab[..., 1:] = lab[..., 1:] + t * (ab_ref - lab[..., 1:])
    img[y0:y1, x0:x1] = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)
    return (x0, y0, x1, y1), M
