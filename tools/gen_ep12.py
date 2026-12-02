"""編號 12（電影包場《再次成為神》觀後分享）剪輯清單。

素材：雲端「電影包場」資料夾（id 1-4YOo5B-SYVxHenf5snFoFBBwWwInMkX，README「電影包場《再次成為神》資料夾」），第七感主辦，8/16 在戲院拍：
  IMG_8386 年輕男觀眾（白 T 恤，三段感動）、IMG_8385 女觀眾（看第三遍）、IMG_8384 座談 Seven 老師（霍金斯能量表、做好人的標準）、
  IMG_8390 主持人收尾（名利情的選擇、堅守善良與正直、想成為什麼樣的人）、IMG_8383 開場（來賓入座、觀眾鼓掌）。
腳本＝2026/12/02 提案（使用者：Seven 老師備注「第七感人生智慧學 講師」、宗教政治段落不放；系列名稱、封面最後決定，配樂剪完再決定）。
電影畫面一律不放（版權）；《轉法輪》、神韻、劇情宗教問答、管總的政治說法都不放。管總「道德很具體」那句：遠景臉太小，第一版不放。

工作檔：直拍 1080x1920（已轉正）依 cuts/ep12/crops.json 裁切放大、轉 30 格；工作檔從原片 ss 秒開始，
CLIPS 寫原片秒數（跟 README、逐字稿對得上），這裡自動減掉 ss。

用法：python3 tools/gen_ep12.py → cuts/ep12/seg_main.json、seg_end.json
      python3 tools/build_segment.py cuts/ep12/seg_main.json cuts/ep12/seg_end.json --src <工作檔資料夾> --font <字型資料夾> -o output/12_….mp4
"""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cuts", "ep12")
CROPS = json.load(open(os.path.join(OUT, "crops.json"), encoding="utf-8"))
STYLE = {"font": "Noto Sans TC", "size": 78, "outline": 4, "shadow": 1, "margin_v": 660,
         "title": "第七感｜活動紀錄", "note": "第七感人生智慧學", "loudness": "linear"}      # 系列名稱使用者最後再決定（暫用）

TARGET = -16.0
# 每個人用到的範圍量的響度（LUFS）；同一個人的片段用同一個增益
# （工作檔是雙聲道，量出來比 16k 單聲道逐字稿檔大約 3.2 dB）
LUFS = {"IMG_8386": -19.3, "IMG_8385f": -23.1, "IMG_8384s": -24.7, "IMG_8390h": -22.8, "IMG_8383w": -18.1}
# 成片逐段量響度（tools/section_loudness.py）跟中位數差多少就補（dB）。v2 起整支用線性響度（style loudness=linear）：
# 預設的動態 loudnorm 一開頭會壓、開頭第一段怎麼補都小 1 dB
ADJ = {"Y1": 0.6, "Y2": 0.2, "Y3": -1.7, "Y4": 0.7, "Y5": 0.2, "F1": -1.4, "S1a": -1.5, "S1b": -1.5,
       "S3": 0.9, "H1": -0.9, "H2": -0.4, "H3": 0.3}
SHIFT = {"IMG_8386": 60, "IMG_8390h": 50}   # 頭頂往下移，不碰到上方小字
LABEL = r"{\an5\pos(540,1350)\fs56\b1\c&H5AB4D9&\3c&H140F0B&\bord5\shad0\fad(%d,%d)}"   # 段落標籤：字幕下方、金色
ROLE = r"{\an5\pos(540,1420)\fs44\b1\c&HFFFFFF&\3c&H140F0B&\bord4\shad0\fad(%d,%d)}"    # 身分備注：段落標籤下面、白色小字
LABELS = {"Y": "看完電影，最觸動的是？", "F": "看完電影，最觸動的是？", "S": "從能量的角度看", "H": "我們想成為什麼樣的人？"}
ROLES = {"S": "第七感人生智慧學 講師", "H": "活動主持人"}
# 開場遠景上的活動名稱（畫面中間、兩行）
EVENT = (r"{\an5\pos(540,960)\fs62\b1\c&HFFFFFF&\3c&H140F0B&\bord5\shad0\fad(250,250)}第七感人生智慧學"
         r"\N{\fs76\c&H5AB4D9&}電影包場《再次成為神》")
# Seven 老師講「用 BK 測試實測」時旁邊的說明（他在畫面中間，字放在上方空白牆面）
CHART = (r"{\an5\pos(540,560)\fs50\b1\c&HFFFFFF&\3c&H140F0B&\bord5\shad0\fad(%d,%d)}大衛·霍金斯"
         r"\N{\fs58\c&H5AB4D9&}意識能量層級表")
CHART_KEYS = {"S1a", "S1b"}

