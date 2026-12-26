"""The vocalist's own cut: opening with the first ball, then from just before the soft line to the end; the opening's music fades out over the start of part two.
usage: plan_user.py WORK_FOLDER OUT.json [4k]   (4k: clips of w4/, for SCALE=2; b/b48.wav: sound of the remastered video, w2/: its working clips, a/tr1.npy: track of the sign)
The two parts and the straight fade of the first one were measured from the vocalist's own export; picture and sound come from the file in the cloud folder."""
import json, sys
S, OUT = sys.argv[1:3]; BIG = len(sys.argv) > 3; clips = {k: [f"{S}/{'w4' if BIG else 'w2'}/{k}.mp4", v] for k, v in {"F": 14, "D1": 11, "D2": 18.5, "E1": 169, "E2": 182, "G": 194, "H1": 204, "H2": 215, "H3": 226, "H4": 237, "END": 1000, "TITLE": 2000, "COLD": 3000}.items()}   # END: the band kneeling under the sign, its own clip; TITLE: the film's title animation (title_card.py)
snd = [[11.0787, 23.712, 0], [169.6072, 239.5072, 0], [2000, 2004.1333, 0], [240.6667, 244.0667, 6], [1000, 1005.1, 1.5]]; T = [0]   # ... the last chord | the film's title, silent | "we have courage" and the laughing audience | on their knees
for a, b, _ in snd: T.append(T[-1] + b - a)
o = lambda c: next(T[i] + c - a for i, (a, b, _) in enumerate(snd) if a - .3 <= c <= b); f = lambda t: round(t * 30) / 30
shots = [[0, None, {}], [f(T[1]), None, {}], [f(o(193.75)), 14.5, {"zoom": 1.55, "cx": .72, "cy": .34, "bw": 1}],
         [f(o(194.6)), None, {"zoom": [[203.45, 1.9], [204.15, 1.0]], "cx": .5, "cy": .5, "follow": [[203.45, 1], [204.15, 0]], "track": S + "/a/tr1.npy", "dx": .165, "dy": .095, "smooth": .35}], [f(o(204.3)), None, {}], [f(T[2]), None, {}], [f(T[3]), None, {}], [f(T[4]), None, {"dissolve": .3}]]
L = lambda a, b, jp, zh: {"at": round(o(a), 2), "to": round(o(b), 2), "style": "lyric", "text": [jp, zh], "y": .705}
V = lambda a, b, t: {"at": round(o(a), 2), "to": round(o(b), 2), "style": "singer", "text": [t], "y": .27, "x": .56}
B = lambda a, b, t: {**V(a, b, t), "style": "band", "text": [t, "（團員喊的）"], "y": .283}
words = [{"at": 0, "to": round(o(14.88), 2), "style": "title", "text": ["SPYAIR", "オレンジ", "一小節樂團 cover"], "y": .212, "x": .4},
         {"at": round(o(16.28), 2), "to": round(o(19.93), 2), "style": "note", "text": ["出包真的", "不能重來了⋯"], "y": .772, "x": .5},
         L(171.95, 177.05, "少し苦い　オレンジのよう", "像帶著些許苦味的橘子"), L(177.12, 181.25, "後に残った切なさ", "那份留在心裡的惆悵"),
         L(181.4, 183.8, "あと1秒だけ", "再一秒就好"), L(183.8, 186.1, "もう1秒だけ", "再多一秒就好"), L(186.18, 191.1, "なんて　惜しみながら行くよ", "即使如此不捨，也要繼續前行"),
         {"at": round(o(192.9), 2), "to": round(o(194.7), 2), "style": "crowd", "text": ["觀眾：還要打啊？"], "y": .465, "x": .52},
         V(194.74, 195.6, "打！"), V(195.7, 197.05, "打！"), V(197.23, 198.28, "哪次不打！"), B(198.42, 199.36, "球不落地！"), B(199.42, 200.12, "球不落地！"), {**B(200.16, 201.85, "各位，交給你們了！"), "style": "band_long", "x": .605},
         L(202.78, 206.85, "限られた時間が", "那些有限的時光"), L(206.85, 208.15, "いつか", "總有一天"), L(208.22, 212.4, "ふいに　恋しくなっても", "即使忽然令人懷念"),
         L(212.45, 214.8, "立ち止まらないで", "也別停下腳步"), L(214.85, 217.45, "振り返らないで", "別回頭"), L(217.72, 221.8, "君は進んで行けばいいんだよ", "你只要繼續向前走就好了"),
         L(221.86, 225.7, "きっと", "一定……"), L(231.62, 236.05, "きっと", "一定……"),
         {**V(240.85, 242.2, "我們很有勇氣！"), "y": .7, "x": .5},
         {"at": round(o(1000.3), 2), "to": round(o(1002.75), 2), "style": "band", "text": ["老闆，對不起！"], "y": .385, "x": .5}]
