# -*- coding: utf-8 -*-
"""把 page_report_simple.txt 转成 page_map_simple.json（id -> 显示页码）"""
import json
import os

ROOT = r"E:\vscode\zhouji\webHome\output\estatePilot-manual"
REPORT = os.path.join(ROOT, "working", "page_report_simple.txt")
OUT = os.path.join(ROOT, "working", "page_map_simple.json")

KEY2ID = {
    "一、三分钟上手": "sec-1",
    "（一）装好并激活": "s11",
    "（二）每天上班先看首页": "s12",
    "二、十个常用操作": "sec-2",
    "操作 1": "t1",
    "操作 2": "t2",
    "操作 3": "t3",
    "操作 4": "t4",
    "操作 5": "t5",
    "操作 6": "t6",
    "操作 7": "t7",
    "操作 8": "t8",
    "操作 9": "t9",
    "操作 10": "t10",
    "三、常见问题": "sec-3",
    "四、权限、数据与联系": "sec-4",
}

# 长键优先匹配，避免「操作 1」吃掉「操作 10」
ORDER = sorted(KEY2ID.keys(), key=len, reverse=True)

best = {}
total = None
with open(REPORT, encoding="utf-8-sig") as f:
    for line in f:
        line = line.rstrip("\n")
        if line.startswith("TOTAL="):
            total = int(line.split("=")[1])
            continue
        if "\t" not in line:
            continue
        pg_s, text = line.split("\t", 1)
        pg = int(pg_s)
        for key in ORDER:
            if text.startswith(key):
                hid = KEY2ID[key]
                if hid not in best or pg > best[hid]:
                    best[hid] = pg
                break

page_map = {k: v - 1 for k, v in best.items()}
missing = [v for v in KEY2ID.values() if v not in page_map]
print("total pages:", total, "| mapped:", len(page_map), "| missing:", missing)
for hid in ["sec-1", "sec-2", "t1", "t10", "sec-4"]:
    print(" ", hid, "->", page_map.get(hid))

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(page_map, f, ensure_ascii=False, indent=1)
print("written", OUT)
