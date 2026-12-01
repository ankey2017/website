# -*- coding: utf-8 -*-
"""把 manual.tpl.html 渲染成可转换的 HTML：
   - {{FIG:name|caption}}  -> 图片段 + 图注段
   - {{TOC}}               -> 目录（可带页码，来自 page_map.json）
   - --embed               -> 图片改为 base64 内联（转换器只能读 data URI）
"""
import argparse
import base64
import json
import os
import re

ROOT = r"E:\vscode\zhouji\webHome\output\estatePilot-manual"
TPL = os.path.join(ROOT, "working", "manual.tpl.html")
IMG_DIR = os.path.join(ROOT, "stage2", "images")
PAGE_MAP = os.path.join(ROOT, "working", "page_map.json")

IMG_W = "548"      # px，约 14.5cm，贴合 15.6cm 版心并给图注留余量

HEADINGS = [
    (1, "sec-1", "一、这本手册怎么用"),
    (1, "sec-2", "二、上手前先弄清三件事"),
    (1, "sec-3", "三、日常操作：按任务走"),
    (2, "t1", "任务 1：登录与切换账号"),
    (2, "t2", "任务 2：查看首页看板，判断今天该干什么"),
    (2, "t3", "任务 3：新交付的楼栋，把房屋档案建起来"),
    (2, "t4", "任务 4：业主入住，把业主绑定到房屋"),
    (2, "t5", "任务 5：收一户的物业费并打印收据"),
    (2, "t6", "任务 6：月初批量生成本月应收"),
    (2, "t7", "任务 7：找出欠费户，登记一次催缴"),
    (2, "t8", "任务 8：业主来电报修，登记一张工单"),
    (2, "t9", "任务 9：派单给师傅，以及师傅完工回填"),
    (2, "t10", "任务 10：新增车位"),
    (2, "t11", "任务 11：登记车辆并绑定车位"),
    (2, "t12", "任务 12：查到期的停车费并通知续费"),
    (2, "t13", "任务 13：有人来访，登记进与出"),
    (2, "t14", "任务 14：发布停水停电公告"),
    (2, "t15", "任务 15：记一笔非物业费的收入或支出"),
    (2, "t16", "任务 16：月底导出收缴率报表"),
    (2, "t17", "任务 17：给新同事开账号、配权限"),
    (2, "t18", "任务 18：修改小区名称、收据抬头、催缴天数"),
    (2, "t19", "任务 19：查操作日志，弄清数据是谁改的"),
    (2, "t20", "任务 20：换电脑 / 备份数据"),
    (1, "sec-4", "四、常见报错与处理"),
    (1, "sec-5", "五、附录：新手第一周建议怎么做"),
]


def build_toc(page_map):
    out = []
    out.append('<nav class="doc-toc" aria-label="文档目录">')
    out.append('<p class="toc-title" style="text-align:left;font-family:var(--ff-head);font-size:var(--fs-h2);font-weight:700;color:var(--color-primary);margin-top:0pt;margin-bottom:9pt;">目　录</p>')
    out.append('<ol class="toc-list" style="list-style:none;list-style-type:none;margin-top:0pt;margin-bottom:0pt;">')
    for lvl, hid, text in HEADINGS:
        pg = page_map.get(hid, "")
        pg_attr = ' data-page="%s"' % pg if pg else ""
        if lvl == 1:
            out.append('<li style="font-size:10.5pt;color:var(--color-text);margin-top:5pt;margin-bottom:1pt;text-align:left;"><a href="#%s">%s</a>%s</li>'
                       % (hid, text, (" ... %s" % pg) if pg else ""))
        else:
            out.append('<li style="font-size:9.5pt;color:var(--color-muted);margin-top:0pt;margin-bottom:1pt;text-align:left;"><a href="#%s">%s</a>%s</li>'
                       % (hid, text, (" ... %s" % pg) if pg else ""))
    out.append('</ol>')
    out.append('</nav>')
    return "\n".join(out)


