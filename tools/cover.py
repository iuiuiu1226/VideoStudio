#!/usr/bin/env python3
"""BK 學員分享系列封面（固定版型，直式 1080x1920）。

版型：學員畫面當背景（下方漸層轉深色）→ 上方「Logo＋系列標籤」一列 → 中下方標題 → 副標。
     標題與副標都在畫面正中的 1:1 範圍內（y 420–1500），IG／FB 格狀牆不論裁成 3:4
     或正方形都不會被切到；Logo 與系列標籤那列在 3:4 內完整，正方形時整列裁掉、不會只剩一半。
每一集只要換設定檔裡的畫面、標題（lines）與副標。
grade（選填）是額外的調色（ffmpeg 濾鏡字串），例如臉色太蒼白時加一點對比、自然飽和度與暖色。
prefilter（選填）是縮放前的濾鏡，例如 atadenoise 用前後幾格合成降雜點，之後銳利化才不會把雜點放大。
insets（選填）是疊在畫面上的圓形小圖：[{"path", "cx", "cy", "d", "label", "label_style": "gold"|"gray"}]，
例如水結晶的對比圖；路徑相對於專案根目錄或絕對路徑。
mosaic（選填）是要打馬賽克的範圍：[[x, y, w, h], …]（封面座標），例如人物身上的名牌；在疊漸層與文字之前處理，
不會把標題一起打糊。block（選填，預設 12）是馬賽克格子大小。

用法：
  python3 tools/cover.py cuts/cover_vol01.json --src <素材資料夾> --font <字型檔> -o output/cover_vol01.jpg
"""
import argparse
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from build_segment import is_hdr, tonemap_chain

W, H = 1080, 1920
GOLD = (217, 180, 90)
NAVY = (13, 16, 24)
MAX_TEXT_W = 960


def grab(src, t, frame, grade=None, prefilter=None):
    vf = (f"crop={frame['w']}:{frame['h']}:{frame['x']}:{frame['y']},{prefilter + ',' if prefilter else ''}"
          f"scale={W}:{H}:flags=lanczos")
    trc = is_hdr(src)
    if trc:
        vf += "," + tonemap_chain(trc).rstrip(",")  # HDR 素材先轉成一般畫面，顏色才不會偏亮偏淡
    if grade:
        vf += "," + grade
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1",
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return Image.frombuffer("RGB", (W, H), raw)


def font(path, size, weight):
    f = ImageFont.truetype(path, size)
    f.set_variation_by_axes([weight])
    return f


