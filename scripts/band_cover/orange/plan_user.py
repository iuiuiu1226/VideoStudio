"""The vocalist's own cut: opening with the first ball, then from just before the soft line to the end; the opening's music fades out over the start of part two.
usage: plan_user.py WORK_FOLDER OUT.json   (b/b48.wav: sound of the remastered video, w2/: its working clips, a/tr1.npy: track of the sign)
The two parts and the straight fade of the first one were measured from the vocalist's own export; picture and sound come from the file in the cloud folder."""
import json, sys
S, OUT = sys.argv[1:3]; clips = {k: [f"{S}/w2/{k}.mp4", v] for k, v in {"F": 14, "D1": 11, "D2": 18.5, "E1": 169, "E2": 182, "G": 194, "H1": 204, "H2": 215, "H3": 226, "H4": 237, "END": 1000}.items()}   # END: the band kneeling under the sign, its own clip
snd = [[11.8453, 23.712, 0], [169.6072, 247.3072, 0], [1000, 1005.1, 1.5]]; T = [0]
for a, b, _ in snd: T.append(T[-1] + b - a)
o = lambda c: next(T[i] + c - a for i, (a, b, _) in enumerate(snd) if a - .3 <= c <= b); f = lambda t: round(t * 30) / 30
shots = [[0, None, {}], [f(T[1]), None, {}], [f(o(193.75)), 14.5, {"zoom": 1.55, "cx": .72, "cy": .34, "bw": 1}],
         [f(o(194.6)), None, {"zoom": [[203.45, 1.9], [204.15, 1.0]], "cx": .5, "cy": .5, "follow": [[203.45, 1], [204.15, 0]], "track": S + "/a/tr1.npy", "dx": .165, "dy": .095, "smooth": .35}], [f(o(204.3)), None, {}], [f(T[2]), None, {"dissolve": .3}]]
L = lambda a, b, jp, zh: {"at": round(o(a), 2), "to": round(o(b), 2), "style": "lyric", "text": [jp, zh], "y": .705}
V = lambda a, b, t: {"at": round(o(a), 2), "to": round(o(b), 2), "style": "singer", "text": [t], "y": .27, "x": .56}
B = lambda a, b, t: {**V(a, b, t), "style": "band", "text": [t, "（團員喊的）"], "y": .283}
words = [{"at": 0, "to": round(o(14.88), 2), "style": "title", "text": ["SPYAIR", "オレンジ", "一小節樂團 cover"], "y": .212, "x": .4},
         {"at": round(o(16.28), 2), "to": round(o(19.93), 2), "style": "note", "text": ["第一次砸場地的招牌", "很緊張……"], "y": .772, "x": .5},
         L(171.95, 177.05, "少し苦い　オレンジのよう", "像帶著些許苦味的橘子"), L(177.12, 181.25, "後に残った切なさ", "那份留在心裡的惆悵"),
         L(181.4, 183.8, "あと1秒だけ", "再一秒就好"), L(183.8, 186.1, "もう1秒だけ", "再多一秒就好"), L(186.18, 191.1, "なんて　惜しみながら行くよ", "即使如此不捨，也要繼續前行"),
         {"at": round(o(192.9), 2), "to": round(o(194.7), 2), "style": "crowd", "text": ["觀眾：還要打啊？"], "y": .465, "x": .52},
         V(194.74, 195.6, "打！"), V(195.7, 197.05, "打！"), V(197.23, 198.28, "哪次不打！"), B(198.42, 199.36, "球不落地！"), B(199.42, 200.12, "球不落地！"), {**B(200.16, 201.85, "各位，交給你們了！"), "style": "band_long", "x": .605},
         L(202.78, 206.85, "限られた時間が", "那些有限的時光"), L(206.85, 208.15, "いつか", "總有一天"), L(208.22, 212.4, "ふいに　恋しくなっても", "即使忽然令人懷念"),
         L(212.45, 214.8, "立ち止まらないで", "也別停下腳步"), L(214.85, 217.45, "振り返らないで", "別回頭"), L(217.72, 221.8, "君は進んで行けばいいんだよ", "你只要繼續向前走就好了"),
         L(221.86, 225.7, "きっと", "一定……"), L(231.62, 236.05, "きっと", "一定……"),
         {"at": round(o(1000.3), 2), "to": round(o(1002.75), 2), "style": "band", "text": ["老闆，對不起！"], "y": .385, "x": .5}]
C = lambda n, a, b, fx=.5, zo=1: [f"{S}/e/w/{n}.mp4", a / 30, (b - a) / 30, fx, zo]   # frames a to b (not included) of a stretch of the trailer recording, bottom subtitles cut off
A = lambda at, *segs, **k: {"at": at, "to": round(at + sum(s[2] for s in segs), 4), "box": [40, 720], "segs": segs, **k}
anime = [A(14.5, C("sky", 21, 101, .62), C("hinata", 4, 36, .55), fin=.5),                 # like a slightly bitter orange: the day the two met
         A(23.8, C("set", 18, 46)), A(26.2, C("set", 47, 75), C("low", 3, 23)),            # one more second: the ball in the air, the next step
         A(29.5, C("hands", 9, 27), C("fists", 10, 25)),                                   # going on while holding on to it
         A(45.7333, C("spike", 3, 45), box=[0, 860], op=.85, fin=.04, feather=[1, 300]),   # the second ball is hit
         A(50.9, C("crow", 3, 54)), A(54.8, C("step", 4, 36)),                             # suddenly missed / do not stop
         A(57.1667, C("back", 5, 52)),                                                     # do not look back
         A(60.9, C("team", 4, 26), C("cheer", 5, 41)),                                     # just keep going: everybody cheers
         A(65.0, C("rally", 4, 52), C("rally", 56, 71, .6))]
json.dump({"wav": S + "/b/b48.wav", "clips": clips, "sound": snd, "wavs": {"2": [S + "/c/a.wav", 1000]}, "joins": [.12, .06], "tails": {"0": [0, 1.13, 1], "1": [.35, .03, 1]}, "anime": anime, "shots": shots, "shake": {"at": 3.0, "to": 6.2, "jolt": 20, "tremble": 6, "turn": .28, "zoom": .055}, "words": words, "crf": 15, "preset": "medium", "fade_out": .08}, open(OUT, "w"), ensure_ascii=False, indent=1)
print("total %.2f s, joins %s" % (T[-1], [round(x, 2) for x in T]), [(round(s[0], 2), s[1]) for s in shots]); print([(w["at"], w["to"], w["text"][0]) for w in words])
