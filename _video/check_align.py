# -*- coding: utf-8 -*-
"""字幕 / 分屏对齐检查：每屏中点处的字幕应该是同一序号"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))

PROJ = os.environ.get("VP", "drone")
P = __import__("project_" + PROJ)
TL = json.load(open(os.path.join(os.path.dirname(__file__), f"timeline_{PROJ}.json"), encoding="utf-8"))

# 复刻 vrender.load_timeline 的字幕逻辑
s1, s2, s3 = TL["s1"], TL["s2"], TL["s3"]
T1 = s2["start"] - 0.35
T2 = s3["start"] - 0.35
subs = []
span = s2["dur"] / float(len(P.DEMO_SUBS))
for i, txt in enumerate(P.DEMO_SUBS):
    subs.append((s2["start"] + i * span - 0.30 if i else T1 + 0.1,
                 s2["start"] + (i + 1) * span + 0.12, txt))

n = len(P.SCREENS)
lines = [f"project={PROJ} screens={n} subs={len(P.DEMO_SUBS)} span={span:.2f}s"]
bad = 0
for k in range(n):
    t = s2["start"] - 0.30 + (k + 0.5) * span
    hit = None
    for i, (a, b, txt) in enumerate(subs):
        if a <= t < b:
            hit = i          # 取最后一条 = 新版 draw_subtitles 的行为
    ok = "" if hit == k else "  <== MISMATCH"
    if hit != k:
        bad += 1
    lines.append(f"  屏{k+1:02d} @{t:5.1f}s 字幕#{(-1 if hit is None else hit+1)} {ok}")
lines.append(f"misaligned={bad}")
open(os.path.join(os.path.dirname(__file__), f"align_{PROJ}.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("ok")
