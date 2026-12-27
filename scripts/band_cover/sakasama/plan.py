"""Plan for the 逆様 (Polkadot Stingray, 氷の城壁 ending) film. usage: plan.py WORK_FOLDER OUT.json
The vocalist's own shortened close recording (B) is the film and the sound; film time = its time. Phrase starts: official song (forced alignment + its own moving lyrics), moved by the measured offsets, then the live singer's own note starts.
Same music, other files: wide recording = film - .3665 s before the vocalist's cut at 50.6 s, + 41.17 s after it; official video = film - 14.45 / + 30.73 (from 104 s: + 30.46); drawn ending = film - 41.02 from 97 s on."""
import json, numpy as np, sys
S, OUT = sys.argv[1:3]; f = lambda t: round(t * 30) / 30
clips = {"B": [S + "/w/B.mp4", 0], "A": [S + "/w/A.mp4", 132 - 41.17]}
WIDE = lambda a, b, z: (a, b, "A", {"zoom": z, "cx": .5, "cy": .56})
NEAR = lambda a, b, z, path: (a, b, "B", {"zoom": [[a, z], [b, z + .1]], "path": path})   # closer on the vocalist; path: where the middle of the picture goes [[time, x, y], ...]
cuts = [NEAR(31.35, 32.4, 1.65, [[31.4, .42, .43], [31.7, .5, .42], [32.1, .55, .44], [32.4, .56, .46]]),
        NEAR(38.0, 39.4, 1.7, [[37.6, .37, .42], [38.0, .36, .42], [38.3, .43, .43], [38.6, .44, .44], [39.4, .43, .44]]),     # also leaves the finger on the lens outside
        NEAR(56.36, 59.1, 1.95, [[56.3, .61, .45], [57.2, .6, .45], [57.8, .565, .45], [58.4, .52, .45], [59.1, .47, .45]]),
        NEAR(86.5, 87.7, 1.65, [[86.5, .51, .38], [87.0, .55, .39], [87.7, .5, .43]]),
        NEAR(95.97, 97.38, 1.95, [[96.0, .7, .44], [96.6, .64, .43], [97.3, .61, .43]]),
        WIDE(104.75, 107.4, [[104.7, 1.75], [107.4, 1.9]]), NEAR(107.4, 109.4, 1.85, [[107.4, .61, .47], [108.0, .54, .46], [108.6, .49, .45], [109.4, .51, .44]]),
        NEAR(112.95, 114.45, 1.75, [[112.9, .67, .41], [113.5, .65, .41], [114.4, .62, .42]]), WIDE(116.45, 118.45, [[116.4, 1.9], [118.5, 1.75]]),
        NEAR(119.65, 121.0, 1.85, [[119.6, .61, .44], [120.3, .6, .46], [121.0, .6, .47]])]
shots = [[0, "B", {}]]
for a, b, c, o in cuts:
    if shots[-1][0] == f(a): shots.pop()
    shots += [[f(a), c, o], [f(b), "B", {}]]