def build_toc(page_map):
    """两列目录表：章节 / 页码。用表格而非 nav，保证字号与行距可控。"""
    rows = []
    i, n = 0, len(HEADINGS)
    while i < n:
        lvl, hid, text = HEADINGS[i]
        pg = page_map.get(hid, "")
        if lvl == 1:
            rows.append(
                '<tr>'
                '<td style="border:none;border-bottom:1px solid #e5e7eb;'
                'font-family:var(--ff-head);font-size:10.5pt;font-weight:700;color:var(--color-primary);'
                'text-align:left;padding:6pt 0pt 2pt 0pt;">%s</td>'
                '<td style="border:none;border-bottom:1px solid #e5e7eb;'
                'font-family:var(--ff-body);font-size:9.5pt;color:var(--color-muted);'
                'text-align:right;padding:6pt 0pt 2pt 0pt;width:12%%;">%s</td>'
                '</tr>' % (text, pg)
            )
        else:
            rows.append(
                '<tr>'
                '<td style="border:none;'
                'font-family:var(--ff-body);font-size:9.5pt;color:var(--color-text);'
                'text-align:left;padding:1pt 0pt 1pt 0pt;">&nbsp;&nbsp;&nbsp;&nbsp;%s</td>'
                '<td style="border:none;'
                'font-family:var(--ff-body);font-size:9.5pt;color:var(--color-muted);'
                'text-align:right;padding:1pt 0pt 1pt 0pt;">%s</td>'
                '</tr>' % (text, pg)
            )
        i += 1

    return (
        '<p style="text-align:left;font-family:var(--ff-head);font-size:16pt;font-weight:700;'
        'color:var(--color-primary);margin-top:0pt;margin-bottom:12pt;">目　录</p>\n'
        '<table style="border-collapse:collapse;width:100%;">'
        '<tbody>' + "\n".join(rows) + '</tbody></table>'
    )


def data_uri(name):
    path = os.path.join(IMG_DIR, name)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    ext = os.path.splitext(name)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    return "data:%s;base64,%s" % (mime, b64)


def fig_html(name, cap, embed):
    src = "images/" + name
    if embed:
        src = data_uri(name)
    return (
        '<p style="text-align:center;margin-top:8pt;margin-bottom:0pt;">'
        '<img src="%s" width="%s" alt="%s" style="display: block; margin-left: auto; margin-right: auto;"></p>\n'
        '<p style="text-align:center;font-size:9pt;color:#6b7280;margin-top:2pt;margin-bottom:10pt;">%s</p>'
        % (src, IMG_W, cap, cap)
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--embed", action="store_true")
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()

    html = open(TPL, encoding="utf-8").read()

    page_map = {}
    if os.path.exists(PAGE_MAP):
        page_map = json.load(open(PAGE_MAP, encoding="utf-8"))
        print("page_map loaded:", len(page_map), "entries")

    html = html.replace("{{TOC}}", build_toc(page_map))

    def repl(m):
        spec = m.group(1)
        name, _, cap = spec.partition("|")
        return fig_html(name.strip(), cap.strip(), args.embed)

    html, n = re.subn(r"\{\{FIG:([^}]+)\}\}", repl, html)
    print("figures:", n)

    # 封面等处的 <img src="images/xxx"> 也要内联，否则转换器读不到
    def inline(m):
        name = m.group(1)
        if not args.embed:
            return m.group(0)
        return 'src="%s"' % data_uri(name)

    html, k = re.subn(r'src="images/([^"]+)"', inline, html)
    print("inlined imgs:", k)

    left = re.findall(r"\{\{[^}]+\}\}", html)
    if left:
        print("WARNING unresolved:", left[:5])

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    print("written", args.out, round(os.path.getsize(args.out) / 1024 / 1024, 2), "MB")


if __name__ == "__main__":
    main()
