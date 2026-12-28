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
# ---------------------------------------------------------------- the words of the last chorus, big, each character as it is sung (kinetic.py)
col = lambda text, x, y, size, times, how="ghost", wide=1, gap=1.04: [[c, x, round(y + (i + .5) * size * gap), size, round(t - .04, 3), how if isinstance(how, str) else how[i], wide] for i, (c, t) in enumerate(zip(text, times))]
KIN = [
 dict(at=82.2,to=84.62,go="strips",fout=.2,outline=[84.05],chars=[["血",235,300,330,82.31,"slit",1],["泥",235,650,330,82.76,"slit",1]]+col("ついたって",560,150,128,(83.25,83.45,83.85,84.25,84.32),"ghost"),lines=[[455,120,455,860,83.2]]),
 dict(at=87.4,to=89.45,go="cut",outline=[88.95],chars=col("革命道中",150,84,150,(87.53,88.05,88.37,88.67),"slit")+col("だって",940,120,112,(89.0,89.2,89.38),"ghost"),lines=[[246,80,246,760,87.6]]),
 dict(at=89.6,to=90.63,go="slit",fout=.1,outline=[90.27],chars=[["君",400,330,430,89.71,"slam",1],["に",770,470,240,90.41,"ghost",1]]),
 dict(at=90.55,to=91.85,go="tilt",fout=.2,grow=.03,cast=[26,30,26],chars=[["夢",285,440,640,90.59,"slam",.74],["中",800,440,640,90.91,"slam",.74]]),
 dict(at=91.8,to=94.1,go="soak",fout=.2,outline=[92.9],chars=[["暗",165,250,190,91.88,"ghost",1],["闇",205,520,320,92.31,"slit",1]]),
 dict(at=92.8,to=94.1,go="soak",fout=.2,drift=[0,14],chars=col("染み込む",925,95,150,(92.93,93.17,93.45,93.66),"soak"),lines=[[815,90,815,840,92.9]]),
 dict(at=94.05,to=95.2,go="slit",fout=.12,cast=[18,22,20],chars=[["世",250,350,430,94.11,"slam",.82],["界",620,350,430,94.56,"slam",.82],["で",915,450,200,94.93,"ghost",1]]),
 dict(at=95.15,to=97.42,go="strips",fout=.2,outline=[96.5],chars=col("見つけた",150,92,158,(95.27,95.8,96.22,96.73),["slit","ghost","ghost","ghost"]),lines=[[250,80,250,800,95.3]]),
]
JP = [v for v in JP if not 82 <= v[0] < 97.5] + [[84.4, 87.0, "血泥ついたって守りたい"]]          # the small Japanese line rests while the big words are there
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
PAGE = [
    dict(at=11.367, to=12.667, come="cut", go="cut", cells=[cell(11.367, at("break2", (11.434, .5)), [0, 624], [0, 26], "right", hold=11.7), cell(11.7, at("break2", (11.834, .5)), [648, 1270], [26, -26], "left", hold=12.0), cell(12.0, at("break2", (12.034, .5)), [1294, 1920], [-26, 0], "right", hold=12.17), *[cell(12.267 + .0334 * n, [[12.267 + .0334 * n, film("pop"), sec, .5]], box, sl, side, hold=12.267 + .0334 * n + keep) for n, (sec, keep, box, sl, side) in enumerate(((2.45, .34, [0, 420], [0, 26], "right"), (2.2, .16, [444, 866], [26, -26], "left"), (.42, .3, [890, 1316], [-26, 26], "right"), (2.8, .1, [1340, 1920], [26, 0], "left")))]]),
    dict(at=70.8, to=72.5, come="cut", go="right", cells=[cell(70.8, at("hot", (70.933, .5)), [0, 624], [0, 26], "right"), cell(71.1, at("hot", (71.1, .5)), [648, 1270], [26, -26], "left"), cell(71.45, at("hot", (71.5, .5)), [1294, 1920], [-26, 0], "right"), cell(71.93, at("hot", (71.934, .5)), [0, 1920], [0, 0], "left", full=1)]),
    dict(at=84.37, to=85.68, come="cut", go="left", cells=[cell(84.37, at("guard", (84.367, .5)), [648, 1920], [26, 0], "right", full=1), cell(84.97, at("guard", (84.97, .5)), [0, 624], [0, 26], "left")])]
