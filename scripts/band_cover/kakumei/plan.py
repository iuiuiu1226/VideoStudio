"""Lyrics, drawn scenes and shots of the 革命道中 cover, written out as plan.json for render.py.      usage: plan.py WORK_FOLDER OUT.json
The band's picture stays clean: one small line of the song and its translation. The big lettering of the anime's lyric film lives in the drawn scenes, behind the figures;
with the band it comes only twice: the title, and one 革命道中 in the last chorus.
WORK_FOLDER/lyr.txt: "Japanese|Chinese", one line of the song each, word for word as the band gave them. Times are those of the close film, taken from its separated voice."""
import json, sys

D, OUT = sys.argv[1], sys.argv[2]; I = []; END = 108.4; LO, HI = 60, 1020          # what Instagram's grid and buttons leave free
STYLE = {
    "zh": dict(face="zh", fill="#ffffff", line=["#120a1c", 4], shade=.8), "jp": dict(face="pop", fill="#ffffff", line=["#120a1c", 5], shade=.8), "small": dict(face="small", fill="#ffffff", line=["#120a1c", 3], shade=.8),
    "title": dict(face="pop", fill=["#fff6a8", "#ffd21f"], line=["#e4002b", 8], cast=[9, 11, "#3a0010"]), "rebel": dict(face="mincho", fill="#fffaf0", line=["#d10032", 8], line2=["#1a0010", 14]),
    "lemon": dict(face="pop", fill=["#fff67a", "#ffcf0a"], cast=[9, 12, "#4a3300"], line=["#4a3300", 4]), "ember": dict(face="brush", fill=["#ffffff", "#ffe9a0"], glow=["#ff3a00", 30, 1.], line=["#3a0a00", 8]),
    "pinkdots": dict(face="pop", fill="#ff4df4", dots=["#b414dc", 22], line=["#ffffff", 7], line2=["#2a0a3a", 11]), "bluedots": dict(face="pop", fill=["#2457ff", "#22b4ff"], dots=["#0a1c7a", 24], line=["#ffffff", 7], line2=["#0a1238", 11]),
    "lit": dict(face="mincho", fill="#ffffff", glow=["#5a0aa8", 26, .9], line=["#3a0a6a", 6]), "love": dict(face="brush", fill="#ffffff", line=["#ff3f9c", 9], line2=["#5a0a3a", 14]),
    "cursed": dict(face="mincho", fill="#ffffff", line=["#1a0006", 9]), "sick": dict(face="mincho", fill="#16f7a6", line=["#00261a", 9]), "gold": dict(face="mincho", fill=["#ffffff", "#ffd45f"], line=["#2e1c4a", 6], glow=["#ffc13a", 24, .7]),
    "found": dict(face="sharp", fill=["#e2ffff", "#22ccff"], cast=[10, 12, "#07407c"], line=["#07407c", 4]), "lime": dict(face="pop", fill=["#e6ff5a", "#1fff4a"], line=["#063a12", 7]), "shout": dict(face="sharp", fill=["#ffffff", "#ffe04a"], line=["#1a0000", 10], split=5)}


def item(at, to, chars, **k):
    """Characters stay between LO and HI: a wide group is made smaller."""
    half = lambda c: c[3] * (.36 if "ぁ" <= c[0] <= "ん" else .47); grow = 1 + k.get("grow", 0) * (to - at); lo, hi = min(c[1] - half(c) for c in chars), max(c[1] + half(c) for c in chars); m = (lo + hi) / 2; f = min(1, (HI - LO) / ((hi - lo) * grow)); w = (hi - lo) * f * grow / 2; mid = min(max(m, LO + w), HI - w); y = sum(c[2] for c in chars) / len(chars)
    return dict(at=at, to=to, chars=[[c[0], round(mid + (c[1] - m) * f), round(y + (c[2] - y) * f), round(c[3] * f), *c[4:]] for c in chars], **k)


def put(at, to, text, times, places, style, **k):
    """text: its characters go to places [(x, y, size, turn)]; times: when each is sung."""
    assert len(text) == len(places) == len(times), (text, len(places), len(times)); return item(at, to, [[c, *p, max(0, round(times[i] - at, 3)), style[i] if isinstance(style, list) else style] for i, (c, p) in enumerate(zip(text, places))], **k)


row = lambda n, x, y, size, gap=1., turn=0, dy=0: [(round(x + (i - (n - 1) / 2) * size * gap), round(y + (i - (n - 1) / 2) * dy), size, turn) for i in range(n)]
col = lambda n, x, y, size, gap=1.04: [(x, round(y + i * size * gap), size, 0) for i in range(n)]
# ---------------------------------------------------------------- the small lines: when each line of the song begins and ends
T = [(2.3, 6.35), (7.3, 11.7), (12.6, 16.6), (17.8, 22.2), (22.45, 24.15), (24.25, 27.75), (28.0, 32.0), (33.75, 34.95), (35.05, 36.1), (36.2, 38.5), (38.6, 41.05), (41.15, 43.45), (43.65, 48.1), (48.4, 52.75), (52.95, 58.4), (58.85, 61.85), (62.0, 65.9), (66.75, 71.75), (72.5, 73.75), (73.85, 74.7), (74.8, 77.2),
     (77.3, 79.85), (80.0, 82.2), (82.35, 87.0), (87.3, 91.75), (91.95, 97.5), (97.85, 101.2)]
