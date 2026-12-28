"""Lyrics, shots and drawn scenes of the 革命道中 cover, written out as plan.json for render.py.      usage: plan.py WORK_FOLDER OUT.json
WORK_FOLDER/lyr.txt: "Japanese|Chinese", one line of the song each, word for word as the band gave them. Times are those of the close film, taken from its separated voice.
WORK_FOLDER/an3/NAME.mp4: parts of the official lyric film, NAME's first picture belonging to second T0[NAME] of the band's film (the two run at the same speed)."""
import json, math, sys

D, OUT = sys.argv[1], sys.argv[2]; END = 109.4
STYLE = {**{f"dan{i}": dict(face="pop", fill=[a, b], line=["#ffffff", 6], line2=["#16061c", 13]) for i, a, b in ((1, "#ff9ad8", "#ff2f9e"), (2, "#d9ff7a", "#31d04a"), (3, "#a8f1ff", "#1fa3ff"))}, "zh": dict(face="zh", fill="#ffffff", line=["#120a1c", 4], shade=.8), "jp": dict(face="pop", fill="#ffffff", line=["#120a1c", 5], shade=.8), "small": dict(face="small", fill="#ffffff", line=["#120a1c", 3], shade=.8), "title": dict(face="mincho", fill="#ffffff", line=["#ff2f9e", 8], line2=["#22001a", 13], glow=["#ff2f9e", 22, .8])}
row = lambda text, x, y, size, gap, st: [[c, round(x + (i - (len(text) - 1) / 2) * size * gap), y, size, 0, 0, st] for i, c in enumerate(text) if c != " "]
# ---------------------------------------------------------------- when each line of the song begins and ends
T = [(2.3, 6.0), (7.4, 11.2), (12.6, 16.35), (17.85, 22.2), (22.45, 24.15), (24.25, 27.75), (28.0, 32.0), (33.75, 34.95), (35.05, 36.1), (36.2, 38.5), (38.6, 41.05), (41.15, 43.55), (43.65, 48.1), (48.4, 52.75), (52.95, 58.4), (58.85, 61.85), (62.0, 65.9), (66.75, 71.85), (72.5, 73.75), (73.85, 74.7), (74.8, 77.2),
     (77.3, 79.85), (80.0, 82.2), (82.35, 87.0), (87.3, 91.75), (91.95, 97.5), (97.7, 101.2)]