for c, end in ((PAGE[0]["cells"][3], 12.6), (PAGE[1]["cells"][0], 71.067), (PAGE[1]["cells"][1], 71.434), (PAGE[1]["cells"][2], 71.9), (PAGE[1]["cells"][3], 72.56), (PAGE[2]["cells"][0], 84.767), (PAGE[2]["cells"][1], 85.63)): c["hold"] = end
A = [D + "/w/A.mp4"]; plan = dict(stage=[[68.65, 68.717, .49, .43, .61, .4625], [68.717, 68.75, .49, .43, .61, .4621], [68.75, 68.817, .49, .43, .61, .4617], [68.75, 68.817, .49, .43, .5145, .463], [68.75, 68.817, .531, .43, .61, .4623], [68.75, 68.817, .535, .43, .61, .4632], [68.75, 68.817, .539, .43, .61, .4647], [68.717, 68.75, .538, .43, .61, .4632], [68.817, 69, .522, .43, .61, .4621]],
    clips={"A": A + [D + "/w/Am.mp4", 0, 0], "A0": A + [D + "/w/m/A0.mp4", 0, 0], "A7": A + [D + "/w/m/A7.mp4", 0, 2828], "B": [D + "/w/B.mp4", None, -.0602], "C": [D + "/w/C.mp4", D + "/w/Cm2.mp4", .2144, 2620], "C1": [D + "/w/C.mp4", D + "/w/Cwm.mp4", .2144, 2002], "C2": [D + "/w/C.mp4", D + "/w/Cem.mp4", .2144, 3037], "C3": [D + "/w/C.mp4", D + "/w/Cem.mp4", -.18, 3037]}, style=STYLE, words=WORDS, jp=JP, zh=ZH, kin=KIN, jp_at=[1398, 50, "small_jp"], zh_at=[1468, 46, "small_zh"], say=[[105.05, 106.75, "主唱：好想吃宵夜喔", "I could really go for a late-night snack...", 106.2]], ghosts=GHOSTS, swallow=[106.45, 106.95, 107.6, [1000, 640]], drawn=DRAWN, page=PAGE,
            shots=[[0, "A0", {}], [2.2, "A0", push([6.0, 1], [6.4, 1.3], [7.05, 1.36], [7.35, 1], cx=.66, cy=.62)], [7.5, "A", {}], [19.2, "A", push([19.2, 1], [21.6, 1.1], [22.2, 1.1], [23.4, 1], cx=.56, cy=.38)], [23.5, "A", {}], [35.0, "A", push([35.0, 1], [38.0, 1.16], [39.6, 1.16], [41.5, 1], cx=.46, cy=.47)], [41.6, "A", {}], [66.6, "C1", {"zoom": [[66.6, 1.78], [69.4, 1.86]], "cx": .37, "cy": .57}], [69.4, "B", {"zoom": 1.08, "cx": .6, "cy": .62}], [72.0, "A", {}],
                   [76.4, "A", push([76.4, 1], [78.8, 1.14], [79.4, 1.14], [80.9, 1], cx=.42, cy=.5)], [82.4, "A", push([82.4, 1], [84.4, 1.18], cx=[[82.4, .5], [84.3, .3]], cy=.5)], [85.3, "A", {}], [87.23, "C", {"zoom": [[87.23, 1.78], [89.45, 1.88]], "cx": .37, "cy": .57}], [89.45, "A", {}], [101.15, "C2", {"zoom": [[101.15, 1.95], [103, 2.0]], "cx": .405, "cy": .52}], [103.0, "A7", {}], [104.25, "C3", {"zoom": [[104.25, 2.0], [106.95, 2.1]], "cx": .405, "cy": .52}]], dim=[[0, 2.2, .3], *[[g["at"], g["to"] + (.1 if g["down"] > .1 else .3), .38] for g in GHOSTS[:5]], [101.55, 103.3, .3], [104.0, 107.3, .3], [91.85, 94.2, .5], [95.35, 97.6, .34]],
            logo=dict(file=D + "/an/logo.png", at=106.96, y=560, width=860, alone=106.9, dark=.05, rise=0, space=dict(eclipse=D + "/w/eclipse.png", ring=D + "/w/ring.png", disc=D + "/w/disc.png")), wav=D + "/a/f.wav", sound_to=107.6, fade_out=.8, end=END, black=.5)
json.dump(plan, open(OUT, "w"), ensure_ascii=False); print(len(DRAWN) + len(PAGE), "drawn scenes,", round(sum(o["to"] - o["at"] for o in DRAWN + PAGE), 1), "s;", len(ZH), "lines")
