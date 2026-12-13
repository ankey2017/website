# -*- coding: utf-8 -*-
"""物管通竖屏宣传片：逐帧渲染并管道给 ffmpeg（片长/分镜由 timeline.json 决定）"""
import os, sys, json, math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from vdraw import *  # noqa
import vdraw as V

ROOT = r"E:\vscode\zhouji\webHome"
VID = os.path.join(ROOT, "_video")
ASSET = os.path.join(ROOT, "assets", "img")

PROJ = os.environ.get("VP", "estate").strip() or "estate"
P = __import__("project_" + PROJ)

SHOT_DIR = os.path.join(ASSET, P.SLUG_DIR)
TIMELINE = os.path.join(VID, f"timeline_{PROJ}.json")
MASTER = os.path.join(VID, f"master_{PROJ}.wav")
OUTNAME = f"promo_{PROJ}.mp4"

T1 = T2 = T3 = T4 = 0.0
T5 = None          # 可选的「追加提示段」起点（项目定义 EXTRA 时才有）
DUR = 45.0
TL = None
SUBS = []
BG = None
BASE = None
SHOT_IMGS = {}
BROLL = []
LOGO = None
PREVIEW = "--preview" in sys.argv

SCREENS = P.SCREENS
DEMO_SUBS = P.DEMO_SUBS
KEYWORDS = P.KEYWORDS
TAGS = P.TAGS
OFFICIAL = P.OFFICIAL
PHONE = "18929748802"


# ---------------- 初始化 ----------------
def load_timeline():
    global TL, T1, T2, T3, T4, T5, DUR, SUBS
    with open(TIMELINE, encoding="utf-8") as f:
        TL = json.load(f)
    T1 = TL["s2"]["start"] - 0.35
    T2 = TL["s3"]["start"] - 0.35
    T3 = TL["s4"]["start"] - 0.35
    T5 = (TL["s5"]["start"] - 0.35) if "s5" in TL else None
    T4 = TL["total"]
    DUR = T4

    s1, s2, s3 = TL["s1"], TL["s2"], TL["s3"]
    subs = []
    for i, (f0, f1, txt) in enumerate(P.S1_SUBS):
        a = s1["start"] - 0.05 if i == 0 else s1["start"] + s1["dur"] * f0
        b = T1 if i == len(P.S1_SUBS) - 1 else s1["start"] + s1["dur"] * f1
        subs.append((a, b, txt))
    span = s2["dur"] / float(len(DEMO_SUBS))
    for i, txt in enumerate(DEMO_SUBS):
        subs.append((s2["start"] + i * span - 0.30 if i else T1 + 0.1,
                     s2["start"] + (i + 1) * span + 0.12, txt))
    d3 = s3["dur"]
    n3 = len(P.S3_SUBS)
    for i, (f0, f1, txt) in enumerate(P.S3_SUBS):
        a = T2 + 0.15 if i == 0 else s3["start"] + d3 * f0
        b = T3 - 0.1 if i == n3 - 1 else s3["start"] + d3 * f1
        subs.append((a, b, txt))
    # 追加提示段（网络版 / 手机 APP）自己一条字幕
    if "s5" in TL and hasattr(P, "EXTRA"):
        s5 = TL["s5"]
        a = s5["start"] - 0.10
        b = T3 + 0.30
        subs.append((a, b, P.EXTRA["sub"]))
    SUBS = subs


def build_desk(w=1400, h=2400):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp_color((46, 40, 34), (22, 20, 18), y / h))
    rng = random.Random(5)
    for _ in range(300):
        x, y = rng.randint(0, w), rng.randint(0, h)
        ln = rng.randint(60, 320)
        d.line([(x, y), (x + ln, y + rng.randint(-3, 3))], fill=(255, 240, 220, rng.randint(4, 12)))
    return im


def build_broll():
    if P.BROLL == "estate":
        return build_broll_estate()
    if P.BROLL == "crm":
        return build_broll_crm()
    if P.BROLL == "asset":
        return build_broll_asset()
    if P.BROLL == "live":
        return build_broll_live()
    if P.BROLL == "stock":
        return build_broll_stock()
    if P.BROLL == "code":
        return build_broll_code()
    if P.BROLL == "drone":
        return build_broll_drone()
    if P.BROLL == "kindy":
        return build_broll_kindy()
    if P.BROLL == "aqua":
        return build_broll_aqua()
    if P.BROLL == "deliver":
        return build_broll_deliver()
    if P.BROLL == "care":
        return build_broll_care()
    return build_broll_ad()


def build_broll_estate():
    W2, H2 = 1400, 2400
    shots = []

    a = build_desk(W2, H2)
    led1 = make_ledger(1, 860, 1180).rotate(6, expand=True, resample=Image.Resampling.BICUBIC)
    led2 = make_ledger(4, 860, 1180).rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(led1, 0.4), (150, 600))
    a.alpha_composite(dof(led2, 0.6), (500, 880))
    ex = make_excel(2, 980, 700)
    a.alpha_composite(dof(ex[0], 0.5), (210, 1480))
    a.alpha_composite(ex[1], (880, 1700))
    nb = make_notebook(3, 400, 540, "报修记录本", (150, 60, 50)).rotate(-14, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nb, 0.5), (30, 260))
    a.alpha_composite(make_sticky(["月底对账", "差 3 户"], 260, 240, seed=11), (960, 720))
    shots.append(a)

    b = build_desk(W2, H2)
    ex2 = make_excel(6, 1150, 820)[0].rotate(-3, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ex2, 0.2), (100, 660))
    led3 = make_ledger(8, 900, 1250).rotate(13, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(led3, 1.4), (660, 120))
    b.alpha_composite(make_sticky(["改一处", "漏三处"], 300, 260, seed=13), (820, 1560))
    shots.append(b)

    c = build_desk(W2, H2)
    specs = [("报修登记本", (152, 62, 52), -9, 200), ("停车记录本", (36, 82, 132), 5, 470),
             ("访客登记本", (58, 110, 92), -4, 700)]
    for i, (lb, col, ang, y) in enumerate(specs):
        nb = make_notebook(20 + i, 420, 580, lb, col).rotate(ang, expand=True, resample=Image.Resampling.BICUBIC)
        c.alpha_composite(dof(nb, 0.35), (150 + i * 300, y))
    ex3 = make_excel(9, 1020, 720)[0].rotate(4, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(ex3, 0.8), (300, 1400))
    c.alpha_composite(make_sticky(["四个口径", "对不上"], 300, 260, seed=17), (800, 500))
    shots.append(c)
    return shots