# ---- lyrics
Z = lambda a, b, t, y=.765, **k: {"kind": "zh", "at": a, "to": b, "text": t, "size": 46, "x": .5, "y": y, **k}
C = lambda a, b, t, x, y, size=84, big=None, **k: {"kind": "col", "at": a, "to": b, "text": t, "x": x, "y": y, "size": size, **({"big": big} if big else {}), "drift": 9, **k}
FR = lambda a, b, t, x, y, size=56, **k: C(a, b, t, x, y, size, frame="thin", drift=0, step=.05, **k)
TY = lambda a, b, t, x, y, step: {"kind": "type", "at": a, "to": b, "text": t, "x": x, "y": y, "size": 58, "step": step}
words = [C(.6, 12.3, "逆様", .5, .075, 236, {"0": 236, "1": 236}, drift=0, step=.18, turn=[[0, 180], [4.55, 180], [4.85, 0]], glow=1), C(1.3, 12.3, "ポルカドットスティングレイ", .73, .085, 34, lead=1.12, drift=0, step=.03), C(1.5, 12.3, "一小節樂團", .285, .1, 44, lead=1.12, drift=0, step=.03), {"kind": "en", "at": 1.8, "to": 12.3, "text": "cover", "x": .285, "y": .249, "size": 42, "glow": 0},
         FR(12.82, 17.7, ["うるさいわ", "時計の", "振り子が"], .8, .09), Z(12.95, 17.7, "煩死人了　那時鐘的鐘擺"),
         FR(17.98, 22.35, ["その瞬きが", "句点に見えて", "しまいそうだな"], .26, .1), Z(18.1, 22.35, ["那每一次擺動", "都彷彿看成了劃下句點"], .75),
         C(22.55, 26.45, "ねえ、静かな夜は", .2, .09, 66, step=.11, drift=5), Z(22.7, 26.45, "吶　在這寂靜的夜裡"),
         FR(26.7, 30.9, ["天地無用になる", "この瞬間が好き"], .5, .1), Z(26.9, 30.9, "我喜歡這個一切都顛倒過來的瞬間"),
         TY(31.35, 34.85, ["このまま", "誰", "になるのでしょう？"], .12, .585, .135), Z(31.6, 34.85, "繼續這樣下去　我究竟會成為誰呢？"),
         TY(35.02, 39.25, ["上書きされた", "目的", "はどこに行くの"], .12, .585, .165), Z(35.2, 39.25, ["那些被重新覆寫的目的", "又會去向何方？"], .75),
         {"kind": "en", "face": "sans", "at": 39.42, "to": 41.75, "text": "Stand by", "x": .5, "y": .64, "size": 96, "glow": 0}, Z(39.5, 41.75, "維持待命", .7),
         # chorus
         C(42.17, 45.7, "焦がして", .8, .085, 92, {"0": 236}, dim=44.6), C(43.22, 45.7, "孤独と", .2, .13, 92, {"0": 236, "1": 236}, dim=44.6), C(44.58, 45.75, "踊りましょう", .5, .3, 92, slant=.2, face="bold", glow=1, step=.09), Z(42.4, 45.7, "讓心灼熱起來　與孤獨共舞吧"),
         C(45.92, 48.9, "涙", .78, .13, 250, {"0": 250}, drift=26), C(46.95, 49.3, "になって", .63, .2, 92, slant=.2, face="bold", glow=1, drift=26), C(47.68, 50.45, "逃げないで", .2, .1, 96, {"0": 236}, drift=16), Z(46.05, 50.45, "別化作淚水逃走"),
         C(50.6, 54.2, "優しいって", .8, .08, 92, {"0": 236}), C(52.48, 54.2, "別に", .2, .16, 92, {"0": 150}), C(53.15, 54.25, "綺麗じゃない", .34, .2, 78, {"0": 140, "1": 140}, step=.06), Z(50.8, 54.25, "所謂的溫柔　也未必都是美好的"),
         C(54.4, 58.95, "聞かせてよ", .2, .1, 92, {"0": 170}, step=.13), C(56.38, 59.1, "我儘", .8, .1, 220, {"0": 220, "1": 220}, step=.4), Z(54.55, 59.1, "讓我聽聽你的任性吧"),
         # last chorus
         C(79.37, 82.95, "焦がして", .2, .085, 92, {"0": 236}, dim=81.85), C(80.58, 82.95, "孤独と", .8, .06, 88, {"0": 200, "1": 200}, dim=81.85), C(81.82, 83.0, "踊りましょう", .5, .08, 92, slant=.2, face="bold", glow=1, step=.09), Z(79.55, 82.95, "讓心灼熱起來　與孤獨共舞吧"),
         C(83.18, 86.1, "涙", .78, .13, 250, {"0": 250}, drift=26), C(84.2, 86.5, "になって", .63, .2, 92, slant=.2, face="bold", glow=1, drift=26), C(84.95, 87.75, "逃げないで", .2, .1, 96, {"0": 236}, drift=16), Z(83.3, 87.75, "別化作淚水逃走"),
         C(88.08, 91.7, "答えて、", .8, .085, 92, {"0": 236}), C(89.08, 91.7, "私は", .2, .13, 92, {"0": 200}), C(90.42, 91.75, "あなたじゃない", .5, .1, 92, slant=.2, face="bold", glow=1), Z(88.25, 91.75, "回答我——我並不是你"),
         C(92.08, 97.1, ["なけなしの", "私の本当"], .34, .1, 92, {"5": 130, "7": 130, "8": 130}, gap=140, step=.12, drift=5), Z(92.25, 97.1, "這是所剩無幾、屬於我自己的真實"),
         C(97.38, 100.7, "今は", .8, .085, 92, {"0": 236}, dim=99.25), C(98.08, 100.7, "二度と", .2, .11, 92, {"0": 236, "1": 236}, dim=99.25), C(99.25, 100.75, "ないのでしょう？", .5, .1, 78, slant=.2, face="bold", glow=1, step=.09), Z(97.55, 100.75, "此刻　不會再有第二次了吧？"),
         C(100.88, 104.95, "透明な", .8, .09, 120, {"0": 190, "1": 190}, step=.12), C(101.88, 104.95, "私の歌", .2, .06, 120, {"0": 190, "2": 210}, step=.16), Z(101.05, 104.95, "透明的、屬於我的歌"),
         C(105.52, 109.2, ["答えない本当を", "見つけ出して"], .37, .06, 72, {"0": 112, "4": 112, "5": 112, "7": 112}, gap=134, step=.17, drift=5), Z(105.65, 109.2, "去找出那個沒有答案的真實"),
         C(109.5, 114.4, ["ただひとつ、", "あなたが"], .665, .05, 92, {"6": 126, "7": 126, "8": 126}, gap=160, step=.17, drift=5), Z(109.65, 114.4, "唯一的——就是你"),
         {"kind": "en", "at": 121.05, "to": 124.45, "text": "Through the storm I rise,", "x": .5, "y": .45, "size": 82, "glow": .8}, {"kind": "en", "at": 122.6, "to": 124.45, "text": "breaking the wall of Ice", "x": .5, "y": .504, "size": 82, "glow": .8}, Z(121.25, 124.45, "穿越風暴　我將崛起　擊碎那座冰之城牆"),
         C(124.88, 126.4, "私たち", .5, .09, 170, {"0": 250}, step=.13), Z(125.0, 129.4, "我們彼此顛倒", .468, size=54, glow=1),
         {"kind": "col", "at": 126.45, "to": 129.4, "text": "さかさま", "x": .84, "y": .375, "size": 92, "frame": "violet", "step": .06, "turn": [[0, 0], [127.15, 0], [127.4, 180], [128.05, 180], [128.3, 360]]},
         C(129.95, 131.75, "逆様", .5, .075, 236, {"0": 236, "1": 236}, drift=0, step=.12, turn=[[0, 0], [131.3, 0], [131.6, 180]])]