# (代號, 工作檔, 入點, 出點, 字幕[(開始, 結束, 文字)]（原片秒數）, 額外設定)
CLIPS = [
    # 開頭鉤子：年輕男觀眾（立誓下世那段）。前面「你知道我看到那段」不放；「把……自己」中間的停頓縮短（REMOVE）
    ("Y1 發心", "IMG_8386", 24.12, 35.04, [(24.14, 25.66, "先不講神不神的問題"), (25.74, 30.28, "我覺得光是把自己的\\N生死置於世外"),
                                         (30.30, 33.66, "只為了救人的這個發心\\N我就很感動"), (33.68, 35.30, "我那邊就紅了")], {"pad": 0.4}),
    # v2（使用者 2026/12/02）：開場掌聲（IMG_8383w 8.85–11.60，「掌聲歡迎」＋活動名稱字卡）刪掉，鉤子直接接「其實我們在現實社會也知道」
    # 為他人著想：「原來」的「來」在 39.98–40.30（v2 前接到它，聽起來像「因為／原來 其實」），40.32–40.66 安靜，40.68 起「其實」；49.0 起「對不對」不放
    ("Y2 為他人", "IMG_8386", 40.56, 48.88, [(40.66, 41.78, "其實我們在現實社會也知道"), (41.90, 44.84, "當我們做人\\N是很為他人著想"),
                                           (44.84, 47.04, "很為照顧他人的時候"), (47.04, 49.10, "那個是很能夠\\N感動人心的")], {"pad": 0.4}),
    # 手術刀那段：第二次淚崩（「哇」不放）
    ("Y3 淚崩", "IMG_8386", 84.70, 96.10, [(84.72, 86.92, "這段我真的是第二次淚崩"), (87.10, 89.30, "你看第一次\\N是他決定要下來"),
                                          (89.60, 94.74, "第二次是他在\\N磨難面前依然堅決"), (94.74, 96.35, "「我還沒做完」")], {"pad": 0.4}),
    ("Y4 欽佩", "IMG_8386", 116.54, 121.74, [(116.58, 118.70, "如果光人\\N可以活成這樣子"), (119.12, 122.00, "我就覺得\\N真的是一個讓人欽佩的人")],
     {"pad": 0.3}),
    ("Y5 為他", "IMG_8386", 123.65, 129.50, [(123.68, 126.20, "我個人體會就是\\N可以朝向那個方向"), (126.22, 129.75, "為他\\N而不是為我的角度")],
     {"pad": 0.4}),
    # 女觀眾（觀眾席，放大）：看第三遍
    ("F1 第三遍", "IMG_8385f", 5.02, 10.30, [(5.06, 6.92, "其實我已經看了第三遍了"), (7.02, 10.55, "但是每次\\N都還是會很感動")], {"pad": 0.4}),
    # Seven 老師（座談遠景放大）：霍金斯能量表用 BK 測試實測、道德越高越正能量、做好人要有標準
    ("S1a BK", "IMG_8384s", 63.40, 66.90, [(63.42, 67.15, "用一個叫 BK 測試的方法\\N去實測測出來的")], {"pad": 0.25}),
    ("S1b 道德", "IMG_8384s", 74.80, 79.32, [(74.84, 76.98, "道德越低下的越負能量"), (77.06, 79.55, "然後道德越高的\\N是越正能量")], {"pad": 0.35}),
    ("S2 標準", "IMG_8384s", 83.58, 92.96, [(83.62, 87.88, "那做好人如果沒有\\N一個標準的話"), (88.44, 90.22, "我們就不知道怎麼去做好人"),
                                          (90.22, 93.20, "因為每個人都會\\N以自我感覺為標準")], {"pad": 0.4}),
    ("S3 善惡", "IMG_8384s", 103.32, 112.30, [(103.34, 107.22, "照理講他應該有個\\N正確的衡量標準"), (107.76, 109.90, "來引導我們\\N去如何去衡量"),
                                            (109.90, 112.55, "怎樣才叫善惡的標準")], {"pad": 0.45}),
    # 主持人收尾（站在後面拿手機念）
    # 剪接點轉錄檢查（2026/12/02）：H1 從「在電影裡面」開始（697.52 還帶到「其實」）；H2 從「好像更能體會，他其實不是固執，而是…」開始（「而是」跟「一個人」黏在一起切不開）；
    # H3 的「所以」跟「人其實」連在一起（754.78 後才開口），字幕照講的加「所以」
    ("H1 選擇", "IMG_8390h", 697.60, 707.92, [(697.62, 699.64, "在電影裡面一直在談一件事情"), (700.04, 702.52, "當一個人\\N面對名利情的時候"),
                                            (702.72, 704.86, "甚至人生出現\\N很大的考驗的時候"), (705.12, 708.15, "我們究竟會做出\\N什麼樣的選擇")], {"pad": 0.4}),
    ("H2 善良", "IMG_8390h", 730.80, 743.34, [(730.88, 733.48, "好像更能體會\\N他其實不是固執"), (733.48, 735.56, "而是一個人在面對利益"), (735.56, 738.08, "甚至壓力跟這些\\N身體上的苦難的時候"),
                                            (738.08, 740.86, "我們仍然願意堅守"), (740.86, 743.55, "我們心中的\\N那一份善良與正直")], {"pad": 0.4}),
    ("H3 成為", "IMG_8390h", 754.76, 762.52, [(754.80, 758.02, "所以人其實不只是追求\\N我們能擁有多少"), (758.02, 760.68, "而是在我們\\N人生的選擇當中"),
                                            (760.68, 762.80, "我們想要成為\\N一個什麼樣的人")], {"hold": 1.2}),
]