def build_broll_crm():
    """汽车门店三组画面：客户登记本 / 客户在销售手机里 / Excel 跟进表"""
    W2, H2 = 1400, 2400
    shots = []

    # A：前台登记本 + 名片
    a = build_desk(W2, H2)
    nb1 = make_notebook(31, 460, 620, "客户登记本", (120, 52, 48)).rotate(-11, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nb1, 0.5), (90, 520))
    for i, off in enumerate([(0, 0), (26, 18), (52, 36)]):
        a.alpha_composite(dof(make_namecard(seed=40 + i), 0.4), (620 + off[0], 1500 + off[1]))
    a.alpha_composite(make_sticky(["电话没存？", "又跑了 3 个"], 300, 260, seed=23), (900, 520))
    exA = make_excel(33, 1000, 720)[0].rotate(7, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(exA, 0.9), (560, 980))
    shots.append(a)

    # B：客户都在销售手机里
    b = build_desk(W2, H2)
    ph = make_phone(seed=51).rotate(-4, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ph, 0.25), (330, 460))
    nb2 = make_notebook(37, 420, 560, "意向客户", (60, 78, 120)).rotate(12, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 1.2), (30, 1450))
    b.alpha_composite(make_sticky(["聊完就忘", "下次没约"], 290, 250, seed=29), (900, 1560))
    shots.append(b)

    # C：Excel 跟进表，红圈一片
    c = build_desk(W2, H2)
    exC = make_follow_excel(seed=61, w=1180, h=860).rotate(-3, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(exC, 0.2), (90, 620))
    nb3 = make_notebook(41, 400, 540, "回访提醒", (46, 100, 92)).rotate(-13, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(nb3, 1.4), (860, 140))
    c.alpha_composite(make_sticky(["谁跟到哪了？"], 300, 240, seed=31), (200, 1560))
    shots.append(c)
    return shots


def build_broll_ad():
    """广告工程三组画面：报价单与料单 / 欠款记在微信里 / 料价表对不上"""
    W2, H2 = 1400, 2400
    shots = []

    # A：报价单 + 料单 + 计算器
    a = build_desk(W2, H2)
    q1 = make_quote_sheet(71, 940, 1240).rotate(-5, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(q1, 0.35), (110, 420))
    q2 = make_quote_sheet(76, 900, 1180, "门头工程报价单").rotate(9, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(q2, 0.9), (520, 1320))
    a.alpha_composite(make_sticky(["这单到底", "赚多少？"], 300, 260, seed=77), (830, 520))
    nb = make_notebook(79, 380, 500, "外协付款", (120, 70, 40)).rotate(-13, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nb, 0.7), (20, 1700))
    shots.append(a)

    # B：欠款记在微信里
    b = build_desk(W2, H2)
    ph = make_phone(81, title="王总 · 门头工程", msgs=[
        ("left", "这批门头先做，尾款\n下个月初给你"),
        ("right", "好的王总，那我先备料"),
        ("left", "对了上次那个字\n是不是算贵了？"),
        ("right", "我查一下……料价还得问一下"),
        ("left", "你查清楚发我，我这边\n也要对账"),
    ]).rotate(4, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ph, 0.25), (380, 420))
    nb2 = make_notebook(83, 400, 520, "欠款记录", (46, 80, 120)).rotate(-11, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 1.2), (30, 1560))
    b.alpha_composite(make_sticky(["欠多少", "谁记得住"], 290, 250, seed=85), (930, 1500))
    shots.append(b)

    # C：料价表，一堆问号
    c = build_desk(W2, H2)
    mt = make_material_sheet(73, 1080, 810).rotate(-3, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(mt, 0.2), (150, 700))
    q3 = make_quote_sheet(87, 820, 1080, "用料清单").rotate(13, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(q3, 1.5), (740, 120))
    c.alpha_composite(make_sticky(["料价三个版本", "用哪个？"], 320, 250, seed=89), (170, 1640))
    shots.append(c)
    return shots


def build_broll_asset():
    """固定资产三组画面：手写台账 / Excel 多版本 / 找不到的设备和条码"""
    W2, H2 = 1400, 2400
    shots = []

    # A：手写台账 + 领用条子
    a = build_desk(W2, H2)
    led = make_asset_ledger(111, 920, 1180).rotate(-6, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(led, 0.35), (130, 500))
    nb = make_notebook(115, 400, 520, "领用登记", (52, 84, 128)).rotate(11, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nb, 0.9), (620, 1420))
    a.alpha_composite(make_sticky(["这条子是谁写的？"], 320, 230, seed=117), (860, 470))
    shots.append(a)

    # B：Excel 好多个版本
    b = build_desk(W2, H2)
    ex = make_order_excel(119, 1120, 760).rotate(4, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ex, 0.25), (120, 620))
    nb2 = make_notebook(121, 400, 520, "盘点草稿", (120, 78, 46)).rotate(-12, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 1.3), (760, 1500))
    b.alpha_composite(make_sticky(["台账 3 个版本", "哪个是准的？"], 320, 250, seed=123), (700, 320))
    shots.append(b)

    # C：条码标签 + 对不上的设备
    c = build_desk(W2, H2)
    bc = make_barcode_sheet(113, 960, 610).rotate(-8, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(bc, 0.3), (110, 520))
    led2 = make_asset_ledger(127, 900, 1160).rotate(9, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(led2, 1.1), (430, 1180))
    c.alpha_composite(make_sticky(["这台在谁手上"], 300, 240, seed=129), (830, 1290))
    shots.append(c)
    return shots


def build_broll_live():
    """直播带货三组画面：手写发货单 / Excel 台账 / 微信对单与样品条子"""
    W2, H2 = 1400, 2400
    shots = []

    # A：手写发货单 + 手机后台
    a = build_desk(W2, H2)
    sn = make_shipping_note(133, 780, 1000).rotate(-7, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(sn, 0.35), (120, 480))
    ph = make_phone(135, title="小张 · 要货", msgs=[
        ("left", "那件毛毯还有吗？\n直播间说有的"),
        ("right", "我看一下库存哈"),
        ("left", "顺便问下佣金\n怎么算的？"),
        ("right", "我翻下本子……"),
        ("left", "算好了发我"),
    ]).rotate(5, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(ph, 0.8), (640, 1420))
    a.alpha_composite(make_sticky(["到底还剩几件？"], 320, 230, seed=137), (860, 500))
    shots.append(a)

    # B：Excel 台账，一堆 #REF!
    b = build_desk(W2, H2)
    ex = make_live_excel(131, 1160, 820).rotate(-3, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ex, 0.2), (90, 640))
    nb = make_notebook(139, 400, 540, "样品领用", (58, 92, 132)).rotate(12, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb, 1.3), (740, 1460))
    b.alpha_composite(make_sticky(["库存手改", "改错了"], 300, 250, seed=141), (700, 320))
    shots.append(b)

    # C：一桌子的样品 + 条子 + 计算器
    c = build_desk(W2, H2)
    nb2 = make_notebook(143, 440, 580, "样品借出", (120, 70, 46)).rotate(-11, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(nb2, 0.4), (100, 520))
    sn2 = make_shipping_note(145, 720, 940, "退换货记录").rotate(8, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(sn2, 0.9), (560, 900))
    c.alpha_composite(make_sticky(["佣金拿计算器", "算三遍"], 320, 250, seed=147), (820, 460))
    ex2 = make_live_excel(149, 1100, 780).rotate(5, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(ex2, 1.5), (280, 1520))
    shots.append(c)
    return shots