# ---- drawn scenes: E the ending, R the official video (only parts without its own lyrics)
E = lambda at, to, st, **k: {"at": f(at), "to": f(to), "src": [S + "/w/e.mp4", st], **k}; R = lambda at, to, st, **k: {"at": f(at), "to": f(to), "src": [S + "/w/r.mp4", st], **k}
TOP = {"box": [0, 700], "feather": [1, 230], "op": .88}; SNOW = {"box": [0, 800], "feather": [1, 260], "mode": "screen", "floor": 30, "op": .95}
anime = [E(8.3, 12.75, 2.2, **{**TOP, "op": .6}, zoom=1.1, fx=.6, fin=1.2, fout=.4),                                            # the ice wall behind the title
         R(16.6, 17.8, 2.25, **TOP, zoom=1.12, fx=.42),                                                                           # he scratches his head: so loud
         R(18.95, 20.9, 4.8, **TOP, zoom=1.35, fx=.62, fy=.4), E(22.75, 25.6, 45.2, **TOP, zoom=1.12, fx=.62, fin=.4),            # the look away; the silent night
         R(30.62, 31.35, 15.62, fx=.49, op=.98, fin=.07, fout=.01), E(32.4, 34.8, 35.6, **TOP, zoom=1.16, fx=.6), E(35.2, 38.0, 48.45, fx=[[35.75, .285], [36.85, .74]], op=.98, fin=.12, fout=.01), R(39.85, 41.8, 25.82, **TOP, zoom=1.3, fx=.45, fy=.45, fin=.1),            # on the swings, over a hand on the phone; upright and upside down: who will I be; he meets a smiling self (and the phone is out of sight); stand by for the pinch
         E(41.8, 42.85, 1.4, fx=.5, tint=[1, .86, .7], op=.94, fin=.12, fout=.3), R(45.95, 47.4, 31.75, fx=.42, op=.95, fin=.06, fout=.2),            # the wall comes; tears
         R(51.0, 52.9, 81.75, **TOP, zoom=2.1, fx=.42, fy=.45), R(54.75, 56.3, 85.55, **TOP, zoom=2.0, fx=.2, fy=.45),
         R(60.2, 63.4, 90.7, box=[0, 760], feather=[1, 200], mode="screen", floor=26, op=1, zoom=1.05, fin=.4, fout=.5),        # alone in the ring of sound; the guitar solo stays the guitarist's own
         E(79.23, 79.4, 55.08, op=.8, fin=.08, fout=.01), E(79.4, 80.3, 55.27, mode="screen", floor=60, op=.9, fin=.01, fout=.5),   # the mirror breaks into the last chorus
         R(83.2, 84.7, 113.87, fx=.38, op=.95, fin=.06, fout=.2), E(88.15, 91.75, 10.1, box=[0, 800], feather=[1, 240], mode="screen", floor=22, op=1, zoom=1.35, fx=.72, fy=.45, fin=.4),
         E(92.2, 95.3, 14.1, **TOP, zoom=1.12, fx=.55, fin=.3), R(94.47, 95.97, 34.53, fx=.46, op=.98, fin=.1, fout=.01), R(97.95, 98.95, 128.58, fx=.56, op=.95, fin=.05, fout=.12),          # a hand to the light; her own smile, over the phone again; caught
         E(100.3, 104.7, 59.3, **SNOW, zoom=1.12, fx=[[101.0, .72], [104.6, .6]], fin=.8, fout=.4), E(109.5, 112.9, 63.9, **SNOW, zoom=1.5, fx=.37, fy=.45, fin=.4, fout=.5),   # her song in ice; "you"
         R(114.6, 116.1, 145.05, **TOP, zoom=1.12, fx=.45), R(116.2, 117.2, 150.3, **TOP, zoom=1.2, fx=.55), R(118.45, 118.95, 148.95, **TOP, zoom=1.12, fx=.5, fout=.05), R(118.95, 119.6, 149.6, **TOP, zoom=1.12, fx=.6, fin=.05),
         E(121.0, 122.65, 3.0, tint=[.96, .68, .42], op=.95, fin=.15, fout=.01), E(122.65, 122.85, 55.08, op=.9, fin=.02, fout=.01), E(122.85, 124.3, 55.27, mode="screen", floor=60, op=.95, fin=.01, fout=.8)]                                      # through the storm, and the wall breaks
