"""Write show.json for the ふわふわ時間 cover (cameras, anime clouds, lyric times). Usage: make_show.py WORKDIR
WORKDIR holds near.mp4 (moving camera, main picture and sound), stage.mp4 (behind the guitarist, facing the crowd), front.mp4 (fixed),
a3, a4, a6, a7.mp4 (anime, cropped, 30 fps), Huninn.ttf, logo.png (make_logo.py) and lyr.txt (one "Japanese|Chinese" pair per line)."""
import json, os, sys; G = os.path.abspath(sys.argv[1]) + "/"
B = lambda n: round(.132 + n / 3, 3)                                       # beat n (180 bpm); cuts sit on beats
near = lambda n, **k: dict(t0=B(n) if n else 0, src="near", **k)
stage = lambda n, zoom=1.35, cx=.36, cy=.52, **k: dict(t0=B(n) if n else 0, src="stage", zoom=zoom, cx=cx, cy=cy, light=.8, **k)
front = lambda n, zoom=1.7, cx=.41, cy=.62, **k: dict(t0=B(n), src="front", zoom=zoom, cx=cx, cy=cy, light=.88, **k)
crowd = lambda n, st, sp, **k: dict(near(n, **k), start=st, speed=sp)       # crowd shots may run a little slower than the song
def L(t0, t1, zh, *ja, size=(84, 92), colour="F0569B"):                    # Instagram safe area: x 160-920, above y 1520
    two = max(j[2] if len(j) > 2 else 0 for j in ja); return dict(t0=t0, t1=t1, zh=zh, ja=[list(j) for j in ja], size=list(size) if two else [size[1]], y=[1282, 1390] if two else [1372], zy=1482 if two else 1470, colour=colour)