def build_broll_stock():
    """仓库三组画面：手写进货本 / Excel 库存表 / 出货单与客户问货"""
    W2, H2 = 1400, 2400
    shots = []

    # A：手写进货本 + 出货单
    a = build_desk(W2, H2)
    nb = make_notebook(151, 440, 580, "进货登记", (52, 84, 128)).rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nb, 0.35), (110, 480))
    sn = make_shipping_note(153, 760, 980, "出货单").rotate(8, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(sn, 0.85), (560, 1360))
    a.alpha_composite(make_sticky(["还剩几箱？"], 310, 240, seed=155), (860, 500))
    shots.append(a)

    # B：Excel 库存表，一堆 #REF!
    b = build_desk(W2, H2)
    ex = make_stock_excel(157, 1140, 790).rotate(-3, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ex, 0.2), (90, 620))
    nb2 = make_notebook(159, 400, 520, "盘点草稿", (120, 78, 46)).rotate(12, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 1.3), (740, 1480))
    b.alpha_composite(make_sticky(["改错一格", "整表全乱"], 300, 250, seed=161), (700, 320))
    shots.append(b)

    # C：客户在微信里问货
    c = build_desk(W2, H2)
    ph = make_phone(163, title="老陈 · 五金", msgs=[
        ("left", "5 号纸箱还有多少？\n我要 200 个"),
        ("right", "我看下表……"),
        ("left", "上次说还有 800 的"),
        ("right", "那是上个月的数了"),
        ("left", "那你查清楚回我"),
    ]).rotate(-5, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(ph, 0.3), (330, 460))
    sn2 = make_shipping_note(165, 720, 940, "送货单").rotate(9, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(sn2, 1.1), (560, 1400))
    c.alpha_composite(make_sticky(["到底有没有货"], 310, 240, seed=167), (830, 1520))
    shots.append(c)
    return shots


def build_broll_code():
    """打标签三组画面：手写价签 / 在线生成器带水印 / 打印歪掉的标签纸"""
    W2, H2 = 1400, 2400
    shots = []

    # A：手写价签摊一桌 + 剪刀
    a = build_desk(W2, H2)
    tags = make_price_tags(177, 860, 1020).rotate(-5, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(tags, 0.35), (130, 480))
    nb = make_notebook(181, 400, 520, "价签登记", (120, 78, 46)).rotate(11, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nb, 1.0), (620, 1440))
    a.alpha_composite(make_sticky(["又得重写一遍"], 310, 240, seed=183), (850, 500))
    shots.append(a)

    # B：在线生成器，广告 + 水印 + 充值弹窗
    b = build_desk(W2, H2)
    site = make_qr_site(173, 1020, 790).rotate(-2, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(site, 0.18), (140, 560))
    ph = make_phone(185, title="二维码生成", msgs=[
        ("left", "这图有水印啊，不能印"),
        ("right", "我再换一个网站试试"),
        ("left", "这个也要会员"),
        ("right", "那就手写吧……"),
    ]).rotate(7, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ph, 1.1), (620, 1400))
    b.alpha_composite(make_sticky(["导出来全带水印"], 320, 230, seed=187), (700, 330))
    shots.append(b)

    # C：打印出来的标签纸，歪的、糊的
    c = build_desk(W2, H2)
    sheet = make_label_sheet(179, 920, 1140).rotate(-6, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(sheet, 0.28), (110, 520))
    tags2 = make_price_tags(189, 700, 860, n=4).rotate(10, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(tags2, 1.0), (650, 1380))
    c.alpha_composite(make_sticky(["打印歪了", "扫码扫不出"], 320, 250, seed=191), (830, 470))
    shots.append(c)
    return shots


def build_broll_drone():
    """无人机租赁三组画面：纸质合同 / Excel 排期撞车 / 电池与验机单
    安全区：裁切窗口 x∈[160,1240]、y∈[210,2130]，标签条在 y≈300，道具从 y≥400 开始摆"""
    W2, H2 = 1400, 2400
    shots = []

    # A：纸质合同 + 手写登记本 + 便签
    a = build_desk(W2, H2)
    ct = make_contract(203, 760, 1040).rotate(-6, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(ct, 0.35), (200, 430))
    nb = make_notebook(207, 400, 520, "租机登记", (56, 88, 132)).rotate(11, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nb, 0.9), (610, 1490))
    a.alpha_composite(make_sticky(["承租方", "没签字"], 300, 240, seed=211), (850, 470))
    shots.append(a)

    # B：Excel 排期撞车
    b = build_desk(W2, H2)
    ex = make_drone_schedule(201, 980, 740).rotate(-3, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(ex, 0.2), (215, 610))
    nb2 = make_notebook(213, 400, 480, "出库照片?", (120, 78, 46)).rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 1.25), (620, 1600))
    b.alpha_composite(make_sticky(["同一台机", "撞了两单"], 300, 250, seed=215), (880, 1250))
    shots.append(b)

    # C：电池标签 + 验机记录单
    c = build_desk(W2, H2)
    bt = make_battery_tags(205, 780, 620).rotate(-7, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(bt, 0.3), (220, 430))
    ct2 = make_contract(217, 680, 920, "验机记录单").rotate(9, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(ct2, 1.0), (250, 1030))
    c.alpha_composite(make_sticky(["少了 2 支桨", "谁认？"], 300, 240, seed=219), (860, 1100))
    shots.append(c)
    return shots


def build_broll_kindy():
    """幼儿园三组画面（与仓管通同款：桌面道具，不用真人照片）
    A 手写晨检本  B 收费 Excel  C 代接登记条子"""
    W2, H2 = 1400, 2400
    shots = []

    # A：手写晨检本铺桌 + 便签
    a = build_desk(W2, H2)
    cb = make_check_book(221, 900, 1130).rotate(-8, expand=True, resample=Image.Resampling.BICUBIC)
    s1 = 900 / float(cb.width)
    cb = cb.resize((int(cb.width * s1), int(cb.height * s1)), Image.Resampling.LANCZOS)
    a.alpha_composite(dof(cb, 0.22), (150, 560))
    nbx = make_notebook(233, 380, 500, "缺勤登记", (58, 96, 132)).rotate(10, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nbx, 0.85), (95, 1660))
    a.alpha_composite(make_sticky(["手写登记", "翻不到"], 300, 240, seed=225), (830, 380))
    shots.append(a)

    # B：收费 Excel 满屏 #REF!
    b = build_desk(W2, H2)
    ex = make_fee_excel_kindy(223, 1100, 760).rotate(-2, expand=True, resample=Image.Resampling.BICUBIC)
    s2 = 1010 / float(ex.width)
    ex = ex.resize((int(ex.width * s2), int(ex.height * s2)), Image.Resampling.LANCZOS)
    b.alpha_composite(dof(ex, 0.14), (200, 620))
    nb2 = make_notebook(235, 420, 560, "缴费收据", (120, 82, 48)).rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 0.55), (680, 1780))
    b.alpha_composite(make_sticky(["公式又错了"], 300, 240, seed=227), (840, 350))
    shots.append(b)

    # C：代接登记条子一叠 + 便签
    c = build_desk(W2, H2)
    sn = make_shipping_note(229, 820, 1020, "代接登记").rotate(-7, expand=True, resample=Image.Resampling.BICUBIC)
    s3 = 900 / float(sn.width)
    sn = sn.resize((int(sn.width * s3), int(sn.height * s3)), Image.Resampling.LANCZOS)
    c.alpha_composite(dof(sn, 0.24), (150, 520))
    nbx3 = make_notebook(239, 380, 500, "接送名单", (56, 92, 128)).rotate(11, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(nbx3, 0.9), (90, 1620))
    c.alpha_composite(make_sticky(["谁接走的？"], 300, 240, seed=231), (850, 1520))
    shots.append(c)
    return shots