def text_shadow(img, xy, txt, f, fill, anchor="mm", spacing=0, blur=10, alpha=170):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), txt, font=f, fill=(0, 0, 0, alpha), anchor=anchor,
                            spacing=spacing, align="center")
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, txt, font=f, fill=fill, anchor=anchor, spacing=spacing, align="center")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--src", required=True)
    ap.add_argument("--font", required=True)
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--bg", help="已經抓好的背景畫面（1080x1920，grab 的輸出），有給就不再從素材抓；只換標題時不用重新下載原檔")
    args = ap.parse_args()
    cfg = json.load(open(args.config, encoding="utf-8"))

    if args.bg:
        img = Image.open(args.bg).convert("RGBA")
    else:
        img = grab(f"{args.src}/{cfg['src']}", cfg["t"], cfg["frame"], cfg.get("grade"), cfg.get("prefilter")).convert("RGBA")
    # 馬賽克（例如名牌上的名字）：縮小再用最近點放大回去
    blk = cfg.get("block", 12)
    for x, y, w, h in cfg.get("mosaic", []):
        box = (int(x), int(y), int(x + w), int(y + h))
        reg = img.crop(box)
        small = reg.resize((max(1, round(reg.width / blk)), max(1, round(reg.height / blk))), Image.BOX)
        img.paste(small.resize(reg.size, Image.NEAREST), box[:2])
    # 漸層：上方略暗，中段以下逐漸轉成深藍黑，讓文字清楚
    y = np.linspace(0, 1, H)[:, None]
    a = np.clip(0.25 + np.maximum(0, (y - 0.42) / 0.38) * 0.75, 0, 0.94)
    a[: int(H * 0.2)] = np.maximum(a[: int(H * 0.2)], 0.35 * (1 - y[: int(H * 0.2)] / 0.2))
    ov = np.zeros((H, W, 4), np.uint8)
    ov[..., :3] = NAVY
    ov[..., 3] = (np.repeat(a, W, axis=1) * 255).astype(np.uint8)
    img.alpha_composite(Image.fromarray(ov, "RGBA"))
    d = ImageDraw.Draw(img)

    # 圓形小圖（例如完整／破碎的水結晶），外圈細框、下方標籤
    for ins in cfg.get("insets", []):
        dia = int(ins["d"])
        pic = Image.open(ins["path"]).convert("RGB")
        s = min(pic.size)
        pic = pic.crop(((pic.width - s) // 2, (pic.height - s) // 2, (pic.width + s) // 2, (pic.height + s) // 2))
        pic = pic.resize((dia, dia), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", (dia, dia), 0)
        ImageDraw.Draw(m).ellipse([0, 0, dia - 1, dia - 1], fill=255)
        pic.putalpha(m)
        x, y0 = int(ins["cx"] - dia / 2), int(ins["cy"] - dia / 2)
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([x + 6, y0 + 16, x + dia + 6, y0 + dia + 16], fill=(0, 0, 0, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
        img.alpha_composite(pic, (x, y0))
        ring = GOLD if ins.get("label_style", "gold") == "gold" else (175, 178, 188)
        d.ellipse([x - 3, y0 - 3, x + dia + 3, y0 + dia + 3], outline=ring, width=6)
        if ins.get("label"):
            f = font(args.font, 44, 800)
            tw = d.textlength(ins["label"], font=f)
            bx, by = ins["cx"], y0 + dia + 10
            bg = GOLD if ins.get("label_style", "gold") == "gold" else (90, 92, 104)
            fg = NAVY if ins.get("label_style", "gold") == "gold" else (255, 255, 255)
            d.rounded_rectangle([bx - tw / 2 - 30, by, bx + tw / 2 + 30, by + 70], radius=35, fill=bg)
            d.text((bx, by + 35), ins["label"], font=f, fill=fg, anchor="mm")

    # 系列標籤列：小 Logo＋「BK 測試｜學員分享」，整組置中（在 3:4 範圍內，正方形時整列裁掉）
    f_tag = font(args.font, 44, 700)
    tag = cfg.get("series", "BK 測試｜學員分享")
    ty = cfg.get("tag_y", 345)
    logo = Image.open(cfg["logo"]).convert("RGBA")
    lh2 = cfg.get("logo_h", 72)
    logo = logo.resize((int(logo.width * lh2 / logo.height), lh2), Image.LANCZOS)
    tw = d.textlength(tag, font=f_tag)
    if cfg.get("tag_style") == "pill":
        # 大 Logo＋金框膠囊標籤（使用者 2026/12/03 給的範例：Logo 比較明顯）
        px, gap = 34, 26
        pw, ph = tw + 2 * px, int(f_tag.size * 1.75)
        x0 = int(W / 2 - (logo.width + gap + pw) / 2)
        img.alpha_composite(logo, (x0, ty - lh2 // 2))
        pill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        bx0 = x0 + logo.width + gap
        pd.rounded_rectangle([bx0, ty - ph // 2, bx0 + pw, ty + ph // 2], radius=ph // 2, fill=(13, 16, 24, 150), outline=GOLD + (255,), width=3)
        img.alpha_composite(pill)
        text_shadow(img, (bx0 + pw / 2, ty), tag, f_tag, GOLD, anchor="mm", blur=6)
    else:
        gap = 18
        x0 = int(W / 2 - (logo.width + gap + tw) / 2)
        img.alpha_composite(logo, (x0, ty - lh2 // 2))
        text_shadow(img, (x0 + logo.width + gap, ty), tag, f_tag, GOLD, anchor="lm", blur=6)

    # 標題：多行、每行可設大小與顏色（white / gold），太寬會自動縮小到 MAX_TEXT_W 內
    y = cfg.get("quote_top", 1000)
    for ln in cfg["lines"]:
        size = ln.get("size", 110)
        f = font(args.font, size, ln.get("weight", 900))
        while d.textlength(ln["text"], font=f) > MAX_TEXT_W and size > 40:
            size -= 2
            f = font(args.font, size, ln.get("weight", 900))
        color = GOLD if ln.get("color") == "gold" else (255, 255, 255)
        y += int(size * 0.5)
        text_shadow(img, (W // 2, y), ln["text"], f, color, blur=14, alpha=200)
        y += int(size * 0.5) + ln.get("gap", 26)
    # 副標
    if cfg.get("sub"):
        y += 24
        text_shadow(img, (W // 2, y + 25), cfg["sub"], font(args.font, 48, 500), (225, 228, 235), blur=8)

    # 品牌文字預設不放（片尾與版權小字已有），需要時設 "brand"
    if cfg.get("brand"):
        text_shadow(img, (W // 2, cfg.get("brand_y", 1440)), cfg["brand"], font(args.font, 40, 600), GOLD,
                    blur=6)

    img.convert("RGB").save(args.out, quality=96, subsampling=0)
    print(args.out)


if __name__ == "__main__":
    main()