C = lambda a, b, fx=.5, zo=1, fy=.5, hold=0: [S + ("/e/w/all4.mp4" if BIG else "/e/w/all.mp4"), a / 30, (b - a + hold) / 30, fx, zo, fy, b - a]   # frames a to b (not included) of the trailer recording, bottom subtitles cut off; hold: frames the last one stays
G = lambda a, b, fx=.5, zo=1, fy=.5, hold=0: [S + "/g/w/all.mp4", a / 30, (b - a + hold) / 30, fx, zo, fy, b - a]   # the same from the third recording (app buttons and subtitles cut off)
A = lambda at, *segs, **k: {"at": at, "to": round(at + sum(s[2] for s in segs), 4), "box": [40, 720], "segs": segs, **k}
WIDE = {"box": [80, 540], "feather": [70, 130], "op": .8}; BACK = {"box": [50, 640], "feather": [60, 50], "op": .8}; FULL = {"box": [0, 1920], "feather": [1, 1]}; HARD = {"feather": [1, 1], "op": 1, "fin": .01, "fout": .01}
# the rivals Hinata (orange hair) and Kenma (yellow hair, red shirt): they meet, face each other, fight, smile; Kageyama, their teams, the crow and the cat in between
anime = [A(10.1333, C(1050, 1084, .5, [1, 1.05], .5, 13), G(477, 504, .6), G(504, 506, .1), G(506, 507, .3, hold=7), **FULL, op=1, fin=.07, fout=.1),   # Kageyama serves: his hand meets the ball on the first part's last chord (16.78 s), it flies while the chord rings out and lands when that is gone
         A(14.5, C(94, 134, .62), C(403, 447, .55), C(447, 481, .6), fin=.5),                          # the day they met
         A(20.1, C(643, 691), **WIDE, fout=.01), A(21.7, G(680, 714, .8, [1, 1.05], .7), box=[50, 660], feather=[50, 40], op=.82, fin=.01),                                # across the net; then Kageyama and Hinata under an orange sky
         A(23.8, C(1803, 1817), C(1817, 1833, .5), **BACK), A(26.2, C(1833, 1854, .5, 1.06, 0), C(1854, 1877, .5, 1.06, 0), **BACK),   # one more second: his side in red, then the other side in blue
         A(29.5, G(2007, 2042, .5), C(1358, 1377, .4)),                                                # the orange team
         A(45.7333, C(2090, 2093, .3), C(2093, 2098, .5), C(2098, 2100, .74, hold=5), **FULL, op=.94, fin=.01, fout=.01),   # the second ball is hit: he storms at us over the whole picture
         A(46.2333, C(2101, 2125, .45), box=[0, 700], op=.88, fin=.04, fout=.25, feather=[1, 200]),    # and it flies over; then nothing in front of the real ball and the listener who really plays it back (52.5 s)
         A(47.7667, G(1981, 2007, .6), box=[0, 860], feather=[1, 220], op=.94, fin=.05, fout=.01),    # received! ...
         A(48.6333, C(2137, 2156, .55), box=[0, 700], op=.88, fin=.01, feather=[1, 200]),              # ... and the other side has to run
         A(50.9, C(822, 880), C(1430, 1455), op=.82),                                                  # suddenly missed: the two old coaches, rivals for life (the film's own words stay)
         A(54.8, G(2192, 2211, .7), G(2211, 2221, .5), G(2235, 2250, .5), op=.8),                      # do not stop: Tanaka runs up and smashes
         A(57.1667, C(1877, 1904, .5, 1.06, 0), C(1904, 1927, .5, 1.06, 0)),                           # do not look back
         A(60.9, C(1655, 1674), C(1600, 1618, .6), C(1674, 1694)),                                     # just keep going: everybody cheers
         A(65.0, C(1207, 1248, .5), C(1248, 1266, .5), C(250, 262, .9), **WIDE)]                       # "surely": Kageyama sets against Lev, whose eye turns into the cat's