def build_broll_aqua():
    """水产养殖三组画面（与仓管通同款：桌面道具）
    A 手写投喂记录本  B 成本总账 Excel  C 巡塘纸质台账（死鱼数说不清）"""
    W2, H2 = 1400, 2400
    shots = []

    # A：手写投喂记录本 + 缺勤?不，是 note 本 + 便签
    a = build_desk(W2, H2)
    fb = make_feed_book(241, 900, 1130).rotate(-7, expand=True, resample=Image.Resampling.BICUBIC)
    s1 = 820 / float(fb.width)
    fb = fb.resize((int(fb.width * s1), int(fb.height * s1)), Image.Resampling.LANCZOS)
    a.alpha_composite(dof(fb, 0.22), (160, 640))
    nbx = make_notebook(245, 340, 450, "巡塘记录", (46, 92, 110)).rotate(10, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nbx, 0.9), (60, 1740))
    # 这一镜不再放便签：顶部标签已写「投喂靠手感，多了浪费少了不长」，重复了
    shots.append(a)

    # B：成本总账 Excel（分不到塘口）
    b = build_desk(W2, H2)
    ex = make_cost_excel_aqua(243, 1120, 1000).rotate(-2, expand=True, resample=Image.Resampling.BICUBIC)
    s2 = 985 / float(ex.width)
    ex = ex.resize((int(ex.width * s2), int(ex.height * s2)), Image.Resampling.LANCZOS)
    b.alpha_composite(dof(ex, 0.14), (205, 660))
    nb2 = make_notebook(249, 420, 560, "饲料领用", (118, 84, 48)).rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 0.55), (55, 1620))
    # 这一镜也不再放便签：顶部标签已写「成本混在一张总账，分不到塘口」
    shots.append(b)

    # C：纸质巡塘台账（死鱼数、水质全靠手写）
    c = build_desk(W2, H2)
    lg = make_pond_log(253, 900, 1160).rotate(-6, expand=True, resample=Image.Resampling.BICUBIC)
    s3 = 840 / float(lg.width)
    lg = lg.resize((int(lg.width * s3), int(lg.height * s3)), Image.Resampling.LANCZOS)
    c.alpha_composite(dof(lg, 0.22), (185, 560))
    nbx3 = make_notebook(255, 380, 500, "用药登记", (96, 76, 120)).rotate(11, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(nbx3, 0.85), (95, 1640))
    c.alpha_composite(make_sticky(["死了多少？", "为什么？"], 320, 300, seed=257, real=True), (830, 1560))
    shots.append(c)
    return shots


def build_broll_deliver():
    """配送三组画面（与仓管通同款：桌面道具）
    A 群里抄的要货表  B 老张排的排车表  C 纸质门店签收单"""
    W2, H2 = 1400, 2400
    shots = []

    # A：门店要货表（红字一列「?」和「漏了？」）
    a = build_desk(W2, H2)
    od = make_order_excel_dp(261, 1120, 1000).rotate(-2, expand=True, resample=Image.Resampling.BICUBIC)
    s1 = 880 / float(od.width)
    od = od.resize((int(od.width * s1), int(od.height * s1)), Image.Resampling.LANCZOS)
    a.alpha_composite(dof(od, 0.14), (265, 830))
    nbx = make_notebook(271, 250, 330, "改单记录", (46, 92, 110)).rotate(10, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nbx, 0.85), (30, 1690))
    shots.append(a)

    # B：排车表（128% / 112% / 104% 超载，26% / 21% 跑空）
    b = build_desk(W2, H2)
    dp = make_dispatch_excel(263, 1120, 980).rotate(-2, expand=True, resample=Image.Resampling.BICUBIC)
    s2 = 960 / float(dp.width)
    dp = dp.resize((int(dp.width * s2), int(dp.height * s2)), Image.Resampling.LANCZOS)
    b.alpha_composite(dof(dp, 0.14), (215, 800))
    nb2 = make_notebook(273, 250, 330, "出车单", (118, 84, 48)).rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nb2, 0.85), (30, 1700))
    shots.append(b)

    # C：纸质门店签收单（实收打问号、涂改、少货）
    c = build_desk(W2, H2)
    sg = make_sign_sheet(265, 900, 1120).rotate(-6, expand=True, resample=Image.Resampling.BICUBIC)
    s3 = 770 / float(sg.width)
    sg = sg.resize((int(sg.width * s3), int(sg.height * s3)), Image.Resampling.LANCZOS)
    c.alpha_composite(dof(sg, 0.22), (200, 730))
    nbx3 = make_notebook(275, 250, 330, "周转箱", (96, 76, 120)).rotate(11, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(nbx3, 0.85), (40, 1720))
    c.alpha_composite(make_sticky(["少的那件", "谁签的？"], 320, 300, seed=277, real=True), (830, 1180))
    shots.append(c)
    return shots


def build_broll_care():
    """养老三组画面（与仓管通同款：桌面道具）
    A 纸质护理执行单  B 纸质事件登记  C 药盒 + 交接本"""
    W2, H2 = 1400, 2400
    shots = []

    # A：护理执行单（勾是下班前统一补的）
    a = build_desk(W2, H2)
    cs = make_care_sheet(281, 940, 1160).rotate(-6, expand=True, resample=Image.Resampling.BICUBIC)
    s1 = 800 / float(cs.width)
    cs = cs.resize((int(cs.width * s1), int(cs.height * s1)), Image.Resampling.LANCZOS)
    a.alpha_composite(dof(cs, 0.20), (200, 700))
    nbx = make_notebook(291, 250, 330, "交接本", (58, 96, 132)).rotate(10, expand=True, resample=Image.Resampling.BICUBIC)
    a.alpha_composite(dof(nbx, 0.85), (55, 1760))
    a.alpha_composite(make_sticky(["谁做的？"], 290, 230, seed=293, real=True), (880, 1420))
    shots.append(a)

    # B：跌倒事件登记（在场人员、告知栏都是问号）
    b = build_desk(W2, H2)
    ifo = make_incident_form(283, 880, 1140).rotate(-5, expand=True, resample=Image.Resampling.BICUBIC)
    s2 = 790 / float(ifo.width)
    ifo = ifo.resize((int(ifo.width * s2), int(ifo.height * s2)), Image.Resampling.LANCZOS)
    b.alpha_composite(dof(ifo, 0.20), (200, 660))
    nbx2 = make_notebook(295, 250, 330, "事件本", (120, 84, 48)).rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)
    b.alpha_composite(dof(nbx2, 0.85), (60, 1660))
    b.alpha_composite(make_sticky(["几点？", "谁在场？"], 320, 300, seed=297, real=True), (830, 1150))
    shots.append(b)

    # C：交接班场景（交接本 + 护理单 + 便签）
    c = build_desk(W2, H2)
    nb3 = make_notebook(299, 420, 560, "药品交接", (96, 76, 120)).rotate(-8, expand=True, resample=Image.Resampling.BICUBIC)
    c.alpha_composite(dof(nb3, 0.30), (560, 560))
    cs2 = make_care_sheet(301, 940, 1160).rotate(7, expand=True, resample=Image.Resampling.BICUBIC)
    s3 = 760 / float(cs2.width)
    cs2 = cs2.resize((int(cs2.width * s3), int(cs2.height * s3)), Image.Resampling.LANCZOS)
    c.alpha_composite(dof(cs2, 0.40), (170, 880))
    c.alpha_composite(make_sticky(["核对没签"], 280, 224, seed=303, real=True), (960, 1120))
    shots.append(c)
    return shots