LY = [v.strip().split("|") for v in open(D + "/lyr.txt", encoding="utf-8") if "|" in v]; assert len(LY) == len(T), (len(LY), len(T)); JP = [[round(a - .1, 3), b, j] for (a, b), (j, _) in zip(T, LY)]; ZH = [[round(a - .1, 3), b, z] for (a, b), (_, z) in zip(T, LY)]
k = next(i for i, v in enumerate(ZH) if v[0] > 48); a, b, z = ZH[k]; ZH[k:k + 1] = [[a, 50.5, z.replace("，", "，\n")], [50.5, b, z]]          # two short rows beside the song's name, which the opening itself shows here
# ---------------------------------------------------------------- with the band: the title, and once 革命道中 behind everybody
I.append(put(0, 2.12, "革命道中", [0] * 4, [(350, 440, 330, 0), (730, 440, 330, 0), (350, 810, 330, 0), (730, 810, 330, 0)], "title", come="cut", grow=.015, fout=.25))
for text, y, size, st, gap in (("アイナ・ジ・エンド", 215, 40, "small", 1.1), ("一小節樂團 cover", 1330, 52, "zh", .9)): I.append(item(0, 2.12, [[c, 540 + (i - (len(text) - 1) / 2) * size * gap * (1 if ord(c) > 255 else .72), y, size, 0, 0, st] for i, c in enumerate(text) if c != " "], come="cut", layer="front", fout=.25))
I.append(put(87.25, 89.35, "革命道中", [87.25, 87.95, 88.35, 88.85], row(4, 540, 500, 250, .96), "rebel", come="slam", grow=.015, fout=.25))
# ---------------------------------------------------------------- drawn scenes, each on the words it shows
def scene(at, to, clip, start=0, pace=1., fx=.5, figures=None, words=(), **k): return dict(at=at, to=to, src=[f"{D}/an2/{clip}.mp4", start, pace], fx=fx, words=list(words), fin=k.pop("fin", .12), fout=k.pop("fout", .18), **({"figures": "light" if figures == "light" else f"{D}/an2/{clip}_f.mp4"} if figures else {}), **k)
E = 0.


def STEP(L, at, pace):
    """Where to look in a clip that is itself cut: [(second of the clip, fx), ...] -> jumps at the right moments of the film."""
    t = [at + (c - L[0][0]) / pace for c, _ in L]; return [[at - 1, L[0][1]]] + [v for i in range(1, len(L)) for v in ([round(t[i] - .018, 3), L[i - 1][1]], [round(t[i] - .017, 3), L[i][1]])] + [[at + 9, L[-1][1]]]


