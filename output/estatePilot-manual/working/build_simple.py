# -*- coding: utf-8 -*-
"""简版手册构建：复用 build_html.py 的图片内联与 fig 逻辑，但用简版模板与目录。"""
import argparse
import json
import os
import re

from build_html import data_uri

ROOT = r"E:\vscode\zhouji\webHome\output\estatePilot-manual"
TPL = os.path.join(ROOT, "working", "manual_simple.tpl.html")
PAGE_MAP = os.path.join(ROOT, "working", "page_map_simple.json")

IMG_W = "450"
CENTER = "display: block; margin-left: auto; margin-right: auto;"

TOC = [
    (1, "sec-1", "一、三分钟上手"),
    (2, "s11", "（一）装好并激活"),
    (2, "s12", "（二）每天上班先看首页"),
    (1, "sec-2", "二、十个常用操作"),
    (2, "t1", "操作 1　建房屋档案"),
    (2, "t2", "操作 2　业主入住，绑到房屋"),
    (2, "t3", "操作 3　月初生成当月应收"),
    (2, "t4", "操作 4　收一户的物业费并打收据"),
    (2, "t5", "操作 5　催欠费，留一条记录"),
    (2, "t6", "操作 6　登记一张报修单"),
    (2, "t7", "操作 7　派单给师傅，师傅完工回填"),
    (2, "t8", "操作 8　停车：车位、车辆、到期"),
    (2, "t9", "操作 9　访客登记进与出"),
    (2, "t10", "操作 10　月底出收缴率报表"),
    (1, "sec-3", "三、常见问题"),
    (1, "sec-4", "四、权限、数据与联系"),
]


def build_toc(page_map):
    rows = []
    for lvl, hid, text in TOC:
        pg = page_map.get(hid, "")
        if lvl == 1:
            rows.append(
                f'<tr>'
                f'<td style="border:none;border-bottom:1px solid #e5e7eb;'
                f'font-family:var(--ff-head);font-size:10.5pt;font-weight:700;color:var(--color-primary);'
                f'text-align:left;padding:6pt 0pt 2pt 0pt;">{text}</td>'
                f'<td style="border:none;border-bottom:1px solid #e5e7eb;'
                f'font-family:var(--ff-body);font-size:9.5pt;color:var(--color-muted);'
                f'text-align:right;padding:6pt 0pt 2pt 0pt;width:12%;">{pg}</td>'
                f'</tr>'
            )
        else:
            rows.append(
                f'<tr>'
                f'<td style="border:none;'
                f'font-family:var(--ff-body);font-size:9.5pt;color:var(--color-text);'
                f'text-align:left;padding:1pt 0pt 1pt 0pt;">&nbsp;&nbsp;&nbsp;&nbsp;{text}</td>'
                f'<td style="border:none;'
                f'font-family:var(--ff-body);font-size:9.5pt;color:var(--color-muted);'
                f'text-align:right;padding:1pt 0pt 1pt 0pt;">{pg}</td>'
                f'</tr>'
            )
    head = (
        '<p style="text-align:left;font-family:var(--ff-head);font-size:15pt;font-weight:700;'
        'color:var(--color-primary);margin-top:0pt;margin-bottom:10pt;">目　录</p>'
    )
    return head + '<table style="border-collapse:collapse;width:100%;"><tbody>' + "".join(rows) + '</tbody></table>'


def fig_html(name, cap):
    src = data_uri(name)
    return (
        f'<p style="text-align:center;margin-top:6pt;margin-bottom:0pt;">'
        f'<img src="{src}" width="{IMG_W}" alt="{cap}" style="{CENTER}"></p>'
        f'<p style="text-align:center;font-size:8.5pt;color:#6b7280;margin-top:1pt;margin-bottom:8pt;">{cap}</p>'
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()

    html = open(TPL, encoding="utf-8").read()

    page_map = {}
    if os.path.exists(PAGE_MAP):
        page_map = json.load(open(PAGE_MAP, encoding="utf-8"))
        print("page_map:", len(page_map), "entries")

    html = html.replace("{{TOC}}", build_toc(page_map))

    def repl(m):
        name, _, cap = m.group(1).partition("|")
        return fig_html(name.strip(), cap.strip())

    html, n = re.subn(r"\{\{FIG:([^}]+)\}\}", repl, html)
    print("figures:", n)

    html, k = re.subn(r'src="images/([^"]+)"', lambda m: f'src="{data_uri(m.group(1))}"', html)
    print("inlined logo:", k)

    left = re.findall(r"\{\{[^}]+\}\}", html)
    if left:
        print("WARNING unresolved:", left[:3])

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    print("written", args.out, round(os.path.getsize(args.out) / 1024 / 1024, 2), "MB")


if __name__ == "__main__":
    main()