def init_assets():
    global BG, BASE, BROLL, S3BG
    load_timeline()
    BG = make_background()
    BASE = BG.convert("RGBA")
    BASE.alpha_composite(make_scrim(1380, 1920, 0.74))
    for title, fn, note, tgt in SCREENS:
        SHOT_IMGS[fn] = Image.open(os.path.join(SHOT_DIR, fn)).convert("RGB")
    BROLL = build_broll()

    # 场景三背景：软件界面虚化铺底，避免整段过暗
    src = SHOT_IMGS[SCREENS[0][1]]
    scale = max(W / src.width, H / src.height) * 1.15
    tw, th = int(src.width * scale), int(src.height * scale)
    tex = src.resize((tw, th), Image.Resampling.LANCZOS)
    left = (tw - W) // 2
    top = (th - H) // 2 - 40
    tex = tex.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(16)).convert("RGBA")
    tex.alpha_composite(Image.new("RGBA", (W, H), (10, 27, 50, 208)))
    S3BG = tex


def s3_backdrop(p):
    if S3BG is None:
        return None
    if p >= 0.995:
        return S3BG
    im = S3BG.copy()
    a = im.split()[3].point(lambda v: int(v * clamp(p)))
    im.putalpha(a)
    return im


# ---------------- 顶部 / 字幕 ----------------
def draw_topbar(img, t, label, idx=None, total=None):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 5], fill=(255, 255, 255, 30))
    d.rectangle([0, 0, W * clamp(t / max(0.1, DUR)), 5], fill=BLUE + (240,))
    brand = f"{P.NAME} {P.NAME_EN}"
    lw = text_w(brand, 27, "b") + 54
    pill(img, 56, 86, lw, 54, brand, 27, WHITE, (255, 255, 255, 22))
    if idx is not None:
        draw_text(img, (W - 56, 113), f"{idx:02d} / {total:02d}", 28, MUTED, "b", anchor="rm")
    else:
        draw_text(img, (W - 56, 113), label, 28, MUTED, "b", anchor="rm")


def draw_subtitles(img, t):
    # 相邻字幕的时间区间有小幅重叠（衔接留的余量），取开始时间最晚的那条，
    # 否则上一屏的字幕会拖进下一屏，出现「画面已是第 4 屏、字幕还是第 3 屏」。
    hit = None
    for s, e, txt in SUBS:
        if s <= t < e:
            hit = (s, e, txt)
    if hit is None:
        return
    s, e, txt = hit
    p = clamp((t - s) / 0.24)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_rich(layer, txt, 1650 + int(16 * (1 - ease_out(p))), 45, max_w=950,
              color=WHITE, hl_color=BLUE_L, weight="b", line_gap=1.32,
              shadow=(0, 3, (2, 8, 18, 200)))
    if p < 1:
        a = layer.split()[3].point(lambda v: int(v * ease_out(p)))
        layer.putalpha(a)
    img.alpha_composite(layer)


# ---------------- 场景 1 ----------------
def scene_broll(img, t):
    shots = [(0.0, 2.9, 0), (2.9, 6.1, 1), (6.1, T1 + 0.4, 2)]
    cur = shots[-1]
    for s, e, i in shots:
        if s <= t < e:
            cur = (s, e, i)
    s, e, i = cur
    p = clamp((t - s) / max(0.1, e - s))

    def render(idx, lp):
        src = BROLL[idx]
        z = lerp(1.0, 1.09, ease_in_out(lp))
        cw, ch = W / z, H / z
        cx = src.width / 2 + (idx - 1) * 26 * lp
        cy = src.height / 2 - 30 + (24 if idx % 2 else -24) * lp
        crop = src.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2)))
        return crop.resize((W, H), Image.Resampling.LANCZOS)

    frame = render(i, p)
    if s > 0 and t - s < 0.24:
        prev = [x for x in shots if abs(x[1] - s) < 1e-6][0][2]
        a = ease_in_out((t - s) / 0.24)
        frame = Image.blend(render(prev, 1.0), frame, a)

    frame = frame.convert("RGBA")
    frame.alpha_composite(Image.new("RGBA", (W, H), (4, 10, 20, getattr(P, "OVERLAY", 128))))
    frame.alpha_composite(make_scrim(0, 560, 0.55))
    img.alpha_composite(frame)

    tags = TAGS
    p2 = clamp((t - s) / 0.32)
    if p2 > 0:
        tag = tags[i]
        lw = text_w(tag, 30, "b") + 56
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pill(layer, 56, 300 + int(14 * (1 - ease_out(p2))), lw, 58, tag, 30, WHITE, (26, 64, 132, 205))
        a = layer.split()[3].point(lambda v: int(v * ease_out(p2)))
        layer.putalpha(a)
        img.alpha_composite(layer)

    draw_subtitles(img, t)


# ---------------- 场景 2 ----------------
CARD_X, CARD_Y, CARD_W, CARD_H = 40, 430, 1000, 592


def draw_keywords(img, k, y):
    words = KEYWORDS[k]
    size, h, pad, gap = 30, 62, 46, 14
    widths = [text_w(w, size, "b") + pad for w in words]
    total = sum(widths) + gap * (len(words) - 1)
    x = (W - total) / 2
    for i, w in enumerate(words):
        pill(img, x, y, widths[i], h, w, size, BLUE_L, (46, 123, 255, 26), border=(46, 123, 255, 110))
        x += widths[i] + gap


def screen_frame(fn, zoom, drift):
    src = SHOT_IMGS[fn]
    s = CARD_W / src.width * zoom
    cw, ch = CARD_W / s, CARD_H / s
    cx = src.width / 2 + drift * max(0.0, (src.width - cw) / 2)
    cy = src.height / 2 + drift * 0.3 * max(0.0, (src.height - ch) / 2)
    return src.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize(
        (CARD_W, CARD_H), Image.Resampling.LANCZOS)