anime += [A(69.0667, C(962, 1000, .42), box=[1130, 790], feather=[230, 1], op=.9, fin=.25, fout=.1),   # interlude: the court lies on the stage floor
          A(69.7333, C(268, 286, .5, 1.3, 1), C(939, 957, .5), G(2517, 2535, .55), G(2571, 2588, .72, hold=1), G(2588, 2606), box=[0, 960], line="bottom", slide=[-1, -1], **HARD),   # on the beat, over everything: the crow, then Hinata above ...
          A(70.0333, C(244, 262, 1), C(1976, 1985, .55), C(2018, 2031, .6, hold=5), C(880, 898, .45), G(2608, 2620, .55, hold=6), box=[960, 960], line="top", slide=[1, 1], **HARD),   # ... against the cat, then Kenma below, until eye meets eye; then they open like doors
          A(75.7333, G(643, 679, .5), G(2648, 2661, .5, [1, 1.05], .5, 11), box=[0, 900], feather=[1, 330], op=.8, fin=.35, fout=.35),   # "surely": the orange evening sky
          A(78.7333, C(1748, 1766), G(1856, 1874, .5, 1.06, 0), G(1884, 1902, .5, 1.06, 0), box=[0, 1250], feather=[1, 330], op=.95, fin=.07, fout=.3)]   # last bars: the toss, the run, the spike, then the band's last chord
P = {"wav": S + "/b/b48.wav", "clips": clips, "sound": snd, "wavs": {"2": [None, 2000], "4": [S + "/c/a.wav", 1000]}, "joins": [.12, .02, .06, .06], "tails": {"0": [0, 1.13, 1], "1": [0, .5, 1], "3": [.3, .03, 1]}, "anime": anime, "shots": shots, "shake": {"at": 3.0, "to": 6.2, "jolt": 20, "tremble": 6, "turn": .28, "zoom": .055}, "words": words, "crf": 15, "preset": "medium", "fade_out": .08}
# before the band's opening: Hinata wants the match that has no second try, Kenma smiles (cold_open.py); as in the vocalist's second export its sound runs on under the band and fades there (cold.wav holds that fade); C0 seconds, everything else moves back by that much
C0 = 4.1; LATE = 23 / 30   # LATE: the band comes in that much earlier in its song than when the drawn clips and the shake were set
T = [0] + [x + C0 for x in T]; bump = lambda q: {str(int(k) + 1): v for k, v in q.items()}
for s in P["shots"]: s[0] += C0
for q in P["words"]: q["at"], q["to"] = round(q["at"] + C0, 4), round(q["to"] + C0, 4)
for q in P["anime"] + [P["shake"]]: q["at"], q["to"] = (round((q[k] + C0 + LATE) * 30) / 30 for k in ("at", "to"))
P["words"][0]["cut"] = 1   # the title stands there from the first picture of the band
P["words"].insert(0, {"at": .4333, "to": C0, "style": "film", "text": ["來打不能重來的比賽吧 研磨"], "y": .715, "cut": 1}); P["shots"].insert(0, [0, None, {}]); P["sound"].insert(0, [3000, 3000 + C0, 0])
P["wavs"], P["tails"], P["joins"] = {"0": [S + "/e/cold.wav", 3000], **bump(P["wavs"])}, {"0": [0, 1.02, 0], **bump(P["tails"])}, [.03] + P["joins"]; json.dump(P, open(OUT, "w"), ensure_ascii=False, indent=1)
print("total %.2f s, joins %s" % (T[-1], [round(x, 2) for x in T]), [(round(s[0], 2), s[1]) for s in shots]); print([(w["at"], w["to"], w["text"][0]) for w in words])