LY = [v.strip().split("|") for v in open(D + "/lyr.txt", encoding="utf-8") if "|" in v]; assert len(LY) == len(T), (len(LY), len(T)); JP = [[round(a - .1, 3), b, j] for (a, b), (j, _) in zip(T, LY)]; ZH = [[round(a - .1, 3), b, z] for (a, b), (_, z) in zip(T, LY)]
WORDS = [dict(at=0, to=2.12, come="cut", grow=.012, fout=.25, chars=row("革命道中", 540, 455, 232, 1., "title")), dict(at=0, to=2.12, come="cut", layer="front", fout=.25, chars=row("アイナ・ジ・エンド", 540, 292, 42, 1.12, "small")), dict(at=0, to=2.12, come="cut", layer="front", fout=.25, chars=row("一小節樂團", 455, 628, 54, 1.06, "zh") + row("cover", 720, 628, 54, .62, "zh"))]
# the crowd shouts "dan dan dan" for the first time: one word a shout, on the ceiling behind their heads, in the colours the drawn DANs have the second time
turn_ = lambda deg: (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
def shout(text, x, y, size, deg, st): c, s = turn_(deg); w = {"!": .5}; W_ = [w.get(k, .92) * size for k in text]; p = [sum(W_[:i]) + W_[i] / 2 - sum(W_) / 2 for i in range(len(text))]; return [[k, round(x + d * c), round(y + d * s), size, deg, 0, st] for k, d in zip(text, p)]
for t, x, y, deg, st in ((6.2, 350, 300, -8, "dan1"), (6.52, 722, 468, 6, "dan2"), (6.85, 356, 640, -6, "dan3")): WORDS.append(dict(at=t, to=7.3, come="slam", fin=.12, fout=.12, chars=shout("DAN!", x, y, 168, deg, st)))
# ---------------------------------------------------------------- the words, big, each character as it is sung (kinetic.py). Where an anime panel has its own lettering the small line takes over
def col(text, x, y, size, times, how="ghost", wide=1, gap=1.04): return [[c, x, round(y + (i + .5) * size * gap), size, round(t - .04, 3), how if isinstance(how, str) else how[i], wide] for i, (c, t) in enumerate(zip(text, times))]
def one(c, x, y, size, t, how="slam", wide=1, *turn): return [c, x, y, size, round(t - .04, 3), how, wide, *turn]
def line(text, xs, y, size, times, how="ghost"): return [one(c, x, y, size, t, how if isinstance(how, str) else how[i]) for i, (c, x, t) in enumerate(zip(text, xs, times))]
ALL = (25.18, 25.43, 25.67, 26.20, 26.36)
KIN = [
 dict(at=2.2,to=4.38,go="slit",fout=.12,outline=[3.3],chars=col("なりふり",150,84,150,(2.30,2.75,3.20,3.42))+col("構わず",410,84,172,(3.75,4.08,4.23),["slit","ghost","ghost"]),lines=[[268,80,268,690,3.6]]),
 dict(at=4.3,to=6.04,go="strips",fout=.2,outline=[5.05],chars=[one("側",270,280,420,4.40),one("に",560,390,180,4.75,"ghost")]+col("いたい",925,84,158,(5.05,5.39,5.72))),
 dict(at=7.38,to=8.52,go="slit",fout=.1,chars=col("不器用な",155,84,158,(7.45,7.72,8.01,8.35),["slit","slit","slit","ghost"]),lines=[[255,80,255,760,7.5]]),
 dict(at=8.44,to=9.3,go="slit",fout=.1,chars=[one("君",300,290,430,8.50),one("に",620,390,190,8.90,"ghost"),one("も",840,390,190,9.10,"ghost")]),
 dict(at=9.24,to=10.1,go="soak",fout=.14,cast=[24,28,24],chars=[one("期",275,300,530,9.30,"slam",.84),one("待",790,300,530,9.74,"slam",.84)]),
 dict(at=10.0,to=11.12,go="strips",fout=.18,chars=col("しちゃうよ",930,84,132,(9.95,10.12,10.2,10.55,10.70)),lines=[[828,80,828,790,10.1]]),
 dict(at=12.6,to=14.5,go="slit",fout=.12,chars=col("しがみつけば",945,84,122,(12.70,13.17,13.62,14.02,14.20,14.36))),
 dict(at=14.5,to=16.36,go="soak",fout=.45,outline=[15.95],chars=col("消えそうな",150,84,142,(14.57,14.71,14.89,15.02,15.18),"soak")+[one("火",580,300,480,15.40),one("に",930,420,185,15.65,"ghost")],lines=[[250,80,250,830,14.6]]),
 dict(at=17.98,to=19.22,go="slit",fout=.1,outline=[18.6],chars=[one("恋",260,290,430,18.02),one("の",555,390,180,18.34,"ghost"),one("爪",830,290,400,18.76,"slit")]),
 dict(at=19.14,to=20.9,go="strips",fout=.18,chars=col("立てて",155,84,158,(19.20,19.33,19.65),["slit","ghost","ghost"])+col("近づいて",925,84,156,(19.80,20.16,20.36,20.67),["slit","ghost","ghost","ghost"]),lines=[[258,80,258,600,19.2],[818,80,818,740,19.8]]),
 dict(at=20.82,to=22.3,go="slit",outline=[21.9],chars=line("もいい？",(190,430,660,890),290,250,(20.87,21.10,21.30,21.46),["ghost","slam","slam","slit"])),
 dict(at=22.4,to=24.3,go="soak",fout=.24,outline=[23.95],chars=col("身を任せ",400,84,144,(22.48,22.65,22.79,23.12),["slit","ghost","slit","ghost"])+col("抱かれて",170,84,144,(23.30,23.50,23.65,23.81),["slit","ghost","ghost","ghost"]),lines=[[285,80,285,700,23.2]]),
 dict(at=ALL[0]-.06,to=26.56,go="strips",fout=.2,chars=col("全て失って",180,84,130,ALL,["slit","ghost","slit","ghost","ghost"]),lines=[[272,80,272,760,ALL[0]]]),
 dict(at=26.5,to=27.9,go="soak",fout=.3,chars=line("もいい",(230,540,850),290,330,(26.58,26.72,26.90),["ghost","slam","slam"])),
 dict(at=28.3,to=30.04,go="soak",fout=.14,chars=line("しめやかに",(200,370,540,710,880),190,158,(28.40,28.75,29.12,29.41,29.72),"soak")),
 dict(at=33.88,to=35.1,go="strips",fout=.18,chars=line("ダメダメ",(170,395,620,845),270,232,(33.94,34.11,34.28,34.45),"slam")+[one("…",985,330,110,34.60,"ghost")]),
 dict(at=35.04,to=36.18,go="slit",fout=.12,chars=[one("待",175,220,280,35.12),one("て",175,470,210,35.27,"ghost"),one("待",880,220,280,35.42),one("て",880,470,210,35.60,"ghost"),one("…",880,650,130,35.80,"ghost",1,90)]),
 dict(at=36.14,to=37.5,go="strips",fout=.16,chars=[one("呪",205,215,265,36.22,"slit"),one("い",205,430,155,36.52,"ghost"),one("も",205,595,155,36.69,"ghost"),one("病",525,215,265,36.88,"slit"),one("も",525,430,155,37.31,"ghost")],lines=[[365,80,365,690,36.3]]),
 dict(at=37.42,to=38.72,go="slit",fout=.12,outline=[38.35],chars=[one("君",280,290,430,37.48),*line("となら",(585,755,925),390,180,(37.76,37.95,38.14))]),
 dict(at=38.66,to=39.92,go="slit",fout=.1,chars=col("ここらで",150,84,160,(38.75,38.91,39.07,39.23))+[one("暴",560,300,470,39.42),one("れ",890,410,230,39.72,"ghost")]),
 dict(at=39.84,to=41.55,go="strips",fout=.2,outline=[41.2],chars=col("ちゃっても",355,84,134,(39.90,39.94,40.06,40.22,40.38))+col("いいかな",925,84,160,(40.54,40.70,40.86,41.02)),lines=[[250,80,250,790,39.9],[815,80,815,760,40.5]]),
 dict(at=41.6,to=42.36,go="soak",fout=.14,chars=[one("あ",860,240,310,41.70),one("ぁ",885,500,230,41.92,"ghost")]),
 dict(at=42.24,to=43.1,go="cut",chars=[one("泣",860,250,320,42.33)]+col("ける",920,430,150,(42.64,42.85))),
 dict(at=43.98,to=45.06,go="slit",fout=.12,chars=[one("絶",250,290,390,44.04,"slit"),one("句",630,290,390,44.16,"slam"),one("し",920,400,190,44.52,"ghost")]),
 dict(at=44.98,to=46.14,go="strips",fout=.16,chars=col("ちゃうまで",290,84,140,(45.05,45.09,45.33,45.56,45.88)),lines=[[190,80,190,812,45.1]]),
 dict(at=46.06,to=48.4,go="soak",fout=.35,grow=.012,outline=[47.9],chars=[one("離",280,290,430,46.14),*line("れない",(585,755,925),390,185,(46.67,47.15,47.62))]),
 dict(at=48.68,to=50.98,go="slit",fout=.12,outline=[50.2],chars=col("革命道中",150,84,150,(48.75,49.25,49.59,49.88),"slit")+col("だって",930,120,112,(50.20,50.45,50.73)),lines=[[246,80,246,760,48.8]]),
 dict(at=50.96,to=52.72,go="strips",fout=.2,cast=[14,18,16],chars=[one("君",165,215,230,51.03),one("に",165,430,165,51.67,"ghost"),one("夢",890,215,250,51.95),one("中",890,480,250,52.18)]),
 dict(at=52.88,to=54.96,go="soak",fout=.2,wave=[13,.55,1.1],chars=[one("揺",185,200,220,52.98,"soak"),one("蕩",185,425,220,53.58,"soak"),one("う",185,605,150,53.92,"soak"),one("旅",860,250,320,54.12,"soak"),one("の",890,500,200,54.58,"soak")]),
 dict(at=54.88,to=56.5,go="slit",fout=.14,outline=[56.2],chars=[one("狭",190,330,560,54.96,"slit",.42),one("間",490,330,560,55.72,"slit",.42),one("で",780,480,200,56.18,"ghost")],lines=[[340,60,340,600,55.3]]),
 dict(at=56.44,to=58.78,go="strips",fout=.24,outline=[58.3],chars=line("見つけた",(175,420,665,910),280,262,(56.52,57.03,57.46,57.95),["slit","ghost","ghost","slam"])),
 dict(at=61.8,to=64.32,go="slit",fout=.12,outline=[63.6],chars=[one("突",215,265,340,61.88),one("き",455,360,160,61.98,"ghost"),one("進",702,265,340,62.24),one("む",950,360,160,62.72,"ghost"),one("な",400,530,160,63.24,"ghost"),one("ら",570,530,160,63.95,"ghost")]),
 dict(at=64.26,to=65.95,go="tilt",fout=.25,grow=.02,cast=[22,26,22],chars=[one("二",265,310,420,64.32),one("人",655,310,420,64.82),one("で",945,430,170,65.42,"ghost")]),
 dict(at=66.84,to=69.4,go="cut",outline=[68.9],chars=col("革命道中",150,84,150,(66.92,67.42,67.77,68.07),"slit")+col("だって",930,120,112,(68.44,68.69,68.94)),lines=[[246,80,246,760,67.0]]),
 dict(at=69.42,to=70.18,go="slit",fout=.1,chars=[one("夢",290,280,420,69.46),one("に",600,390,190,69.84,"ghost")]),
 dict(at=70.12,to=71.2,go="cut",cast=[24,28,24],chars=[one("熱",285,290,500,70.18,"slam",.88),one("中",790,290,500,70.50,"slam",.88)]),
 dict(at=72.58,to=73.86,go="strips",fout=.18,chars=line("ダメダメ",(170,395,620,845),200,232,(72.72,72.88,73.04,73.20),"slam")+[one("…",985,260,110,73.36,"ghost")]),
 dict(at=73.88,to=74.94,go="slit",fout=.12,chars=[one("待",175,220,280,73.97),one("て",175,470,210,74.12,"ghost"),one("待",880,220,280,74.29),one("て",880,470,210,74.45,"ghost"),one("…",880,650,130,74.60,"ghost",1,90)]),
 dict(at=74.9,to=76.24,go="strips",fout=.16,chars=[one("呪",190,220,290,74.97,"slit"),one("い",400,300,155,75.28,"ghost"),one("も",550,300,155,75.43,"ghost"),one("病",755,220,290,75.60,"slit"),one("も",960,300,155,76.06,"ghost")]),
 dict(at=76.16,to=77.5,go="soak",fout=.2,outline=[77.25],chars=[one("抱",250,280,420,76.23),*line("きしめたい",(505,618,731,844,957),380,134,(76.36,76.47,76.69,76.87,77.01))]),
 dict(at=77.46,to=78.7,go="slit",fout=.1,chars=line("ここらで",(155,325,495,665),165,165,(77.55,77.70,77.86,78.02))+[one("暴",275,472,390,78.20),one("れ",575,560,205,78.51,"ghost")]),
 dict(at=78.62,to=80.04,go="strips",fout=.18,outline=[79.88],chars=line("ちゃっても",(170,335,500,665,830),190,180,(78.68,78.72,78.84,79.0,79.15))+line("いいかな",(250,450,650,850),410,215,(79.32,79.48,79.64,79.78),["slam","slam","ghost","ghost"])),
 dict(at=80.02,to=81.3,go="cut",chars=[one("怖",270,290,430,80.10),*line("くたって",(555,690,810,935),390,158,(80.38,80.55,80.71,80.88))]),
 dict(at=82.2,to=84.62,go="strips",fout=.2,outline=[84.05],chars=[["血",235,300,330,82.31,"slit",1],["泥",235,650,330,82.76,"slit",1]]+col("ついたって",560,150,128,(83.25,83.45,83.85,84.25,84.32),"ghost"),lines=[[455,120,455,860,83.2]]),
 dict(at=87.4,to=89.45,go="cut",outline=[88.95],chars=col("革命道中",150,84,150,(87.53,88.05,88.37,88.67),"slit")+col("だって",940,120,112,(89.0,89.2,89.38),"ghost"),lines=[[246,80,246,760,87.6]]),
 dict(at=89.6,to=90.63,go="slit",fout=.1,outline=[90.27],chars=[["君",400,330,430,89.71,"slam",1],["に",770,470,240,90.41,"ghost",1]]),
 dict(at=90.55,to=91.85,go="tilt",fout=.2,grow=.03,cast=[26,30,26],chars=[["夢",285,440,640,90.59,"slam",.74],["中",800,440,640,90.91,"slam",.74]]),
 dict(at=91.8,to=94.1,go="soak",fout=.2,outline=[92.9],chars=[["暗",165,250,190,91.88,"ghost",1],["闇",205,520,320,92.31,"slit",1]]),
 dict(at=92.8,to=94.1,go="soak",fout=.2,drift=[0,14],chars=col("染み込む",925,95,150,(92.93,93.17,93.45,93.66),"soak"),lines=[[815,90,815,840,92.9]]),
 dict(at=94.05,to=95.2,go="slit",fout=.12,cast=[18,22,20],chars=[["世",250,350,430,94.11,"slam",.82],["界",620,350,430,94.56,"slam",.82],["で",915,450,200,94.93,"ghost",1]]),
 dict(at=95.15,to=97.42,go="strips",fout=.2,outline=[96.5],chars=col("見つけた",150,92,158,(95.27,95.8,96.22,96.73),["slit","ghost","ghost","ghost"]),lines=[[250,80,250,800,95.3]]),
]
SMALL = [(30.05, 32.0, 6), (58.95, 61.7, 15), (81.0, 82.2, 22), (84.4, 87.0, 23), (97.6, 101.2, 26)]          # where the small Japanese line shows: from, to, which line of the song
JP = [[a, b, LY[n][0]] for a, b, n in SMALL]
# ---------------------------------------------------------------- the official film
T0 = dict(break1=5.8, break2=11.0, break3=16.2, all=24.4, heart=29.6, eye=42.8, stay=46.0, torii=90.0, sent=58.6, two=61.7, hot=70.4, roar=80.7, guard=83.2, last=87.0, end=96.7); film = lambda n: f"{D}/an3/{n}.mp4"
def at(n, *cuts): return [[t, film(n), round(t - T0[n], 3), fx] for t, fx in cuts]          # in time with the band: (from second, where to look when it fills the picture)
def of(t, n, sec, fx=.5): return [t, film(n), round(sec - T0[n], 3), fx]          # a scene taken from elsewhere in the song: on second t begins what belongs to second sec
panel = lambda a, b, play, come="top", go="top", slant=26, down=210, **k: dict(at=a, to=b, play=play, full=k.pop("full", 0), come=come, go=go, slant=slant, down=down, **k); whole = lambda a, b, play, come="left", go="right", **k: dict(at=a, to=b, play=play, full=1, come=come, go=go, **k)
DRAWN = [
    panel(16.4, 17.95, at("break3", (16.4, .5))),
    panel(30.0, 33.35, at("heart", (29.9, .5), (31.7, .62), (32.667, .47)), "top", "right", full=[[31.62, 0], [31.85, 1]]),
    whole(43.07, 44.0, at("eye", (43.03, .42), (43.567, .17)), "cut", "right"),
    panel(59.0, 61.8, at("sent", (59.0, .5), (59.6, .47), (60.967, .5)), slant=-26),
    panel(80.95, 82.42, at("roar", (80.7, .5)), slant=-26),
    panel(97.5, 101.15, at("end", (97.167, .5), (99.8, .52), (100.567, .5)), "top", "left", -26, full=[[99.8, 0], [100.05, 1]])]
# ---------------------------------------------------------------- figures in the room, behind the band: each time bigger and stranger, and the saucer once the song is sung
def ghost(name, a, b, frames, place, place2, **k): return dict(at=a, to=b, dir=f"{D}/gh/{name}", frames=frames, blend=0, place=place, place2=place2, **{"from": k.pop("come", [0, 380, .85]), **({"track": f"{D}/tr/{k.pop('track')}.json"} if "track" in k else {"film": 0}), **k})
held = lambda at, each, seq: [v for i, n in enumerate(seq) for v in ([round(at + each * i, 3), n], [round(at + each * (i + 1) - .001, 3), n])]          # one drawing after the other, each for a while
GHOSTS = [
    ghost("mo6", 12.85, 14.45, [[12.85, 0], [14.55, 51]], [540, 500, .45], [540, 540, .365], up=.25, down=.2, burst=.2, fade=[770, 910], glow=.32, track="okg"),
    ghost("ok7", 24.8, 26.27, [[24.8, 0], [26.334, 45]], [740, 300, .54], [740, 318, .575], come=[0, -150, 1.0], up=.35, down=.2, burst=.2, fade=[570, 730], glow=.3),
    ghost("evil3", 50.3, 52.45, [[50.3, 0], [52.5, 33]], [470, 412, .57], [462, 402, .63], come=[0, 0, .8], up=.16, down=.22, glow=.3, fade=[760, 960], track="momo"),
    ghost("aira3", 66.75, 69.4, [[66.75, 0], [69.417, 80]], [560, 300, .66], [560, 300, .72], come=[0, 130, .9], up=.4, down=.02, fade=[610, 760], glow=.3),
    ghost("seiko", 87.4, 89.45, [[87.4, 0], [89.467, 62]], [640, 560, .55], [634, 560, .57], come=[0, 300, .92], up=.4, down=.02, fade=[690, 900], glow=.28),
    ghost("cat", 95.35, 97.45, [[95.35, 0], [97.417, 62]], [630, 585, .46], [630, 585, .485], come=[-900, 0, 1.0], up=.4, down=.2, fade=[800, 960], glow=.28),
    *[ghost("ufo", a, b, [[101.55, 0], [106.9, 15]], [405, 540, .9], [395, 546, .92], come=[60, -420, 1], up=up, down=.02, glow=.12, ray=dict(x=540, y=130, width=[300, 1000], low=1560, at=102.0, grow=[105.9, 106.9])) for a, b, up in ((101.55, 103.0, .42), (104.25, 106.97, .02))]]
cell = lambda a, play, box, slant, side, **k: {"at": a, "play": play, "box": box, "slant": slant, "from": side, **k}
push = lambda *z, cx, cy: dict(zoom=[list(v) for v in z], cx=cx, cy=cy)          # a slow move towards the players and back
hit = lambda *z, cx, cy: dict(zoom=[list(v) for v in z], cx=cx, cy=cy, smear=1)           # a fast move to the singer that arrives on a hit of the band, holds, and opens again; times of the hits measured on the sound
PAGE = [
    dict(at=11.367, to=12.667, come="cut", go="cut", cells=[cell(11.367, at("break2", (11.434, .5)), [0, 624], [0, 26], "right", hold=11.7), cell(11.7, at("break2", (11.834, .5)), [648, 1270], [26, -26], "left", hold=12.0), cell(12.0, at("break2", (12.034, .5)), [1294, 1920], [-26, 0], "right", hold=12.17), *[cell(12.267 + .0334 * n, [[12.267 + .0334 * n, film("pop"), sec, .5]], box, sl, side, hold=12.267 + .0334 * n + keep) for n, (sec, keep, box, sl, side) in enumerate(((2.45, .34, [0, 420], [0, 26], "right"), (2.2, .16, [444, 866], [26, -26], "left"), (.42, .3, [890, 1316], [-26, 26], "right"), (2.8, .1, [1340, 1920], [26, 0], "left")))]]),
    dict(at=70.8, to=72.5, come="cut", go="right", cells=[cell(70.8, at("hot", (70.933, .5)), [0, 624], [0, 26], "right"), cell(71.1, at("hot", (71.1, .5)), [648, 1270], [26, -26], "left"), cell(71.45, at("hot", (71.5, .5)), [1294, 1920], [-26, 0], "right"), cell(71.93, at("hot", (71.934, .5)), [0, 1920], [0, 0], "left", full=1)]),
    dict(at=84.37, to=85.68, come="cut", go="left", cells=[cell(84.37, at("guard", (84.367, .5)), [648, 1920], [26, 0], "right", full=1), cell(84.97, at("guard", (84.97, .5)), [0, 624], [0, 26], "left")])]
for c, end in ((PAGE[0]["cells"][3], 12.6), (PAGE[1]["cells"][0], 71.067), (PAGE[1]["cells"][1], 71.434), (PAGE[1]["cells"][2], 71.9), (PAGE[1]["cells"][3], 72.56), (PAGE[2]["cells"][0], 84.767), (PAGE[2]["cells"][1], 85.63)): c["hold"] = end
A = [D + "/w/A.mp4"]; plan = dict(stage=[[68.65, 68.717, .49, .43, .61, .4625], [68.717, 68.75, .49, .43, .61, .4621], [68.75, 68.817, .49, .43, .61, .4617], [68.75, 68.817, .49, .43, .5145, .463], [68.75, 68.817, .531, .43, .61, .4623], [68.75, 68.817, .535, .43, .61, .4632], [68.75, 68.817, .539, .43, .61, .4647], [68.717, 68.75, .538, .43, .61, .4632], [68.817, 69, .522, .43, .61, .4621]],
    clips={"A": A + [D + "/w/Am.mp4", 0, 0], "A0": A + [D + "/w/m/A0.mp4", 0, 0], "A7": A + [D + "/w/m/A7.mp4", 0, 2828], "B": [D + "/w/B.mp4", None, -.0602], "C": [D + "/w/C.mp4", D + "/w/Cm2.mp4", .2144, 2620], "C1": [D + "/w/C.mp4", D + "/w/Cwm.mp4", .2144, 2002], "C2": [D + "/w/C.mp4", D + "/w/Cem.mp4", .2144, 3037], "C3": [D + "/w/C.mp4", D + "/w/Cem.mp4", -.18, 3037]}, style=STYLE, words=WORDS, jp=JP, zh=ZH, kin=KIN, jp_at=[1398, 50, "small_jp"], zh_at=[1468, 46, "small_zh"], say_style="small_zh", say=[[105.05, 106.75, "主唱：好想吃宵夜喔", "I could really go for a late-night snack...", 106.2]], ghosts=GHOSTS, swallow=[106.45, 106.95, 107.6, [1000, 640]], drawn=DRAWN, page=PAGE,
            shots=[[0, "A0", {}], [2.2, "A0", push([6.0, 1], [6.4, 1.3], [7.05, 1.36], [7.35, 1], cx=.66, cy=.62)], [7.5, "A", {}], [19.2, "A", push([19.2, 1], [21.6, 1.1], [22.2, 1.1], [23.4, 1], cx=.56, cy=.38)], [22.5, "A", hit([22.5, 1.0844], [22.8, 1.07], [22.97, 2.2], [24.31, 2.32], [24.68, 1], cx=[[22.5, .56], [22.97, .525]], cy=[[22.5, .38], [22.97, .467]])], [24.75, "A", {}],
                   [33.7, "A", hit([33.86, 1], [33.99, 1.3], [34.17, 1.32], [34.3, 1.7], [34.8, 1.76], [34.95, 1], cx=[[33.9, .56], [34.65, .47]], cy=.41)], [35.0, "A", push([35.0, 1], [38.0, 1.16], [39.6, 1.16], [41.5, 1], cx=.46, cy=.47)], [41.6, "A", {}], [43.1, "A", hit([43.1, 1.7], [45.08, 1.78], [45.57, 1], cx=[[44, .385], [45.3, .45]], cy=.39)], [45.6, "A", {}],
                   [48.2, "A", hit([48.28, 1], [48.48, 2.1], [49.93, 2.22], [50.24, 1], cx=.535, cy=.468)], [50.27, "A", {}], [66.6, "C1", {"zoom": [[66.6, 1.78], [69.4, 1.86]], "cx": .37, "cy": .57}], [69.4, "B", {"zoom": 1.08, "cx": .6, "cy": .62}], [72.0, "A", {}],
                   [76.4, "A", push([76.4, 1], [78.8, 1.14], [79.4, 1.14], [80.9, 1], cx=.42, cy=.5)], [82.4, "A", hit([82.78, 1], [82.98, 2.2], [83.95, 2.28], [84.28, 1.18], cx=[[82.5, .5], [82.98, .5], [84.15, .28]], cy=[[82.98, .485], [83.9, .462], [84.28, .5]])], [85.3, "A", {}], [87.23, "C", {"zoom": [[87.23, 1.78], [89.45, 1.88]], "cx": .37, "cy": .57}], [89.45, "A", {}], [91.7, "A", hit([91.76, 1], [92.01, 1.5], [93.52, 1.56], [93.99, 1], cx=[[92.01, .41], [93.3, .44]], cy=[[92.01, .385], [93.6, .42]])], [94.1, "A", {}], [101.15, "C2", {"zoom": [[101.15, 1.95], [103, 2.0]], "cx": .405, "cy": .52}], [103.0, "A7", {}], [104.25, "C3", {"zoom": [[104.25, 2.0], [106.95, 2.1]], "cx": .405, "cy": .52}]], dim=[[0, 2.2, .3], *[[g["at"], g["to"] + (.1 if g["down"] > .1 else .3), .38] for g in GHOSTS[:5]], [101.55, 103.3, .3], [104.0, 107.3, .3], [14.5, 16.5, .3], [28.3, 30.1, .25], [36.15, 37.55, .35], [74.9, 76.25, .3], [91.85, 94.2, .5], [95.35, 97.6, .34]],
            logo=dict(file=D + "/an/logo.png", at=106.96, y=560, width=860, alone=106.9, dark=.05, rise=0, space=dict(eclipse=D + "/w/eclipse.png", ring=D + "/w/ring.png", disc=D + "/w/disc.png")), wav=D + "/a/f.wav", sound_to=107.6, fade_out=.8, end=END, black=.5)
json.dump(plan, open(OUT, "w"), ensure_ascii=False); print(len(DRAWN) + len(PAGE), "drawn scenes,", round(sum(o["to"] - o["at"] for o in DRAWN + PAGE), 1), "s;", len(ZH), "lines")