def scene_demo(img, t):
    n = len(SCREENS)
    span = TL["s2"]["dur"] / float(n)
    k = int((t - TL["s2"]["start"] + 0.30) / span)
    k = max(0, min(n - 1, k))
    local = t - (TL["s2"]["start"] - 0.30 + k * span)
    p = clamp(local / span)
    title, fn, note, tgt = SCREENS[k]

    draw_text(img, (56, 208), f"{k + 1:02d}", 30, BLUE_L, "b")
    draw_text(img, (112, 202), title.split(" ", 1)[1], 52, WHITE, "b")

    cur = screen_frame(fn, lerp(1.0, 1.045, ease_in_out(p)), lerp(-1, 1, p))
    dy = 0
    if k > 0 and local < 0.26:
        a = ease_in_out(local / 0.26)
        prev = screen_frame(SCREENS[k - 1][1], 1.045, 1.0)
        cur = Image.blend(prev, cur, a)
        dy = int(-24 * (1 - a))

    x, y = CARD_X, CARD_Y + dy
    paste_card(img, x, y, CARD_W, CARD_H, 20, (255, 255, 255, 255), (30, 16, 0.60))
    paste_rounded(img, cur, x, y, CARD_W, CARD_H, 20, border=(255, 255, 255, 38))

    draw_text(img, (56, CARD_Y + CARD_H + 44), note, 31, MUTED, "r")
    draw_keywords(img, k, CARD_Y + CARD_H + 112)

    rail_x = 1046
    y0 = CARD_Y + CARD_H / 2 - (n - 1) * 13
    step = 26 if n <= 9 else max(14, int(208 / max(1, n - 1)))
    for i in range(n):
        yy = y0 + i * step
        if i == k:
            ImageDraw.Draw(img).rounded_rectangle([rail_x - 4, yy - 9, rail_x + 4, yy + 9], radius=4, fill=BLUE + (255,))
        else:
            ImageDraw.Draw(img).ellipse([rail_x - 4, yy - 4, rail_x + 4, yy + 4], fill=(255, 255, 255, 60))

    px = x + CARD_W * (0.32 + tgt[0] * 0.40)
    py = y + CARD_H * (0.50 + tgt[1] * 0.28)
    sx, sy = x + CARD_W * 0.66, y + CARD_H * 0.90
    mv = ease_in_out(clamp(local / 0.85))
    cx = lerp(sx, px, mv)
    cy = lerp(sy, py, mv) - 30 * math.sin(math.pi * mv)
    scale = 1.0
    if local > 0.85:
        cp = local - 0.85
        draw_ripple(img, px, py, cp / 0.65)
        if cp < 0.12:
            scale = lerp(1.0, 0.86, cp / 0.12)
    draw_cursor(img, cx, cy, 255, scale)

    draw_subtitles(img, t)


# ---------------- 场景 3 ----------------
CHIPS = P.CHIPS
ROWS = P.ROWS


def scene_suit(img, t):
    lt = t - T2
    span = max(4.0, T3 - T2)
    bg = s3_backdrop(clamp(lt / 0.45))
    if bg is not None:
        img.alpha_composite(bg)
    draw_text(img, (56, 208), "适配场景", 30, BLUE_L, "b")
    draw_text(img, (56, 250), "谁在用", 52, WHITE, "b")

    fade_chips = clamp((span * 0.50 - lt) / 0.5, 0, 1)
    # 入场节奏按段长自适应：默认 0.62s 一个，段短时压缩，保证所有 chip 都能出场
    n_chip = max(1, len(CHIPS))
    chip_step = min(0.62, max(0.30, (span * 0.38) / n_chip))
    for i, c in enumerate(CHIPS):
        p = clamp((lt - (0.45 + i * chip_step)) / 0.38)
        if p <= 0:
            continue
        bw, bh = 470, 96
        bx = 56 + (i % 2) * (bw + 22)
        by = 356 + (i // 2) * (bh + 18) + int(18 * (1 - ease_out(p)))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=16,
                            fill=(255, 255, 255, 30), outline=(120, 170, 240, 120))
        d.ellipse([bx + 26, by + 34, bx + 54, by + 62], fill=BLUE + (235,))
        d.text((bx + 76, by + bh / 2), c, font=font(36, "b"), fill=WHITE, anchor="lm")
        a = layer.split()[3].point(lambda v: int(v * ease_out(p) * fade_chips))
        layer.putalpha(a)
        img.alpha_composite(layer)

    cp = clamp((lt - span * 0.34) / 0.50)
    if cp > 0:
        cy = 830 + int(90 * (1 - ease_out(cp)))
        op = ease_out(cp)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        paste_shadow(layer, 50, cy, 980, 470, 22, blur=26, alpha=int(150 * op), dy=12)
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle([50, cy, 1030, cy + 470], radius=22,
                            fill=(19, 38, 66, int(242 * op)), outline=(96, 148, 214, int(120 * op)), width=2)
        for i in range(3):
            ly = cy + 140 + i * 108
            d.line([(84, ly), (996, ly)], fill=(120, 160, 210, int(46 * op)))
        d.text((100, cy + 8), "对比项", font=font(22, "r"), fill=(126, 152, 184, int(255 * op)))
        d.text((1000, cy + 8), "实际用起来", font=font(22, "r"), fill=(126, 152, 184, int(255 * op)), anchor="ra")
        # 行入场节奏同样按段长自适应，保证 4 行都能在段内出完
        n_row = max(1, len(ROWS))
        row_step = min(0.72, max(0.30, (span * 0.30) / n_row))
        row_t0 = span * 0.34 + 0.18
        for i, (name, desc, hi) in enumerate(ROWS):
            ap = clamp((lt - (row_t0 + i * row_step)) / 0.38)
            if ap <= 0:
                continue
            ry = cy + 44 + i * 108
            if hi:
                d.rounded_rectangle([64, ry - 6, 1016, ry + 84], radius=14,
                                    fill=(34, 96, 190, int(70 * ap)), outline=BLUE_L + (int(170 * ap),), width=2)
                d.rounded_rectangle([64, ry - 6, 70, ry + 84], radius=3, fill=BLUE_L + (int(255 * ap),))
            d.text((104, ry + 22), name, font=font(37, "b" if hi else "r"),
                   fill=(BLUE_L if hi else (232, 239, 248)) + (int(255 * ap),))
            d.text((996, ry + 27), desc, font=font(29, "b" if hi else "r"),
                   fill=(BLUE_L if hi else (176, 194, 216)) + (int(255 * ap),), anchor="ra")
        img.alpha_composite(layer)

    draw_subtitles(img, t)