def A(t0, t1, at, s, *segs, **k): return dict(t0=t0, t1=t1, at=list(at), s=s, segs=[list(x) for x in segs], **k)   # segs: clip, start, length, speed, [centre x], [last frame]
BLUE, PINK = "7A62D8", "F0569B"
show = dict(end=128.7, lead=.07, font=G + "Huninn.ttf", offset=dict(near=0, stage=-.075, front=1.467, a3=0, a4=0, a6=0, a7=0),
 sources={k: G + k + ".mp4" for k in ("near", "stage", "front", "a3", "a4", "a6", "a7")},
 shots=[near(0), stage(15, 1.25, .62, .5), near(20), crowd(59, 19.93, .93), near(63), crowd(67, 23.12, .73), front(70), near(73), crowd(92, 30.86, .78), near(96),
  front(119, cy=.475), near(128), stage(140, 1.3, .4), near(148), front(164, 1.7, .36), near(172), stage(184, [1.3, 1.45], .33), near(192), stage(208, 1.45, .3), near(212),
  dict(t0=B(232), y=900, split=[dict(src="near", zoom=1, cy=.36), dict(src="stage", zoom=[1.75, 1.95], cx=.27, cy=.535, light=.72)]), near(248), stage(262, 1.2, .5), near(267),
  dict(t0=B(280), y=900, split=[dict(src="front", zoom=1.75, cx=.4, cy=.55, light=.85), dict(src="stage", zoom=[1.7, 1.85], cx=.33, cy=.53, light=.72)]), near(296), stage(304, 1.4, .36, .52), near(312),
  front(316, 1.6, .45), stage(324, 1.25, .5), near(332), stage(336, 1.3, .55), near(340), stage(343, [1.35, 1.45], .42), near(352), stage(360, 1.4, .36), near(364), stage(372, 1.3, .55), near(376)],
 bank=[[0, 1600], [7.0, 1600], [8.1, 1940], [122.8, 1940], [124.4, 1610], [125.9, 1560], [126.35, 1500], [126.92, -80], [130, -80]],
 clouds=[dict(t0=.1, t1=8.0, x=70, y=640, s=.62), dict(t0=.1, t1=8.0, x=960, y=330, s=.5, kind=1, vx=-7), dict(t0=40.2, t1=50.6, x=80, y=300, s=.6, kind=1), dict(t0=40.2, t1=50.6, x=980, y=520, s=.45, vx=-7), dict(t0=123.3, t1=127.2, x=110, y=330, s=.7), dict(t0=123.3, t1=127.2, x=960, y=260, s=.55, kind=1, vx=-7)],
 title=dict(t1=8.35, text="ふわふわ時間", ruby="タイム", zh="輕飄飄的時間", by="一小節樂團 cover", size=140, y=1286, x=[172, 314, 454, 594, 746, 902], dy=[22, -30, 14, -36, 8, -32], rot=[8, -6, 5, -7, 4, -6],
  colours=["FF82BE", "FFAF96", "6ECDAA", "5AAFF0", "BE8CF0", "FF82BE"], step=[0, .33, .67, 1.0, 1.33, 1.67], **{"pass": [.13, 2.8, 5.46]}),
 bubbles=[                                                                 # lead a little more often, the other four about equally
  A(2.95, 5.35, (350, 405), .62, ("a3", 14.3, 99, 1)),
  A(10.75, 13.4, (300, 400), .62, ("a3", 200.45, 99, .5)),
  A(17.4, 19.4, (300, 400), .62, ("a7", 30.8, 99, .46)),
  A(21.9, 26.0, (330, 400), .62, ("a3", 136.87, 2.6, .17, .42), ("a3", 137.32, 99, .9, .42)),
  A(34.05, 36.9, (290, 362), .62, ("a3", 76.4, 99, .98)),
  A(45.45, 48.4, (540, 400), .66, ("a3", 122.95, 99, .95)),
  A(52.6, 55.6, (330, 400), .62, ("a3", 50.87, 99, .5, .42)),
  A(57.6, 60.1, (330, 400), .62, ("a3", 94.85, 99, .34)),
  A(72.13, 74.13, (720, 1440), .6, ("a6", 62.68, 99, .2, .82), fill=1.4),
  A(74.13, 76.13, (720, 1440), .6, ("a3", 218.24, 99, .08, .74), fill=1.15),
  A(78.8, 82.75, (690, 1440), .58, ("a3", 106.42, 1.33, 1), ("a3", 107.92, 1.33, .95), ("a3", 113.25, 99, .35)),
  A(90.05, 92.5, (300, 400), .62, ("a3", 216.62, .95, .8), ("a3", 217.55, 99, .25)),
  A(113.46, 115.2, (330, 400), .62, ("a3", 192.27, 99, .7, .42)),
  A(115.45, 117.4, (330, 400), .62, ("a3", 111.45, 99, .6)),
  A(120.5, 123.1, (330, 400), .62, ("a4", 11.4, 99, .33)),
  A(124.5, 125.6, (540, 440), .8, ("a6", 33.2, 99, 1, .26), fill=1.5, front=1),
  A(125.6, 127.3, (540, 440), .98, ("a3", 59.42, 99, .2), front=1)],
 lyrics=[                                                                  # times read from the separated voice, two aligners plus the spectrogram
  L(8.72, 13.4, "今天突然看到你的身影好喜歡★好喜歡", ("ふとした", 8.85), ("仕草に", 9.53), ("今日も", 10.36, 1), ("ハート", 10.75, 1), ("ZUKI", 11.28, 1), ("★ZUKI", 11.7, 1)),
  L(14.1, 17.3, "深深閱讀你的笑臉我的臉也會發熱！", ("さりげな", 14.26), ("笑顔を", 15.0), ("深読み", 15.75, 1), ("しすぎて", 16.38, 1)),
  L(17.3, 18.5, "深深閱讀你的笑臉我的臉也會發熱！", ("Over Heat！", 17.42), size=(84, 124)),
  L(18.5, 23.7, "無論何時都能看到你認真的樣子", ("いつか", 18.62), ("目にした", 19.32), ("キミの", 21.2, 1), ("マジ顔", 21.86, 1)),
  L(23.72, 29.4, "即使閉上眼睛也能浮現在眼前", ("瞳", 23.85), ("閉じても", 24.62), ("浮かんで", 26.05, 1), ("くるよ", 27.36, 1)),
  L(29.65, 33.95, "哪怕是夢也渴望和你在一起的甜蜜時刻", ("夢で", 29.8), ("いいから", 30.8), ("二人だけの", 32.35, 1)),
  L(33.95, 39.85, "哪怕是夢也渴望和你在一起的甜蜜時刻", ("Sweet Time", 34.07), ("欲しいの", 37.3, 1), size=(104, 92)),
  L(39.95, 43.05, "啊神啊為什麼", ("あぁ", 40.13), ("カミサマ", 40.9), ("どうして", 41.92, 1), size=(92, 92), colour=BLUE),
  L(43.05, 50.62, "越是喜歡你夢幻之夜就越難度過", ("好きに", 43.18), ("なるほど", 44.05), ("Dream Night", 45.42, 1), ("せつないの", 48.67, 1), colour=BLUE),
  L(50.65, 55.95, "拿出心愛的小熊今夜是否可以？", ("とっておきの", 50.78), ("くまちゃん", 52.56, 1), ("出したし", 53.72, 1), colour=BLUE),
  L(55.95, 60.3, "拿出心愛的小熊今夜是否可以？", ("今夜は", 56.07), ("大丈夫かな？", 58.1), colour=BLUE),
  L(88.3, 93.55, "如果能再拿出一點勇氣", ("もすこし", 88.43), ("勇気", 90.05), ("ふるって", 91.07, 1)),
  L(93.6, 98.7, "和你很自然的交流的話", ("自然に", 93.75), ("話せば", 95.65)),
  L(99.0, 104.3, "是否會有什麼改變呢？", ("何かが", 99.14), ("変わるのかな？", 100.8, 1)),
  L(104.5, 110.5, "但是那樣的心情", ("そんな", 104.62), ("気するけど", 105.7)),
  L(112.1, 115.18, "雖然那樣是最難的", ("だけど", 112.22), ("それが", 112.62), ("一番", 113.45, 1), ("難しいのよ", 114.07, 1), colour=BLUE),
  L(115.18, 117.43, "但是連說話的機會都沒有怎麼辦", ("話の", 115.28), ("きっかけとか", 115.7), ("どうしよ", 116.7, 1), size=(84, 100), colour=BLUE),
  L(117.43, 120.35, "考慮安排卻一點也不自然", ("てか", 117.55), ("段取り", 117.96), ("考えてる", 118.74, 1), ("時点で", 119.39, 1), colour=BLUE),
  L(120.35, 123.28, "考慮安排卻一點也不自然", ("全然", 120.46), ("自然じゃないよね", 121.39, 1), colour=BLUE),
  L(123.28, 124.52, "啊～算了", ("あぁ", 123.42), ("もういいや", 123.92), size=(84, 96)),
  L(124.52, 126.75, "睡吧！睡吧！睡吧！", ("寝ちゃお", 124.63), ("寝ちゃお", 125.15), ("寝ちゃおーっ！", 125.62, 1), size=(84, 112))],
 card=dict(t0=126.95, logo=G + "logo.png", width=860, bg=[242, 240, 242], dot=[178, 160, 245]))
json.dump(show, open(G + "show.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = show["shots"] + [dict(t0=126.95)]; s = {}
for a, b in zip(t, t[1:]): k = "split" if "split" in a else a["src"]; s[k] = s.get(k, 0) + b["t0"] - a["t0"]
print("seconds per camera:", {k: round(v, 1) for k, v in s.items()}, "| anime on screen %.1f s" % sum(b["t1"] - b["t0"] for b in show["bubbles"]))
f = lambda x: "".join(c for c in x if c not in "　 \n"); want = [l.strip().split("|") for l in open(G + "lyr.txt", encoding="utf-8") if l.strip()]
ja = f("".join(j[0] for l in show["lyrics"] for j in l["ja"])); zh = []
for l in show["lyrics"]:
    if not zh or zh[-1] != l["zh"]: zh.append(l["zh"])
print("Japanese as supplied:", ja == f("".join(w[0] for w in want)), "| Chinese as supplied:", f("".join(zh)) == f("".join(w[1] for w in want)))
