"""Write show.json for the ふわふわ時間 cover (cameras, anime double exposures, lyric times). Usage: make_show.py WORKDIR
WORKDIR holds near.mp4 (moving camera, main picture and sound), stage.mp4 (behind the guitarist, facing the crowd), front1-3.mp4 (fixed, rebuilt by smooth.py), fix/ (smooth.py single),
a3, a4, a5, a5s, a6, a7.mp4 (anime, cropped, 30 fps), a3r.mp4 (a3 196.5-200.3 rebuilt by smooth.py at speed .8: the camera circles the band until the singer ends the line at 110.2), Huninn.ttf, logo.png (make_logo.py) and lyr.txt (one "Japanese|Chinese" pair per line)."""
import json, os, sys; G = os.path.abspath(sys.argv[1]) + "/"
B = lambda n: round(.132 + n / 3, 3)                                       # beat n (180 bpm); every camera change dissolves over DIS seconds around a beat
DIS = .24; C = lambda n: round(B(n) - DIS / 2, 3) if n else 0
near = lambda n, **k: dict(t0=C(n), src="near", **k)
stage = lambda n, zoom=1.35, cx=.36, cy=.52, **k: dict(t0=C(n), src="stage", zoom=zoom, cx=cx, cy=cy, light=.8, **k)
front = lambda n, part, zoom=1.7, cx=.45, cy=.5, **k: dict(t0=C(n), src=part, zoom=zoom, cx=cx, cy=cy, light=.88, **k)    # front1-3: stretches rebuilt by smooth.py
def L(t0, t1, zh, *ja, size=(84, 92), colour="F0569B"):                    # Instagram safe area: x 160-920, above y 1520
    two = max(j[2] if len(j) > 2 else 0 for j in ja); return dict(t0=t0, t1=t1, zh=zh, ja=[list(j) for j in ja], size=list(size) if two else [size[1]], y=[1282, 1390] if two else [1372], zy=1482 if two else 1470, colour=colour)