# ---------------- 场景 3.5：网络版 + 手机 APP（可选） ----------------
def scene_extra(img, t):
    """追加提示段。不伪造软件界面：只画「屏幕 + 手机」两块形状示意，
    文字说明两端各做什么，避免观众误以为是真实手机截图。"""
    E = P.EXTRA
    lt = t - T5
    span = max(2.0, T3 - T5)

    bg = s3_backdrop(clamp(lt / 0.40))
    if bg is not None:
        img.alpha_composite(bg)

    draw_text(img, (56, 208), "部署方式", 30, BLUE_L, "b")
    draw_text(img, (56, 250), "网络版 + 手机 APP", 52, WHITE, "b")

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # 左侧：显示器（示意）
    p1 = clamp((lt - 0.35) / 0.55)
    if p1 > 0:
        o1 = ease_out(p1)
        dx = int(-40 * (1 - o1))
        sx, sy, sw, sh = 70 + dx, 400, 520, 330
        paste_shadow(layer, sx, sy, sw, sh, 18, blur=24, alpha=int(150 * o1), dy=10)
        d.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=18,
                            fill=(22, 44, 76, int(235 * o1)),
                            outline=(120, 170, 240, int(150 * o1)), width=2)
        # 屏幕里的三行「行块」，只做示意不写字
        for i in range(4):
            bw = sw - 90 - (60 if i == 3 else 0)
            d.rounded_rectangle([sx + 40, sy + 56 + i * 62, sx + 40 + bw, sy + 56 + i * 62 + 34],
                                radius=8, fill=(255, 255, 255, int((18 - i * 3) * o1)))
        d.rounded_rectangle([sx + sw / 2 - 90, sy + sh + 16, sx + sw / 2 + 90, sy + sh + 30],
                            radius=7, fill=(150, 175, 205, int(200 * o1)))
        d.text((sx + sw / 2, sy + sh + 74), "网络版 · 多台电脑同时在线",
               font=font(25, "b"), fill=(214, 228, 244, int(255 * o1)), anchor="ma")

    # 右侧：手机（示意）
    p2 = clamp((lt - 0.62) / 0.55)
    if p2 > 0:
        o2 = ease_out(p2)
        mx, my, mw, mh = 730, 392, 268, 400
        paste_shadow(layer, mx, my, mw, mh, 34, blur=26, alpha=int(170 * o2), dy=12)
        d.rounded_rectangle([mx, my, mx + mw, my + mh], radius=30,
                            fill=(22, 44, 76, int(240 * o2)),
                            outline=(120, 170, 240, int(160 * o2)), width=3)
        d.rounded_rectangle([mx + 96, my + 14, mx + mw - 96, my + 24], radius=5,
                            fill=(150, 175, 205, int(160 * o2)))
        for i in range(4):
            bh = 46 if i == 0 else 36
            d.rounded_rectangle([mx + 24, my + 48 + i * 62, mx + mw - 24, my + 48 + i * 62 + bh],
                                radius=9, fill=(255, 255, 255, int((20 - i * 4) * o2)))
        d.text((mx + mw / 2, my + mh + 74), "手机 APP 端 · 随手录",
               font=font(25, "b"), fill=(214, 228, 244, int(255 * o2)), anchor="ma")

    # 中间连接：一条虚线 + 括号说明
    p3 = clamp((lt - 0.95) / 0.5)
    if p3 > 0:
        o3 = ease_out(p3)
        for i in range(7):
            d.ellipse([614 + i * 16, 596, 620 + i * 16, 602], fill=BLUE_L + (int(190 * o3),))
        d.text((703, 646), "同一套数据", font=font(24, "r"), fill=MUTED + (int(230 * o3),), anchor="mm")

    img.alpha_composite(layer)

    # 三条要点，逐条浮出
    ty = 1010
    for i, (h, s) in enumerate(E["points"]):
        p = clamp((lt - (1.10 + i * 0.42)) / 0.45)
        if p <= 0:
            continue
        op = ease_out(p)
        yy = ty + i * 128 + int(16 * (1 - op))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        dd.rounded_rectangle([56, yy, 1024, yy + 104], radius=18,
                             fill=(255, 255, 255, int(24 * op)),
                             outline=(120, 170, 240, int(95 * op)))
        dd.ellipse([88, yy + 38, 118, yy + 68], fill=BLUE + (int(240 * op),))
        dd.text((148, yy + 24), h, font=font(31, "b"), fill=WHITE + (int(255 * op),))
        dd.text((148, yy + 64), s, font=font(25, "r"), fill=(186, 206, 230, int(245 * op),))
        img.alpha_composite(lay)

    draw_topbar(img, t, "网络版")
    draw_subtitles(img, t)


# ---------------- 场景 4 ----------------
def scene_poster_xhs(img, t):
    """小红书专版收尾：不留官网与电话，改为评论区互动引导"""
    global LOGO
    if LOGO is None:
        LOGO = Image.open(os.path.join(ASSET, "linzi-logo-white.png")).convert("RGBA")
    p = clamp((t - T3) / 0.7)
    op = ease_out(p)
    a = int(255 * op)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(Image.new("RGBA", (W, H), (9, 26, 50, int(246 * op))))

    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([-220, 20, W + 220, 900], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(170)).point(lambda v: int(v * 0.50 * op))
    layer.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (58, 124, 218, 255)),
                                          Image.new("RGBA", (W, H), (0, 0, 0, 0)), glow))

    lw = 400
    lh = int(LOGO.height * lw / LOGO.width)
    layer.alpha_composite(LOGO.resize((lw, lh), Image.Resampling.LANCZOS), (int(W / 2 - lw / 2), 210))

    d = ImageDraw.Draw(layer)
    d.text((W / 2, 528), f"{P.NAME} {P.NAME_EN}", font=font(62, "b"), fill=WHITE + (a,), anchor="mm")
    d.rounded_rectangle([W / 2 - 120, 600, W / 2 + 120, 604], radius=2, fill=BLUE + (int(220 * op),))

    # 主标语
    sl = 46
    while text_w(P.SLOGAN, sl, "b") > 940 and sl > 26:
        sl -= 1
    d.text((W / 2, 690), P.SLOGAN, font=font(sl, "b"), fill=WHITE + (a,), anchor="mm")

    # 互动提问卡（文案按项目覆盖，默认沿用资管易口径）
    ask1 = getattr(P, "END_ASK1", "你们单位的资产台账")
    ask2 = getattr(P, "END_ASK2", "现在是怎么管的？")
    ask3 = getattr(P, "END_ASK3", "评论区聊聊，我看到都会回")
    p2 = clamp((t - T3 - 0.9) / 0.7)
    if p2 > 0:
        a2 = int(255 * ease_out(p2))
        cw, chh = 920, 300
        cx, cy = (W - cw) / 2, 830
        d.rounded_rectangle([cx, cy, cx + cw, cy + chh], radius=24,
                            fill=(255, 255, 255, int(20 * ease_out(p2))),
                            outline=(120, 170, 240, int(120 * ease_out(p2))), width=2)
        f1 = 38
        while text_w(ask1, f1, "r") > cw - 70 and f1 > 24:
            f1 -= 1
        d.text((W / 2, cy + 62), ask1, font=font(f1, "r"),
               fill=(206, 220, 240) + (a2,), anchor="mm")
        f2 = 48
        while text_w(ask2, f2, "b") > cw - 60 and f2 > 28:
            f2 -= 1
        d.text((W / 2, cy + 126), ask2, font=font(f2, "b"),
               fill=WHITE + (a2,), anchor="mm")
        d.text((W / 2, cy + 210), ask3, font=font(30, "r"),
               fill=BLUE_L + (a2,), anchor="mm")
        # 手绘下箭头（emoji 在部分字体下会变成方块，不用 emoji）
        dy = int(5 * math.sin((t - T3) * 4.2))
        ax, ay = W / 2, cy + 246 + dy
        col = (255, 214, 102, a2)
        d.line([ax, ay, ax, ay + 30], fill=col, width=5)
        d.line([ax - 13, ay + 20, ax, ay + 36], fill=col, width=5)
        d.line([ax + 13, ay + 20, ax, ay + 36], fill=col, width=5)

    # 卖点三条
    p3 = clamp((t - T3 - 1.8) / 0.6)
    if p3 > 0:
        a3 = int(255 * ease_out(p3))
        chips = getattr(P, "END_CHIPS", ["一套台账", "断网也能用", "一次付费"])
        cw2, gap = 268, 14
        start = (W - (len(chips) * cw2 + (len(chips) - 1) * gap)) / 2
        for i, c in enumerate(chips):
            x = start + i * (cw2 + gap)
            d.rounded_rectangle([x, 1210, x + cw2, 1266], radius=28,
                                fill=(255, 255, 255, int(18 * ease_out(p3))),
                                outline=(130, 175, 240, int(70 * ease_out(p3))))
            d.text((x + cw2 / 2, 1238), c, font=font(26, "r"), fill=(216, 228, 244) + (a3,), anchor="mm")

    # 关注引导
    p4 = clamp((t - T3 - 2.6) / 0.6)
    if p4 > 0:
        a4 = int(255 * ease_out(p4))
        d.text((W / 2, 1452), "关注我 · 看更多管理实操", font=font(32, "b"),
               fill=(255, 255, 255, a4), anchor="mm")

    d.text((W / 2, 1742), P.SUB_SLOGAN, font=font(26, "r"), fill=DIM + (a,), anchor="mm")
    img.alpha_composite(layer)


