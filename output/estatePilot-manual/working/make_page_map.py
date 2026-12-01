# -*- coding: utf-8 -*-
"""把 page_report.txt（Word 读出的 物理页码 + 标题）转成 page_map.json（id -> 显示页码）"""
import json
import os
import re

ROOT = r"E:\vscode\zhouji\webHome\output\estatePilot-manual"
REPORT = os.path.join(ROOT, "working", "page_report.txt")
OUT = os.path.join(ROOT, "working", "page_map.json")

KEY2ID = {
    "一、这本手册怎么用": "sec-1",
    "二、上手前先弄清三件事": "sec-2",
    "三、日常操作：按任务走": "sec-3",
    "四、常见报错与处理": "sec-4",
    "五、附录：新手第一周建议怎么做": "sec-5",
}
for i in range(1, 21):
    KEY2ID["任务 %d：" % i] = "t%d" % i

TOTAL = None
best = {}

with open(REPORT, encoding="utf-8-sig") as f:
    for line in f:
        line = line.rstrip("\n")
        if line.startswith("TOTAL="):
            TOTAL = int(line.split("=")[1])
            continue
        if "\t" not in line:
            continue
        pg_s, text = line.split("\t", 1)
        pg = int(pg_s)
        for key, hid in KEY2ID.items():
            if text.startswith(key) or text == key:
                # 目录页也会出现同名条目，取最大页码即正文位置
                if hid not in best or pg > best[hid]:
                    best[hid] = pg
                break

if TOTAL is None:
    raise SystemExit("no TOTAL line")

# 封面物理第 1 页，目录节从 1 重起编号 -> 显示页码 = 物理页码 - 1
page_map = {k: v - 1 for k, v in best.items()}

missing = [v for v in KEY2ID.values() if v not in page_map]
print("total physical pages:", TOTAL)
print("mapped:", len(page_map), "missing:", missing)
for hid in ["sec-1", "sec-3", "t1", "t20", "sec-5"]:
    print(" ", hid, "->", page_map.get(hid))

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(page_map, f, ensure_ascii=False, indent=1)
print("written", OUT)