WIDE, CLOSE = dict(box=[90, 740], feather=[120, 240], op=.72), dict(box=[70, 1180], feather=[150, 280], op=.62)    # whole anime band above the players / one or two characters
MID = dict(box=[70, 750], feather=[110, 230], op=.72)
def O(t0, look, *segs, **k): return {**look, **dict(t0=t0, t1=round(t0 + sum(s[2] for s in segs), 3), fin=.3, fout=.35, segs=[list(s) for s in segs]), **k}    # segs: clip, start, length, centre x (or slow pan), centre y, zoom, speed
BLUE, PINK = "7A62D8", "F0569B"
show = dict(end=128.7, lead=.07, font=G + "Huninn.ttf", fix=G + "fix", dissolve=DIS,
 offset=dict(near=0, stage=-.075, front1=1.467 - 55.8, front2=1.467 - 94.5, front3=1.467 - 106.5),
 sources={k: G + k + ".mp4" for k in ("near", "stage", "front1", "front2", "front3", "a3", "a3r", "a4", "a5", "a5s", "a6", "a7")},
 shots=[near(0), stage(119, 1.3, .4), near(128), stage(140, 1.3, .4), near(148), front(164, "front1"), near(172), stage(184, [1.3, 1.45], .33), near(192), stage(208, 1.45, .3), near(212),
  stage(262, 1.2, .5), near(267),
  dict(t0=C(280), y=900, split=[dict(src="front2", zoom=1.75, cx=.42, cy=.55, light=.85), dict(src="stage", zoom=[1.7, 1.85], cx=.33, cy=.53, light=.72)]), near(296), stage(304, [1.3, 1.45], .36),
  front(316, "front3", 1.6), near(328), stage(336, [1.3, 1.45], .45), near(356), stage(364, 1.35, .36), near(372)],
 title=dict(t1=8.35, text="ふわふわ時間", ruby="タイム", zh="輕飄飄的時間", by="一小節樂團 cover", size=140, y=1286, x=[172, 314, 454, 594, 746, 902], dy=[22, -30, 14, -36, 8, -32], rot=[8, -6, 5, -7, 4, -6],
  colours=["FF82BE", "FFAF96", "6ECDAA", "5AAFF0", "BE8CF0", "FF82BE"], step=[0, .33, .67, 1.0, 1.33, 1.67], **{"pass": [.13, 2.8, 5.46]}),
 # the guitar solo (70.8-87.5) belongs to the guitarist: full frame, no anime, no split picture
 overs=[                                                                   # none during the title; the user chose the clips at 18.5, 29.55 and 39.85, and asked for bass, drums and guitar close-ups before the solo
  O(B(34), WIDE, ("a3", 52.75, 1.2, .5, .5, 1), ("a3", 87.98, 1.05, .52, .5, 1)),
  O(14.2, WIDE, ("a3", 12.2, 2.85, .5, .5, 1), box=[70, 640], feather=[110, 200]),
  O(18.5, MID, ("a3", 22.0, 5.2, .44, .5, 1)),
  O(B(77), WIDE, ("a3", 18.0, 2.3, [.46, .52], .5, 1)),
  O(29.55, WIDE, ("a6", 64.24, 2.62, .5, .5, 1), ("a6", 69.7, 2.05, .5, .5, 1)),
  O(39.85, CLOSE, ("a3", 33.4, 3.3, .52, .5, 1), op=.72),
  O(B(136), WIDE, ("a3", 122.98, 2.65, .5, .5, 1), box=[80, 600], feather=[110, 80]),
  O(B(157), WIDE, ("a3", 77.05, 2.2, .5, .5, 1)),
  # bass, drums, guitar: instrument close-ups, one bar each (guitar two), cut on the beat, building up to the guitarist's solo at beat 212
  O(B(196), WIDE, ("a6", 68.25, 1.333, .55, .5, 1), ("a7", 3.97, .667, .5, .5, 1), ("a4", 21.2, .667, .5, .5, 1), box=[30, 660], feather=[80, 190], op=.78, fout=0),
  O(B(204), WIDE, ("a7", 9.62, 1.667, .58, .5, 1, .87), ("a3", 38.7, 1.1, .47, .5, 1, .76), box=[80, 860], feather=[120, 260], op=.78, fin=.01, fout=.28),
  O(90.0, WIDE, ("a7", 30.95, 1.15, .5, .5, 1, .42), ("a7", 31.43, 1.85, .5, .5, 1, .48), box=[0, 625], feather=[50, 105], op=.86, fin=.16),    # the lead freezes at the microphone: a funny face where the voice wobbles
  O(B(297), WIDE, ("a4", 52.0, 2.67, [.48, .54], .5, 1)),
  O(B(306), WIDE, ("a3", 216.55, .86, .55, .5, 1), ("a3", 109.35, 1.95, .5, .5, 1)),
  O(B(318), WIDE, ("a3r", 0, 4.35, .5, .5, 1), fin=.4, fout=.45),
  O(110.55, WIDE, ("a3", 107.85, 1.45, .5, .5, 1), fin=.25),
  O(115.3, WIDE, ("a6", 81.02, 1.9, .47, .5, 1)),
  O(B(356), WIDE, ("a7", 38.2, 2.5, [.45, .55], .5, 1)),
  O(124.5, WIDE, ("a5s", .2, 2.95, .55, .5, 1), box=[120, 1180], feather=[180, 260], op=[[124.5, .6], [125.5, .7], [126.6, .96]], fin=.4, fout=0)],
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
 card=dict(t0=126.72, fade=.55, logo=G + "logo.png", width=860, bg=[242, 240, 242], dot=[178, 160, 245]))
json.dump(show, open(G + "show.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = show["shots"] + [dict(t0=show["card"]["t0"])]; s = {}
for a, b in zip(t, t[1:]): k = "split" if "split" in a else a["src"]; s[k] = s.get(k, 0) + b["t0"] - a["t0"]
print("seconds per camera:", {k: round(v, 1) for k, v in s.items()}, "| anime on screen %.1f s" % sum(b["t1"] - b["t0"] for b in show["overs"]))
f = lambda x: "".join(c for c in x if c not in "　 \n"); want = [l.strip().split("|") for l in open(G + "lyr.txt", encoding="utf-8") if l.strip()]
ja = f("".join(j[0] for l in show["lyrics"] for j in l["ja"])); zh = []
for l in show["lyrics"]:
    if not zh or zh[-1] != l["zh"]: zh.append(l["zh"])
print("Japanese as supplied:", ja == f("".join(w[0] for w in want)), "| Chinese as supplied:", f("".join(zh)) == f("".join(w[1] for w in want)))