# ---- the end: the last word turns over, and with it two who lie head to head; all four; the title builds and stays
O = lambda n, at, to, st, **k: {"at": f(at), "to": f(to), "src": [S + "/w/%s.mp4" % n, st, *k.pop("pace", [])], **k}
anime += [O("o1", 131.55, 132.4, 3.95, quarter=3, zoom=1.13, fy=1, op=1, fin=.16, fout=.01, angle=[[131.5, 100], [131.95, 0], [132.6, -4]]), O("o3", 132.25, 133.05, 1.05, quarter=3, zoom=1.13, fy=1, op=1, fin=.18, fout=.01, angle=[[132.2, 5], [133.1, -5]]),
          O("o3", 132.85, 134.3, 1.97, pace=[1.7], hold=1.27, op=1, fin=.2, fout=.01, fx=[[133.32, .5], [133.33, .64], [133.62, .64], [133.63, .5]])]
P = {"hide": {"B": S + "/w/box.npy"}, "wav": S + "/b/f.wav", "sound_to": 132.5, "end": f(136.4), "fade_out": .5, "black": .35, "logo": {"at": f(134.1), "src": [S + "/w/o3.mp4", 4.2, 1.6], "width": 860, "ink": [1290, 1080, 623], "paper": 250, "wipe": 140}, "clips": clips, "shots": shots, "turns": [[f(26.75), f(29.55)]], "words": words, "anime": anime,
     "card": {"at": f(126.45), "to": f(129.65), "top": {"clip": "B", "zoom": 1.9, "cx": .3, "cy": .52}, "bottom": R(0, 0, 146.63, zoom=1, fx=.5, hold=2.9)}}
json.dump(P, open(OUT, "w"), ensure_ascii=False, indent=1); print("end %.3f s, %d lyric items, %d drawn scenes" % (P["end"], len(words), len(anime)))
