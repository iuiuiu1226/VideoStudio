"""Plan with the soft line after the bridge: first ball -> soft line -> last chorus -> talk with the audience -> second ball -> closing hits.
usage: plan_soft.py WORK_FOLDER OUT.json   (a/: camera sound and tracks, w/: 4K working clips)"""
import json, sys
S, OUT = sys.argv[1:3]; clips = {k: [f"{S}/w/{k}.mp4", v] for k, v in {"A": 12, "B1": 169, "B2": 179, "B3": 189, "B4": 199, "C1": 230, "C2": 239}.items()}
snd = [[13.005, 20.805, 0], [172.015, 205.018, 0], [236.13, 239.93, 3.5], [243.35, 247.28, 4]]; T = [0]
for a, b, _ in snd: T.append(T[-1] + b - a)
o = lambda c: next(T[i] + c - a for i, (a, b, _) in enumerate(snd) if a - .3 <= c <= b); f = lambda t: round(t * 30) / 30
shots = [[0, 13.005, {}], [f(T[1]), None, {"zoom": [[172, 1.35], [177.4, 1.75]], "cx": [[172, .57], [177.4, .63]], "cy": [[172, .5], [177.4, .52]]}], [f(o(177.416)), None, {}],
         [f(o(193.75)), 14.5, {"zoom": 1.55, "cx": .72, "cy": .34, "bw": 1}],
         [f(o(194.6)), 194.6, {"zoom": [[203.45, 1.9], [204.15, 1.0]], "cx": .5, "cy": .5, "follow": [[203.45, 1], [204.15, 0]], "track": S + "/a/tr1.npy", "dx": .165, "dy": .095, "smooth": .35}],
         [f(T[2] + 1.5), None, {}], [f(T[3]), None, {}]]
L = lambda a, b, jp, zh: {"at": round(o(a), 2), "to": round(o(b), 2), "style": "lyric", "text": [jp, zh], "y": .705}
V = lambda a, b, t: {"at": round(o(a), 2), "to": round(o(b), 2), "style": "singer", "text": [t], "y": .27, "x": .56}
words = [{"at": 0, "to": 3.3, "style": "title", "text": ["SPYAIR", "オレンジ", "一小節樂團 cover"], "y": .205, "x": .4},
         L(171.97, 177.05, "少し苦い　オレンジのよう", "像帶著些許苦味的橘子"), L(177.12, 181.25, "後に残った切なさ", "那份留在心裡的惆悵"),
         L(181.4, 183.8, "あと1秒だけ", "再一秒就好"), L(183.8, 186.1, "もう1秒だけ", "再多一秒就好"), L(186.18, 191.1, "なんて　惜しみながら行くよ", "即使如此不捨，也要繼續前行"),
         {"at": round(o(193.33), 2), "to": round(o(194.7), 2), "style": "crowd", "text": ["你這樣還敢打？"], "y": .462, "x": .52},
         V(194.74, 195.6, "打！"), V(195.7, 197.05, "打！"), V(197.23, 198.28, "哪次不打！"), V(198.39, 199.55, "哪次不打！")]
json.dump({"wav": S + "/a/a48.wav", "clips": clips, "sound": snd, "joins": [.03, .3, .3], "shots": shots, "words": words, "crf": 15, "preset": "medium", "fade_out": .08}, open(OUT, "w"), ensure_ascii=False, indent=1)
print("total %.2f s, joins %s" % (T[-1], [round(x, 2) for x in T]), [(round(s[0], 2), s[1]) for s in shots], [(w["at"], w["to"], w["text"][0]) for w in words])