def scene_poster(img, t):
    if getattr(P, "POSTER_MODE", "") == "xhs":
        return scene_poster_xhs(img, t)
    global LOGO
    if LOGO is None:
        LOGO = Image.open(os.path.join(ASSET, "linzi-logo-white.png")).convert("RGBA")
    p = clamp((t - T3) / 0.7)
    op = ease_out(p)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(Image.new("RGBA", (W, H), (9, 26, 50, int(244 * op))))

    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([-220, 40, W + 220, 880], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(170)).point(lambda v: int(v * 0.46 * op))
    layer.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (60, 126, 220, 255)),
                                          Image.new("RGBA", (W, H), (0, 0, 0, 0)), glow))

    lw = 440
    lh = int(LOGO.height * lw / LOGO.width)
    layer.alpha_composite(LOGO.resize((lw, lh), Image.Resampling.LANCZOS), (int(W / 2 - lw / 2), 268))

    d = ImageDraw.Draw(layer)
    a = int(255 * op)
    d.text((W / 2, 604), f"{P.NAME} {P.NAME_EN}", font=font(66, "b"), fill=WHITE + (a,), anchor="mm")
    d.rounded_rectangle([W / 2 - 130, 682, W / 2 + 130, 686], radius=2, fill=BLUE + (int(220 * op),))

    d.text((W / 2, 762), "官 网", font=font(30, "r"), fill=MUTED + (a,), anchor="ma")
    us = 36
    while text_w(OFFICIAL, us, "b") > 958 and us > 20:
        us -= 1
    d.text((W / 2, 822), OFFICIAL, font=font(us, "b"), fill=WHITE + (a,), anchor="ma")

    d.text((W / 2, 968), "联系电话", font=font(30, "r"), fill=MUTED + (a,), anchor="ma")
    d.text((W / 2, 1064), PHONE, font=font(100, "b"), fill=WHITE + (a,), anchor="mm")
    d.text((W / 2, 1140), "（微信同号）", font=font(34, "r"), fill=BLUE_L + (a,), anchor="ma")

    chips = getattr(P, "END_CHIPS", ["一次付费永久使用", "本地保存数据", "断网离线可用"])
    cw, gap = 300, 16
    start = (W - (len(chips) * cw + (len(chips) - 1) * gap)) / 2
    for i, c in enumerate(chips):
        x = start + i * (cw + gap)
        d.rounded_rectangle([x, 1268, x + cw, 1326], radius=29,
                            fill=(255, 255, 255, int(16 * op)), outline=(130, 175, 240, int(66 * op)))
        d.text((x + cw / 2, 1297), c, font=font(26, "r"), fill=(216, 228, 244) + (a,), anchor="mm")

    # 项目若声明了 EXTRA（网络版 / 手机 APP），片尾再挂一条，别只在中段提一次
    if hasattr(P, "EXTRA"):
        ep = clamp((t - T3 - 1.5) / 0.6)
        if ep > 0:
            ea = int(255 * ease_out(ep))
            etxt = "支持网络版部署 · 配手机 APP 端"
            etw = text_w(etxt, 28, "b") + 76
            ex0 = (W - etw) / 2
            d.rounded_rectangle([ex0, 1356, ex0 + etw, 1414], radius=29,
                                fill=(34, 96, 190, int(90 * ease_out(ep))),
                                outline=BLUE_L + (int(170 * ease_out(ep)),))
            d.text((W / 2, 1385), etxt, font=font(28, "b"), fill=WHITE + (ea,), anchor="mm")

    sl = 40
    while text_w(P.SLOGAN, sl, "b") > 1000 and sl > 24:
        sl -= 1
    d.text((W / 2, 1700), P.SLOGAN, font=font(sl, "b"), fill=WHITE + (a,), anchor="mm")
    d.text((W / 2, 1772), P.SUB_SLOGAN, font=font(26, "r"),
           fill=DIM + (a,), anchor="mm")
    img.alpha_composite(layer)


# ---------------- 主循环 ----------------
def render_frame(t):
    img = BASE.copy()
    if t < T1:
        scene_broll(img, t)
        draw_topbar(img, t, "痛点")
    elif t < T2:
        scene_demo(img, t)
        n = len(SCREENS)
        idx = int((t - TL["s2"]["start"] + 0.30) / (TL["s2"]["dur"] / float(n))) + 1
        draw_topbar(img, t, "功能", max(1, min(n, idx)), n)
    elif T5 is None and t < T3:
        scene_suit(img, t)
        draw_topbar(img, t, "适配")
    elif T5 is not None and t < T5:
        scene_suit(img, t)
        draw_topbar(img, t, "适配")
    elif T5 is not None and t < T3:
        scene_extra(img, t)
    else:
        scene_poster(img, t)
        ImageDraw.Draw(img).rectangle([0, 0, W * clamp(t / DUR), 5], fill=BLUE + (240,))
    return img.convert("RGB")


def main():
    init_assets()
    if PREVIEW:
        for s in sys.argv:
            if s.startswith("--t="):
                tt = float(s.split("=")[1])
                render_frame(tt).save(os.path.join(VID, f"preview_{PROJ}_{tt:05.1f}.png"))
        print("preview ok")
        return

    out = os.path.join(VID, OUTNAME)
    audio = MASTER
    ff = __import__("imageio_ffmpeg").get_ffmpeg_exe()
    cmd = [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if os.path.exists(audio):
        cmd += ["-i", audio]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-movflags", "+faststart"]
    if os.path.exists(audio):
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += [out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    total = int(round(DUR * FPS))
    for i in range(total):
        proc.stdin.write(render_frame(i / FPS).tobytes())
        if i % 200 == 0:
            print(f"frame {i}/{total}", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", "ignore")
    proc.wait()
    with open(os.path.join(VID, "ffmpeg_log.txt"), "w", encoding="utf-8") as f:
        f.write(err[-3000:])
    print("done", out, DUR)


if __name__ == "__main__":
    main()