# 句子中間要拿掉的時間（原片秒數）："w"＝字（切點轉寫確認過，前後交疊淡入淡出）；"p"＝停頓（前後各留 KEEP 秒，縮成自然的小停頓）
KEEP = 0.11
REMOVE = {
    "Y1": [(27.30, 28.10, "p")],                   # 「光是把……自己」
    "Y4": [(119.58, 120.10, "w")],                 # 「我就覺得｜他是一個，｜真的是一個讓人欽佩的人」
    "Y5": [(127.19, 128.23, "p")],                 # 「為他，而……不是為我」約 1.1 秒的停頓
    "S2": [(86.86, 87.38, "p")],                   # 「一個標……準的話」
    "S3": [(104.28, 104.78, "p")],                 # 「照理……講」
}
JOIN_NEXT = set()


def clip(cid, src, a, b, subs, extra):
    ss = CROPS[src]["ss"]
    tail = extra.get("pad", 0.0) + extra.get("hold", 0.0)
    s = [[round(max(t, a) - a, 2), round(min(e, b + tail) - a, 2), txt] for t, e, txt in subs if e > a and t < b + tail]
    c = {"id": f"#{cid}", "src": f"{src}.MOV", "in": round(a - ss, 2), "out": round(b - ss, 2), "subs": s}
    if LUFS.get(src) is not None:
        c.update(auto_gain=False, gain_db=round(TARGET - LUFS[src] + ADJ.get(cid.split()[0].split("-")[0], 0.0), 1))
    if SHIFT.get(src):
        c["shift_y"] = SHIFT[src]
    c.update(extra)
    if c.get("pad") or c.get("hold"):
        c["room"] = f"room_{src}.wav"
    return c


def expand(cid, src, a, b, subs, extra):
    """拿掉 REMOVE 裡的時間：一段拆成幾小段，句尾的 pad／hold 只放在最後一小段；拆開的地方聲音交疊淡入淡出"""
    key = cid.split()[0]
    cuts = []
    for r0, r1, kind in sorted(REMOVE.get(key, [])):
        if kind == "p":
            if r1 - r0 - 2 * KEEP >= 0.15:
                cuts.append((r0 + KEEP, r1 - KEEP))
        else:
            cuts.append((r0, r1))
    pieces, x = [], a
    for r0, r1 in cuts:
        pieces.append((round(x, 2), round(r0, 2)))
        x = r1
    pieces.append((round(x, 2), b))
    out = []
    for k, (p0, p1) in enumerate(pieces):
        last = k == len(pieces) - 1
        ex = extra if last else {kk: v for kk, v in extra.items() if kk not in ("pad", "hold")}
        c = clip(cid if k == 0 else f"{key}-{k + 1}", src, p0, p1, subs, ex)
        if k > 0:
            c["join"] = True
        out.append(c)
    return out


def tagged(fmt, first, last):
    return fmt % (300 if first else 0, 300 if last else 0)


os.makedirs(OUT, exist_ok=True)
main = [p for c in CLIPS for p in expand(*c)]
# 段落標籤：同一段第一個片段淡入、最後一個片段淡出（build_segment 會把相接的同一則字合併，不會閃）
keys = [c["id"][1] for c in main]
base = [c["id"][1:].split()[0].split("-")[0] for c in main]
for k, c in enumerate(main):
    end = c["out"] + c.get("pad", 0.0) + (0.0 if k == len(main) - 1 else c.get("hold", 0.0))
    lab = LABELS.get(keys[k])
    first = k == 0 or LABELS.get(keys[k - 1]) != lab
    last = k == len(main) - 1 or LABELS.get(keys[k + 1]) != lab
    fx = []
    if lab:
        fx.append([c["in"], end, tagged(LABEL, first, last) + lab])
    role = ROLES.get(keys[k])
    if role:
        rf = k == 0 or keys[k - 1] != keys[k]
        rl = k == len(main) - 1 or keys[k + 1] != keys[k]
        fx.append([c["in"], end, tagged(ROLE, rf, rl) + role])
    if keys[k] == "B":
        fx.append([c["in"], c["out"], EVENT])
    if base[k] in CHART_KEYS:
        cf = k == 0 or base[k - 1] not in CHART_KEYS
        cl = k == len(main) - 1 or base[k + 1] not in CHART_KEYS
        fx.append([c["in"], c["out"] + c.get("pad", 0.0), tagged(CHART, cf, cl)])
    if fx:
        c["fx"] = fx
json.dump({"name": "編號 12 電影包場《再次成為神》觀後分享", "style": STYLE, "clips": main},
          open(os.path.join(OUT, "seg_main.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump({"name": "片尾", "style": STYLE,
           "clips": [{"id": "#endcard", "src": "output/endcard.mp4", "in": 0.0, "out": 7.0, "no_overlay": True, "xfade": 1.0}]},
          open(os.path.join(OUT, "seg_end.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("主段落", round(sum(c["out"] - c["in"] + c.get("pad", 0) + c.get("hold", 0) for c in main), 1), "秒；片段", len(main))