OVER = [
    scene(9.85, 11.45, "momo", 0, .87, .52, 1, [put(9.85, 11.6, "期待", [9.85, 10.0], [(280, 330, 430, -4), (800, 330, 430, 4)], "lemon", come="slam", fout=E), put(9.85, 11.6, "しちゃうよ", [10.12, 10.25, 10.36, 10.5, 10.72], row(5, 540, 1235, 180, .95, 0, -12), "lemon", come="pop", layer="front", fout=E)]),
    scene(14.42, 16.3, "fire", 0, .455, .56, None, [put(14.42, 16.5, "消えそうな", [14.45, 14.75, 14.95, 15.1, 15.25], row(5, 540, 320, 185, .95), "ember", come="flick", layer="front", wave=[6, 1.2, .9], fout=E), put(14.42, 16.5, "火に", [15.4, 15.85], [(470, 1130, 420, 0), (820, 1190, 220, 0)], "ember", come="slam", layer="front", fout=E)]),
    scene(20.0, 21.7, "reach", 0, .42, [[20.0, .4], [20.9, .42], [21.2, .8]], "light", [put(20.0, 21.9, "近づいて", [20.0, 20.18, 20.36, 20.54], row(4, 540, 330, 250, .96), "pinkdots", come="pop", fout=E), put(20.0, 21.9, "もいい？", [20.7, 20.9, 21.05, 21.2], row(4, 540, 1200, 210, .95), "pinkdots", come="pop", layer="front", fout=E)], hold=1.3),
    scene(28.3, 29.85, "tunnel", .02, .58, .5, None, [put(28.3, 30.0, "しめ", [28.3, 28.5], col(2, 215, 420, 270), "lit", come="fade", fin=.25, layer="front", drift=[0, -10], fout=E), put(28.3, 30.0, "やかに", [28.8, 29.05, 29.35], col(3, 860, 520, 270), "lit", come="fade", fin=.25, layer="front", drift=[0, 10], fout=E)]),
    scene(31.05, 32.05, "turn", 0, .42, .42, 1, [put(31.05, 32.2, "心", [31.1], [(800, 1130, 430, 4)], "love", come="slam", grow=.06, layer="front", fout=E)], fout=.06, hold=.86), scene(32.0, 33.6, "pose", .02, .92, STEP([(.02, .45), (.22, .67), (.533, .42), (.867, .5), (1.167, .62)], 32.0, .92), fin=.02),
    scene(36.15, 37.72, "carry", .17, .4, .4, 1, [put(36.15, 37.9, "呪いも", [36.2, 36.5, 36.78], [(240, 225, 340, 0), (510, 235, 220, 0), (740, 235, 220, 0)], "cursed", come="slam", fout=E), put(36.15, 37.9, "病も", [37.05, 37.35], [(300, 1240, 330, 0), (580, 1265, 220, 0)], ["sick", "cursed"], come="slam", layer="front", fout=E)], fout=.05),
    scene(37.67, 38.5, "clash_s", 0, .33, .5, None, [put(37.67, 38.7, "君となら", [37.7, 37.9, 38.02, 38.14], row(4, 540, 330, 250, .95), "lit", come="slam", layer="front", fout=E)], fin=.02),
    scene(42.3, 43.5, "tears", 0, .75, .54, None, [put(42.3, 43.7, "泣けるぜ", [42.35, 42.6, 42.85, 43.05], [(210, 290, 330, -4), (470, 330, 230, 2), (680, 320, 230, -2), (890, 300, 250, 4)], "gold", come="drop", layer="front", fout=E)]),
    scene(48.35, 50.5, "sun", .15, 1, .596, fin=.15),
    scene(56.35, 57.95, "glasses", 0, .6, .5, None, [put(56.35, 58.1, "見つけた", [56.4, 56.75, 57.05, 57.35], [(220, 260, 300, -6), (480, 255, 220, 3), (700, 245, 220, -3), (910, 260, 220, 6)], "found", come="slam", layer="front", fout=E)]),
    scene(64.2, 65.75, "joined", 0, .37, .45, "light", [put(64.2, 65.9, "二人で", [64.25, 64.7, 65.1], [(220, 400, 360, 0), (580, 400, 360, 0), (890, 430, 270, 0)], "bluedots", come="slam", fout=E)]),
    scene(69.95, 71.65, "okarun", 0, .88, .52, 1, [put(69.95, 71.8, "夢に", [69.95, 70.1], [(330, 330, 440, -4), (770, 370, 290, 4)], "lime", come="slam", fout=E), put(69.95, 71.8, "熱中", [70.3, 70.65], [(330, 1190, 360, 3), (740, 1190, 360, -3)], "lime", come="slam", layer="front", fout=E)]),
    scene(81.0, 82.35, "turbo_s", 0, .73, .5, None, [put(81.0, 82.5, "唸るぜ", [81.05, 81.45, 81.8], [(250, 320, 400, -5), (590, 340, 290, 3), (850, 330, 300, 5)], "shout", come="slam", grow=.01, layer="front", fout=E)]),
    scene(84.8, 86.45, "dive", .54, .4, STEP([(.54, .24), (.66, .45), (.89, .33)], 84.8, .4), "light", [put(84.8, 86.6, "守りたい", [84.85, 85.2, 85.5, 85.8], [(230, 1150, 390, 0), (520, 1180, 250, 0), (740, 1180, 250, 0), (940, 1180, 250, 0)], "rebel", come="fade", fin=.2, fout=E)]),
    scene(95.95, 97.1, "wave", 0, .4, .54, 1, [put(95.95, 97.3, "見つけた", [95.98, 96.25, 96.48, 96.7], [(190, 310, 320, -5), (450, 215, 240, 2), (690, 215, 240, -2), (905, 300, 240, 5)], "lemon", come="pop", fout=E)], zoom=[[95.95, 1], [97.1, 1.05]])]
A = [D + "/w/A.mp4"]; plan = dict(clips={"A": A + [None, 0], "A0": A + [D + "/w/m/A0.mp4", 0, 0], "A7": A + [D + "/w/m/A7.mp4", 0, 2828], "B": [D + "/w/B.mp4", None, -.0602], "C": [D + "/w/C.mp4", D + "/w/Cm.mp4", .2144, 2615]}, style=STYLE, words=I, jp=JP, zh=ZH, over=OVER,
            shots=[[0, "A0", {}], [2.2, "A", {}], [67.3, "B", {"zoom": 1.05, "cx": .6, "cy": .6}], [69.3, "A", {}], [87.25, "C", {"zoom": [[87.25, 1.62], [89.4, 1.7]], "cx": .36, "cy": .62}], [89.4, "A", {}], [101.2, "A7", {}]], dim=[[0, 2.2, .3]],
            logo=dict(file=D + "/an/logo.png", at=103.6, y=560, width=860, alone=105.6, dark=.9), wav=D + "/a/f.wav", sound_to=107.6, fade_out=1.6, end=END, black=.5)
json.dump(plan, open(OUT, "w"), ensure_ascii=False); print(len(I), "with the band,", len(OVER), "drawn scenes,", round(sum(o["to"] - o["at"] for o in OVER), 1), "s;", len(ZH), "lines")
