#!/usr/bin/env python3
"""成片逐段量響度（每個剪輯清單項目只量講話的部分），跟全片中位數比，輸出每段要補幾 dB（JSON），給 gen_ep11 的 ADJ 用。
用法：python3 tools/section_loudness.py 成片.mp4 cuts/ep11/seg_main.json 輸出.json
"""
# 成片逐段量響度：每個剪輯清單項目（同一個人的一段話）只量講話的部分（ebur128 integrated，-70／相對 gate），跟中位數比
import sys, json, subprocess, re, numpy as np
V, SEG = sys.argv[1], sys.argv[2]
c = json.load(open(SEG))["clips"]
t = 0; rng = {}
order = []
for x in c:
    d = (x["out"] - x["in"]) + x.get("pad", 0) + x.get("hold", 0)
    k = x["id"][1:].split()[0].split("-")[0]
    if k not in rng: order.append(k); rng[k] = [t, t]
    rng[k][1] = t + (x["out"] - x["in"]) if True else t + d
    t += d
def lufs(a, b):
    r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", V, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    return float(m[-1]) if m else None
vals = {k: lufs(*rng[k]) for k in order}
med = float(np.median([v for v in vals.values() if v is not None]))
for k in order:
    print(f"{k:4s} {rng[k][0]:6.2f}-{rng[k][1]:6.2f}  {vals[k]:6.1f} LUFS  差 {vals[k] - med:+.1f}")
print("中位數", round(med, 1), "最大差", round(max(abs(v - med) for v in vals.values()), 1))
json.dump({k: round(med - v, 1) for k, v in vals.items()}, open(sys.argv[3], "w"))
