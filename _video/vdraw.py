# -*- coding: utf-8 -*-
"""绘图基元：字体、渐变背景、卡片、富文本（蓝色高亮）、光标、纸张素材"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 45.0

NAVY_TOP = (6, 18, 34)
NAVY_MID = (10, 30, 54)
NAVY_BOT = (13, 40, 70)
BLUE = (46, 123, 255)
BLUE_L = (110, 178, 255)
BLUE_D = (24, 74, 160)
WHITE = (246, 249, 255)
MUTED = (152, 172, 198)
DIM = (110, 132, 160)
RED = (255, 104, 104)
AMBER = (255, 190, 92)

FONT_DIR = r"C:\Windows\Fonts"
_fcache = {}


def font(size, weight="r"):
    key = (size, weight)
    if key in _fcache:
        return _fcache[key]
    name = "msyhbd.ttc" if weight == "b" else "msyh.ttc"
    f = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    _fcache[key] = f
    return f


# ---------------- 缓动 ----------------
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return 3 * t * t - 2 * t * t * t


def ease_back(t, s=1.7):
    t = clamp(t)
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return tuple(int(round(lerp(c1[i], c2[i], t))) for i in range(3))


def lerp3(c1, c2, c3, t):
    return lerp_color(c1, c2, t / 0.55) if t < 0.55 else lerp_color(c2, c3, (t - 0.55) / 0.45)


# ---------------- 背景 ----------------
def make_background():
    base = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(base)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp3(NAVY_TOP, NAVY_MID, NAVY_BOT, y / H))

    # 顶部柔光
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260, -680, W + 260, 760], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(190))
    glow = glow.point(lambda v: int(v * 0.22))
    base = Image.composite(Image.new("RGB", (W, H), (54, 118, 214)), base, glow)

    # 细网格
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdr = ImageDraw.Draw(grid)
    step = 96
    for x in range(0, W, step):
        gdr.line([(x, 0), (x, H)], fill=(120, 170, 240, 9))
    for y in range(0, H, step):
        gdr.line([(0, y), (W, y)], fill=(120, 170, 240, 9))
    base = Image.alpha_composite(base.convert("RGBA"), grid).convert("RGB")

    # 暗角
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-380, -260, W + 380, H + 260], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(240))
    dark = Image.new("RGB", (W, H), (3, 9, 18))
    inv = vig.point(lambda v: int((255 - v) * 0.55))
    base = Image.composite(dark, base, inv)
    return base


def make_scrim(y0=1460, y1=1920, strength=0.62):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0))
        a = int(255 * strength * (t ** 1.5))
        d.line([(0, y), (W, y)], fill=(4, 12, 24, a))
    return ov


# ---------------- 富文本 ----------------
def parse_rich(s):
    out, i = [], 0
    while True:
        a = s.find("[[", i)
        if a < 0:
            if s[i:]:
                out.append((s[i:], False))
            break
        if s[i:a]:
            out.append((s[i:a], False))
        b = s.find("]]", a)
        if b < 0:
            out.append((s[a + 2:], True))
            break
        out.append((s[a + 2:b], True))
        i = b + 2
    return out


def layout_rich(s, size, max_w, weight="b"):
    f = font(size, weight)
    glyphs = []
    for text, hl in parse_rich(s):
        for ch in text:
            if ch == "\n":
                glyphs.append(("\n", hl, 0.0))
            else:
                glyphs.append((ch, hl, f.getlength(ch)))
    lines, cur, cur_w = [], [], 0.0
    for ch, hl, w in glyphs:
        if ch == "\n":
            lines.append(cur)
            cur, cur_w = [], 0.0
            continue
        if cur_w + w > max_w and cur:
            lines.append(cur)
            cur, cur_w = [], 0.0
        cur.append((ch, hl, w))
        cur_w += w
    if cur:
        lines.append(cur)
    return lines, f


def draw_rich(img, s, cy, size, max_w=980, color=WHITE, hl_color=BLUE_L, weight="b",
              align="center", line_gap=1.34, colors=None, shadow=None):
    """在图片上居中绘制一段带蓝色高亮的文字，返回占用高度"""
    lines, f = layout_rich(s, size, max_w, weight)
    lh = int(size * line_gap)
    total = lh * len(lines)
    y = cy - total / 2
    d = ImageDraw.Draw(img)
    for line in lines:
        lw = sum(g[2] for g in line)
        x = (W - lw) / 2 if align == "center" else 64
        for ch, hl, w in line:
            c = hl_color if hl else color
            if colors is not None and not hl:
                c = colors
            if shadow:
                d.text((x + shadow[0], y + shadow[1]), ch, font=f, fill=shadow[2])
            d.text((x, y), ch, font=f, fill=c)
            x += w
        y += lh
    return total


def text_w(s, size, weight="r"):
    return font(size, weight).getlength(s)


def draw_text(img, xy, s, size, color=WHITE, weight="r", anchor="la"):
    ImageDraw.Draw(img).text(xy, s, font=font(size, weight), fill=color, anchor=anchor)


# ---------------- 形状 ----------------
_shadow_cache = {}


def rounded_shadow(w, h, r, blur=30, alpha=120, dy=14):
    key = (w, h, r, blur, alpha, dy)
    if key in _shadow_cache:
        return _shadow_cache[key]
    pad = blur + dy
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad + dy, pad + w, pad + h + dy], radius=r, fill=(2, 8, 18, alpha))
    im = im.filter(ImageFilter.GaussianBlur(blur))
    _shadow_cache[key] = im
    return im


def paste_shadow(img, x, y, w, h, r, blur=30, alpha=120, dy=14):
    sh = rounded_shadow(w, h, r, blur, alpha, dy)
    pad = blur + dy
    img.alpha_composite(sh, (int(x - pad), int(y - pad)))


def paste_card(img, x, y, w, h, r=22, fill=(255, 255, 255, 255), shadow=(34, 120, 0.55)):
    if shadow:
        paste_shadow(img, x, y, w, h, r, blur=int(shadow[0]), alpha=int(230 * shadow[2]), dy=int(shadow[1]))
    layer = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=fill)
    img.alpha_composite(layer, (int(x), int(y)))


def paste_rounded(img, im, x, y, w, h, r=18, border=None):
    im = im.convert("RGBA").resize((int(w), int(h)), Image.Resampling.LANCZOS)
    mask = Image.new("L", (int(w), int(h)), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    if border:
        bd = ImageDraw.Draw(im)
        bd.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, outline=border, width=2)
    img.paste(im, (int(x), int(y)), mask)


def pill(img, x, y, w, h, text, size=30, fg=WHITE, bg=(255, 255, 255, 26), weight="b", border=None):
    layer = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h / 2, fill=bg, outline=border, width=2 if border else 1)
    ImageDraw.Draw(layer).text((w / 2, h / 2), text, font=font(size, weight), fill=fg, anchor="mm")
    img.alpha_composite(layer, (int(x), int(y)))


# ---------------- 光标 ----------------
CURSOR = [(0, 0), (0, 34), (8, 26), (14, 40), (20, 37), (14, 24), (26, 24)]


def draw_cursor(img, x, y, alpha=255, scale=1.0):
    pts = [(x + px * scale, y + py * scale) for px, py in CURSOR]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(pts, fill=(255, 255, 255, alpha))
    d.line(pts + [pts[0]], fill=(18, 40, 70, alpha), width=2)
    img.alpha_composite(layer)


def draw_ripple(img, x, y, p, maxr=64, color=BLUE_L):
    p = clamp(p)
    if p <= 0 or p >= 1:
        return
    r = maxr * ease_out(p)
    a = int(200 * (1 - p) ** 1.6)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([x - r, y - r, x + r, y + r], outline=color + (a,), width=max(2, int(5 * (1 - p))))
    r2 = r * 0.55
    d.ellipse([x - r2, y - r2, x + r2, y + r2], fill=color + (max(0, int(70 * (1 - p))),))
    img.alpha_composite(layer)


def draw_focus(img, x, y, w, h, p, color=BLUE):
    p = clamp(p)
    if p <= 0:
        return
    a = int(200 * ease_out(p))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, outline=color + (a,), width=3)
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=color + (int(26 * ease_out(p)),))
    img.alpha_composite(layer)


# ---------------- 纸张素材 ----------------
def _scribble(d, x0, y, wid, rng, color=(58, 72, 96, 205), thick=2, gap_prob=0.12):
    x = x0
    pts = []
    while x < x0 + wid:
        pts.append((x, y + rng.uniform(-1.6, 1.6)))
        x += rng.uniform(2.5, 6.5)
        if rng.random() < gap_prob:
            if len(pts) > 2:
                d.line(pts, fill=color, width=thick, joint="curve")
            x += rng.uniform(6, 14)
            pts = []
    if len(pts) > 2:
        d.line(pts, fill=color, width=thick, joint="curve")


def make_ledger(seed=1, w=820, h=1120, title="收费台账"):
    """手写纸质台账"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=6, fill=(250, 248, 242, 255))
    # 表头
    d.rectangle([0, 0, w - 1, 96], fill=(226, 232, 240, 255))
    d.line([(0, 96), (w, 96)], fill=(120, 140, 165, 255), width=2)
    _scribble(d, 26, 44, 190, rng, color=(50, 66, 92, 235), thick=4, gap_prob=0.06)
    d.text((w - 210, 36), "2026 年 10 月", font=font(32, "b"), fill=(70, 86, 110, 255))
    # 表格线
    top = 96
    rows = int((h - top - 30) / 62)
    for i in range(rows + 1):
        y = top + i * 62
        d.line([(0, y), (w, y)], fill=(168, 186, 208, 255), width=1)
    cols = [0, 62, 210, 470, 640, w]
    for cx in cols:
        d.line([(cx, top), (cx, h - 20)], fill=(168, 186, 208, 255), width=1)
    # 内容
    for i in range(rows):
        y = top + i * 62
        d.text((22, y + 16), str(i + 1), font=font(24), fill=(120, 138, 160, 255))
        _scribble(d, 72, y + 31, 120, rng, gap_prob=0.2)
        _scribble(d, 222, y + 31, 230, rng, gap_prob=0.18)
        # 金额
        if rng.random() < 0.8:
            amt = rng.choice(["1,280", "860", "2,400", "1,150", "3,600", "980", "2,050"])
            d.text((480, y + 14), amt, font=font(30, "b"), fill=(40, 60, 90, 255))
        if rng.random() < 0.45:
            d.text((660, y + 14), "欠", font=font(30, "b"), fill=(200, 60, 60, 255))
        elif rng.random() < 0.6:
            d.text((660, y + 14), "√", font=font(30, "b"), fill=(50, 120, 70, 255))
    # 红笔圈注
    for _ in range(2):
        cx, cy = rng.randint(160, w - 200), rng.randint(top + 80, h - 120)
        d.ellipse([cx - 70, cy - 34, cx + 70, cy + 34], outline=(210, 55, 55, 210), width=3)
    return im


def make_excel(seed=2, w=960, h=660):
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    header_h = 46
    d.rectangle([0, 0, w - 1, header_h], fill=(33, 115, 70, 255))
    d.text((16, 8), "房屋收费明细 2026-10.xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))
    # 列号
    y0 = header_h
    d.rectangle([0, y0, w - 1, y0 + 34], fill=(240, 243, 246, 255))
    cols = 6
    cw = (w - 46) / cols
    letters = "ABCDEF"
    d.text((10, y0 + 6), " ", font=font(18))
    for i in range(cols):
        d.text((46 + i * cw + 10, y0 + 4), letters[i], font=font(22, "b"), fill=(90, 105, 120, 255))
    # 单元格
    y = y0 + 34
    names = ["张明", "李红", "王强", "赵敏", "陈刚", "刘芳", "周涛", "吴敏", "郑伟", "孙丽", "马超", "胡静", "高强"]
    rooms = ["1-101", "1-102", "2-201", "2-202", "3-301", "3-302", "4-401", "4-402",
             "5-501", "5-502", "6-601", "6-602", "7-701"]
    data = [["房号", "业主", "应收", "实收", "欠费", "状态"]]
    for i in range(len(rooms)):
        due = 1280 if i % 3 == 0 else (960 if i % 3 == 1 else 1150)
        paid = 0 if i % 4 == 1 else (due // 2 if i == 4 else due)
        owed = due - paid
        st = "√" if owed == 0 else "欠"
        if i in (2, 7):
            st = "#REF!"
        data.append([rooms[i], names[i], f"{due:,}", f"{paid:,}", f"{owed:,}", st])
    data.append(["合计", "", "", "", "?", "对不上"])
    rowh = int((h - y - 18) / len(data))
    for r, row in enumerate(data):
        cy = y + r * rowh
        fill = (247, 250, 252, 255) if r % 2 == 0 else (255, 255, 255, 255)
        if r == 0:
            fill = (235, 241, 246, 255)
        d.rectangle([0, cy, w - 1, cy + rowh], fill=fill)
        d.line([(0, cy), (w, cy)], fill=(206, 214, 222, 255), width=1)
        d.text((8, cy + 8), str(r + 1), font=font(20), fill=(140, 155, 170, 255))
        for i, cell in enumerate(row):
            cx = 46 + i * cw
            d.line([(cx, cy), (cx, cy + rowh)], fill=(206, 214, 222, 255), width=1)
            col = (30, 45, 60, 255)
            fw = "b" if r == 0 else "r"
            if cell == "#REF!":
                d.rectangle([cx + 2, cy + 2, cx + cw - 2, cy + rowh - 2], fill=(255, 226, 226, 255))
                col = (200, 40, 40, 255)
            if cell in ("欠", "?", "对不上"):
                col = (200, 40, 40, 255)
                fw = "b"
            d.text((cx + 12, cy + 7), cell, font=font(24, fw), fill=col)
    # 红色圈
    d.ellipse([46 + 2 * cw + 4, y + 7 * rowh + 2, 46 + 4 * cw - 4, y + 8 * rowh - 2],
              outline=(210, 50, 50, 200), width=3)
    # 便签
    note = Image.new("RGBA", (300, 210), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.rounded_rectangle([0, 0, 299, 209], radius=8, fill=(255, 232, 128, 255))
    nd.text((22, 18), "月底对账", font=font(30, "b"), fill=(120, 80, 20, 255))
    nd.text((22, 62), "又差 3 户 !", font=font(30, "b"), fill=(190, 60, 40, 255))
    _scribble(nd, 22, 128, 240, rng, color=(120, 90, 40, 200))
    _scribble(nd, 22, 162, 180, rng, color=(120, 90, 40, 200))
    note = note.rotate(-7, expand=True, resample=Image.Resampling.BICUBIC)
    return im, note


def make_care_sheet(seed=281, w=940, h=1160, title="护理执行单"):
    """纸质护理执行单：勾选是下班前统一补的，执行人同一笔迹，确认几乎空白"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=(250, 248, 241, 255))
    for i in range(6):
        cy = 100 + i * 176
        d.ellipse([16, cy, 36, cy + 20], fill=(234, 230, 217, 255), outline=(206, 200, 186, 255))
    d.text((w / 2 + 10, 54), title, font=font(40, "b"), fill=(46, 56, 72, 255), anchor="mm")
    d.text((w - 150, 40), "302 床", font=font(22), fill=(126, 118, 104, 255))
    d.line([42, 112, w - 30, 112], fill=(140, 148, 162, 255), width=2)

    cols = [42, 140, 330, 500, 660, 770, w - 30]
    heads = ["时间", "护理项目", "执行", "观察结果", "执行人", "确认"]
    top = 124
    d.rectangle([42, top, w - 30, top + 54], fill=(228, 231, 224, 255))
    cxc = [(cols[i] + cols[i + 1]) / 2 for i in range(len(heads))]
    for i, hd in enumerate(heads):
        fs = 22
        while font(fs, "b").getlength(hd) > (cols[i + 1] - cols[i]) - 12 and fs > 14:
            fs -= 1
        d.text((cxc[i], top + 27), hd, font=font(fs, "b"), fill=(56, 68, 86, 255), anchor="mm")

    rows = int((h - top - 130) / 74)
    for i in range(rows + 1):
        y = top + 54 + i * 74
        d.line([42, y, w - 30, y], fill=(176, 186, 198, 255), width=1)
    for cx in cols:
        d.line([cx, top, cx, top + 54 + rows * 74], fill=(176, 186, 198, 255), width=1)

    tasks = [
        ("07:00", "口腔护理", "√", "口腔黏膜完整"),
        ("07:30", "协助进食", "√", "进食约 1/2"),
        ("09:00", "翻身拍背", "", ""),
        ("10:00", "体征测量", "", ""),
        ("11:30", "协助进食", "", ""),
        ("14:00", "血糖监测", "√", "8.6"),
        ("15:00", "康复活动", "", ""),
        ("18:00", "协助进食", "", ""),
        ("20:00", "睡前护理", "", ""),
        ("22:00", "巡房", "", ""),
    ]
    y0 = top + 54
    for i in range(min(rows, len(tasks))):
        y = y0 + i * 74 + 37
        tm, item, done, obs = tasks[i]
        d.text((cxc[0], y), tm, font=font(21), fill=(60, 72, 90, 225), anchor="mm")
        d.text((cxc[1], y), item, font=font(22), fill=(60, 72, 90, 225), anchor="mm")
        if done:
            d.text((cxc[2], y), "√", font=font(26, "b"), fill=(52, 132, 78, 235), anchor="mm")
        if obs:
            d.text((cxc[3], y), obs, font=font(20), fill=(60, 72, 90, 225), anchor="mm")
        # 执行人：前 8 行都是一个笔迹（下班前统一补的）
        if i <= 7:
            _scribble(d, cols[4] + 14, y + 4, rng.randint(40, 66), rng,
                      color=(58, 64, 80, 210), thick=3, gap_prob=0.2)
        # 确认：几乎空白
        if i in (1, 5):
            _scribble(d, cols[5] + 12, y + 4, rng.randint(34, 56), rng,
                      color=(150, 108, 60, 215), thick=3, gap_prob=0.25)

    d.text((50, h - 74), "一整天十项，勾是下班前统一补的，谁做的说不清", font=font(23, "b"),
           fill=(198, 50, 50, 230))
    # 红圈只圈「执行」列那两个空着的格子
    for ri in (2, 3):
        ry = y0 + ri * 74
        d.ellipse([cols[2] + 22, ry + 12, cols[3] - 18, ry + 64],
                  outline=(206, 54, 54, 165), width=3)
    return im


def make_incident_form(seed=283, w=880, h=1140, title="跌倒事件登记"):
    """纸质事件登记：经过含糊、在场人员打问号、原因分析与告知栏空白"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=(251, 249, 243, 255))
    for i in range(5):
        cy = 110 + i * 200
        d.ellipse([16, cy, 36, cy + 20], fill=(234, 230, 217, 255), outline=(206, 200, 186, 255))
    d.text((w / 2 + 10, 58), title, font=font(38, "b"), fill=(46, 56, 72, 255), anchor="mm")
    d.line([40, 114, w - 28, 114], fill=(140, 148, 162, 255), width=2)

    fields = [
        ("长者姓名", "黄德昌", True),
        ("床位 / 房号", "302 床", True),
        ("发生时间", "12-09 23:40", True),
        ("发生地点", "卫生间门口", True),
        ("在场人员", "?", False),
        ("经过简述", "起夜滑倒，右膝疼痛", True),
        ("伤情", "右膝擦伤，待观察", True),
        ("事件等级", "Ⅱ 级", True),
    ]
    y = 146
    lh = 72
    for k, v, ok in fields:
        d.text((46, y + 14), k, font=font(24, "b"), fill=(88, 98, 112, 255))
        d.text((248, y + 14), "：", font=font(24), fill=(88, 98, 112, 255))
        if ok:
            d.text((270, y + 12), v, font=font(24), fill=(48, 60, 78, 235))
        else:
            d.text((270, y + 10), v, font=font(26, "b"), fill=(198, 44, 44, 235))
        d.line([46, y + lh - 8, w - 28, y + lh - 8], fill=(198, 204, 214, 255), width=1)
        y += lh

    for label in ("原因分析", "整改措施"):
        d.text((46, y + 10), label, font=font(24, "b"), fill=(88, 98, 112, 255))
        d.rectangle([46, y + 44, w - 28, y + 44 + 74], fill=(255, 255, 255, 190),
                    outline=(198, 204, 214, 255))
        d.text((w / 2, y + 81), "（空白）", font=font(21), fill=(190, 194, 204, 255), anchor="mm")
        y += 44 + 74 + 24

    d.text((46, y + 10), "告知监护人", font=font(24, "b"), fill=(88, 98, 112, 255))
    d.text((258, y + 4), "?", font=font(30, "b"), fill=(198, 44, 44, 235))
    d.text((296, y + 12), "无签字、无时间", font=font(22), fill=(176, 84, 78, 235))
    # 红圈：在场人员「?」+ 告知监护人「?」
    d.ellipse([262, 146 + 72 * 4 + 2, 320, 146 + 72 * 4 + 58],
              outline=(206, 54, 54, 170), width=3)
    d.ellipse([250, y - 6, 620, y + 54], outline=(206, 54, 54, 170), width=3)

    # 底部批注放在最下面，不能压行
    d.text((44, y + 86), "Ⅱ 级事件要 24 小时内告知，可这张单上什么都没有", font=font(22, "b"),
           fill=(198, 50, 50, 230))
    return im


def make_notebook(seed=3, w=380, h=520, label="报修记录本", color=(38, 78, 140)):
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=10, fill=color + (255,))
    d.rounded_rectangle([14, 14, w - 15, h - 15], radius=6, fill=(236, 240, 244, 255))
    # 标签贴纸
    d.rounded_rectangle([40, 46, w - 40, 128], radius=6, fill=(255, 255, 255, 255))
    d.text((w / 2, 88), label, font=font(30, "b"), fill=(40, 56, 78, 255), anchor="mm")
    # 横线
    for i in range(9):
        y = 168 + i * 38
        d.line([(30, y), (w - 30, y)], fill=(180, 194, 210, 255), width=1)
    for i in range(9):
        y = 168 + i * 38
        if rng.random() < 0.85:
            _scribble(d, 34, y - 12, rng.randint(150, w - 80), rng, gap_prob=0.16)
    # 书脊
    d.rectangle([0, 0, 10, h - 1], fill=(color[0] // 2, color[1] // 2, color[2] // 2, 255))
    return im


def make_check_book(seed=221, w=940, h=1180):
    """手写晨检记录本：姓名 / 体温 / 手 / 口 / 精神 / 异常处理"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=(248, 246, 238, 255))
    # 装订孔
    for i in range(7):
        cy = 90 + i * 150
        d.ellipse([18, cy, 40, cy + 22], fill=(232, 228, 216, 255), outline=(206, 200, 186, 255))
    d.text((w / 2 + 14, 56), "晨 检 记 录", font=font(42, "b"), fill=(48, 58, 76, 255), anchor="mm")
    d.text((w - 96, 96), "小一班", font=font(24), fill=(120, 112, 100, 255))
    d.line([46, 120, w - 34, 120], fill=(140, 148, 162, 255), width=2)

    cols = [46, 226, 400, 512, 620, 730, w - 34]
    heads = ["姓名", "体温", "手", "口", "精神", "处理"]
    top = 132
    d.rectangle([46, top, w - 34, top + 56], fill=(228, 232, 226, 255))
    for i, hd in enumerate(heads):
        d.text(((cols[i] + cols[i + 1]) / 2, top + 28), hd, font=font(24, "b"),
               fill=(58, 70, 88, 255), anchor="mm")

    rows = int((h - top - 90) / 74)
    for i in range(rows + 1):
        y = top + 56 + i * 74
        d.line([46, y, w - 34, y], fill=(176, 186, 198, 255), width=1)
    for cx in cols:
        d.line([cx, top, cx, top + 56 + rows * 74], fill=(176, 186, 198, 255), width=1)

    y0 = top + 56
    for i in range(rows):
        y = y0 + i * 74
        # 姓名（手写）
        _scribble(d, 62, y + 38, rng.randint(80, 130), rng, color=(58, 64, 80, 225), thick=3, gap_prob=0.12)
        # 体温：多数正常，两处偏高
        if i in (2, 6):
            d.text((412, y + 18), rng.choice(["37.6", "37.8", "37.5"]), font=font(28, "b"),
                   fill=(198, 44, 44, 235))
        else:
            d.text((428, y + 20), "36." + str(rng.randint(2, 8)), font=font(26),
                   fill=(60, 72, 90, 225))
        # 勾选
        for cx in (462, 572, 682):
            if rng.random() < 0.86:
                d.text((cx, y + 20), "√", font=font(28, "b"), fill=(52, 110, 68, 220))
        # 处理方式：偏高的那两行空着
        if i not in (2, 6) and rng.random() < 0.3:
            _scribble(d, 744, y + 40, rng.randint(60, 110), rng, color=(150, 108, 60, 210), thick=3, gap_prob=0.2)

    # 红笔批注（圈住体温偏高的那两行，圈到「处理」列为止，表示处理方式是空的）
    d.text((60, h - 74), "这两行没写怎么处理的", font=font(24, "b"), fill=(198, 50, 50, 230))
    for ri in (2, 6):
        ry = top + 56 + 74 * ri
        d.ellipse([cols[1] + 96, ry + 6, w - 30, ry + 68],
                  outline=(206, 54, 54, 175), width=3)
    return im


def make_fee_excel_kindy(seed=223, w=1120, h=780):
    """幼儿园收费 Excel：应缴 / 已缴 / 差额，公式一错全错"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "秋季收费(9月-11月)改3.xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))

    cols = ["班级", "幼儿", "应缴", "已缴", "差额", "备注"]
    base = [150, 220, 190, 190, 200, 170]
    k = w / float(sum(base))
    colw = [int(v * k) for v in base]
    colw[-1] = w - sum(colw[:-1])

    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw

    rows = [
        ("小一班", "陈○○", "2,400", "2,400", "0", ""),
        ("小一班", "李○○", "2,400", "1,200", "?", "转了半年"),
        ("小一班", "王○○", "2,400", "", "手改 2,400", "说交过"),
        ("小二班", "张○○", "2,400", "2,400", "#REF!", ""),
        ("小二班", "刘○○", "2,600", "2,600", "0", "含餐费"),
        ("中一班", "赵○○", "2,200", "?", "#REF!", "现金"),
        ("中一班", "孙○○", "2,200", "2,200", "0", ""),
        ("大一班", "周○○", "2,800", "2,800", "0", "校车另计"),
        ("大一班", "吴○○", "2,800", "", "?", ""),
    ]
    y += 44
    rowh = 60
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh],
                    fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val in ("#REF!", "?", "手改 2,400"):
                col = (198, 42, 42, 255)
                fw = "b"
            elif j >= 2:
                fw = "r"
                col = (52, 66, 86, 255)
            d.text((x + 12, y + 14), val or "—", font=font(23, fw), fill=col)
            x += cw
        y += rowh

    ny = 46 + 44 + 60 * len(rows) + 26
    d.line([24, ny + 4, 24, ny + 46], fill=(205, 50, 50, 220), width=5)
    d.text((44, ny), "拖公式拖到底，差一列就全是错", font=font(28, "b"), fill=(198, 42, 42, 240))
    d.text((44, ny + 42), "月底还得挨个给家长打电话核", font=font(22), fill=(150, 96, 92, 235))
    return im


def make_feed_book(seed=241, w=940, h=1180):
    """手写投喂记录本：日期 / 塘口 / 饲料 / 投喂量 / 备注（一堆空格、涂改）"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=(249, 247, 238, 255))
    for i in range(7):
        cy = 92 + i * 152
        d.ellipse([18, cy, 40, cy + 22], fill=(234, 230, 217, 255), outline=(206, 200, 186, 255))
    d.text((w / 2 + 14, 56), "投 喂 记 录", font=font(42, "b"), fill=(48, 58, 76, 255), anchor="mm")
    d.line([46, 116, w - 34, 116], fill=(140, 148, 162, 255), width=2)

    cols = [46, 220, 400, 560, 720, w - 34]
    heads = ["日期", "塘口", "饲料", "投喂量", "备注"]
    top = 132
    d.rectangle([46, top, w - 34, top + 56], fill=(228, 231, 224, 255))
    for i, hd in enumerate(heads):
        d.text(((cols[i] + cols[i + 1]) / 2, top + 28), hd, font=font(24, "b"),
               fill=(58, 70, 88, 255), anchor="mm")

    rows = int((h - top - 110) / 76)
    for i in range(rows + 1):
        y = top + 56 + i * 76
        d.line([46, y, w - 34, y], fill=(176, 186, 198, 255), width=1)
    for cx in cols:
        d.line([cx, top, cx, top + 56 + rows * 76], fill=(176, 186, 198, 255), width=1)

    y0 = top + 56
    days = ["12-01", "12-02", "12-03", "12-04", "", "12-06", "12-07", "12-08", "", "12-10"]
    for i in range(rows):
        y = y0 + i * 76
        # 日期（有几行空着，那天没记）
        if i < len(days) and days[i]:
            d.text((64, y + 22), days[i], font=font(24), fill=(62, 74, 92, 225))
        # 塘口
        d.text((232, y + 22), rng.choice(["3 号", "3 号", "5 号", "3 号"]), font=font(24),
               fill=(62, 74, 92, 225))
        # 饲料
        _scribble(d, 412, y + 40, rng.randint(90, 130), rng, color=(58, 64, 80, 220), thick=3, gap_prob=0.12)
        # 投喂量：有几处涂改
        if i in (3, 6):
            d.text((572, y + 20), rng.choice(["85", "120"]), font=font(26, "b"), fill=(60, 72, 90, 230))
            d.line([566, y + 50, 632, y + 16], fill=(190, 60, 60, 220), width=3)
            d.text((646, y + 20), "??", font=font(24, "b"), fill=(196, 48, 48, 230))
        elif rng.random() < 0.8:
            d.text((576, y + 22), str(rng.choice([55, 60, 65, 70, 75, 80, 90])), font=font(25),
                   fill=(62, 74, 92, 225))
        # 备注：多数空着
        if rng.random() < 0.22:
            _scribble(d, 734, y + 40, rng.randint(50, 90), rng, color=(150, 108, 60, 205), thick=3, gap_prob=0.2)

    # 红笔批注：三行没记 + 涂改
    d.text((60, h - 84), "这几行谁记的？数字改过也没人签", font=font(23, "b"), fill=(198, 50, 50, 230))
    for ri in (4, 8):
        ry = y0 + ri * 76
        d.ellipse([52, ry + 6, w - 40, ry + 70], outline=(206, 54, 54, 165), width=3)
    return im


def make_cost_excel_aqua(seed=243, w=1120, h=1000):
    """成本"总账"：所有塘口混在一起，分不清哪口塘赚哪口塘亏"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "养殖成本(总账) 2026.xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))

    cols = ["日期", "摘要", "金额", "塘口?", "备注"]
    base = [170, 380, 180, 180, 210]
    k = w / float(sum(base))
    colw = [int(v * k) for v in base]
    colw[-1] = w - sum(colw[:-1])

    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw

    rows = [
        ("12-01", "饲料 膨化料 40 包", "18,600", "", ""),
        ("12-02", "渔药 消毒剂", "1,280", "3 号", ""),
        ("12-03", "电费（全场）", "6,400", "全场?", "分不了"),
        ("12-05", "饲料 膨化料 35 包", "16,275", "", ""),
        ("12-06", "苗种 加州鲈 1.5 万尾", "9,300", "?", ""),
        ("12-07", "水质改良剂", "2,180", "5 号", ""),
        ("12-08", "工人工资（3 人）", "24,000", "多塘", "怎么摊"),
        ("12-10", "饲料 罗非料 30 包", "13,950", "", ""),
        ("12-11", "增氧机电费", "3,120", "多塘", "怎么摊"),
        ("12-12", "捕捞 过秤人工", "2,400", "6 号", ""),
    ]
    y += 44
    rowh = 58
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh],
                    fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val in ("?", "全场?", "多塘") or val in ("分不了", "怎么摊"):
                col = (198, 42, 42, 255)
                fw = "b"
            d.text((x + 12, y + 14), val or "—", font=font(23, fw), fill=col)
            x += cw
        y += rowh

    # 合计行
    d.rectangle([0, y, w - 1, y + 66], fill=(232, 238, 226, 255))
    d.line([0, y, w, y], fill=(180, 190, 180, 255), width=2)
    d.text((16, y + 18), "合计", font=font(24, "b"), fill=(40, 56, 40, 255))
    d.text((colw[0] + colw[1] + 12, y + 18), "97,505", font=font(26, "b"), fill=(30, 60, 40, 255))
    d.text((colw[0] + colw[1] + colw[2] + 12, y + 20), "分不到塘口", font=font(22, "b"),
           fill=(198, 42, 42, 255))

    ny = y + 78
    d.line([24, ny + 2, 24, ny + 40], fill=(205, 50, 50, 220), width=5)
    d.text((44, ny), "账上都对得上，就是不知道哪口塘赚了", font=font(26, "b"), fill=(198, 42, 42, 240))
    d.text((44, ny + 40), "年底只能凭印象说“大概还行”", font=font(21), fill=(150, 96, 92, 235))
    # 按内容裁掉底部空白
    return im.crop((0, 0, w, min(h, ny + 82)))


def make_pond_log(seed=253, w=900, h=1160, title="巡塘记录"):
    """纸质巡塘台账：日期 / 天气 / 死鱼数 / 吃食 / 水质感觉（全靠手写，数字对不上）"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=(250, 248, 241, 255))
    for i in range(6):
        cy = 100 + i * 176
        d.ellipse([16, cy, 36, cy + 20], fill=(234, 230, 217, 255), outline=(206, 200, 186, 255))
    d.text((w / 2 + 10, 54), title, font=font(40, "b"), fill=(46, 56, 72, 255), anchor="mm")
    d.line([42, 112, w - 30, 112], fill=(140, 148, 162, 255), width=2)

    cols = [42, 168, 300, 474, 626, w - 30]
    heads = ["日期", "天气", "死鱼(尾)", "吃食", "水质判断"]
    top = 124
    d.rectangle([42, top, w - 30, top + 54], fill=(228, 231, 224, 255))
    for i, hd in enumerate(heads):
        cx0, cx1 = cols[i], cols[i + 1]
        fs = 22
        while font(fs, "b").getlength(hd) > (cx1 - cx0) - 14 and fs > 15:
            fs -= 1
        d.text(((cx0 + cx1) / 2, top + 27), hd, font=font(fs, "b"),
               fill=(56, 68, 86, 255), anchor="mm")

    rows = int((h - top - 120) / 72)
    for i in range(rows + 1):
        y = top + 54 + i * 72
        d.line([42, y, w - 30, y], fill=(176, 186, 198, 255), width=1)
    for cx in cols:
        d.line([cx, top, cx, top + 54 + rows * 72], fill=(176, 186, 198, 255), width=1)

    y0 = top + 54
    weather = ["晴", "多云", "阴", "晴", "雨", "多云", "晴", "阴", "晴", "多云", "雨", "晴", "阴", "晴"]
    # 每列的水平中心，所有单元格文字按中心对齐，避免列间串位
    cxc = [(cols[i] + cols[i + 1]) / 2 for i in range(len(heads))]
    for i in range(rows):
        y = y0 + i * 72 + 36
        # 日期
        d.text((cxc[0], y), f"11-{i + 1:02d}", font=font(22), fill=(60, 72, 90, 225), anchor="mm")
        # 天气
        if i < len(weather):
            d.text((cxc[1], y), weather[i], font=font(22), fill=(60, 72, 90, 225), anchor="mm")
        # 死鱼数：多数写个大概，有几行涂改 / 空白
        if i in (4, 7):
            d.text((cxc[2] - 18, y), rng.choice(["十几", "一批"]), font=font(23, "b"),
                   fill=(64, 74, 92, 230), anchor="mm")
            d.line([cxc[2] - 52, y + 16, cxc[2] + 24, y - 18], fill=(190, 60, 60, 215), width=3)
            d.text((cxc[2] + 42, y), "?", font=font(24, "b"), fill=(196, 48, 48, 230), anchor="mm")
        elif i in (2, 9):
            pass   # 那天没记
        else:
            d.text((cxc[2], y), str(rng.choice([3, 5, 8, 12, 20, 35, 60])), font=font(22),
                   fill=(60, 72, 90, 225), anchor="mm")
        # 吃食
        if rng.random() < 0.80:
            d.text((cxc[3], y), rng.choice(["正常", "偏差", "不吃"]), font=font(21),
                   fill=(60, 72, 90, 225), anchor="mm")
        # 水质判断：只偶尔写一句
        if rng.random() < 0.30:
            d.text((cxc[4], y), rng.choice(["浑", "发绿", "有沫"]), font=font(20),
                   fill=(120, 112, 100, 220), anchor="mm")

    d.text((54, h - 82), "死鱼到底多少？那天为什么不吃？没人记得", font=font(23, "b"),
           fill=(198, 50, 50, 230))
    for ri in (4, 9):
        ry = y0 + ri * 72
        d.ellipse([50, ry + 6, w - 36, ry + 66], outline=(206, 54, 54, 165), width=3)
    return im


def make_order_excel_dp(seed=261, w=1120, h=1000):
    """门店要货"表"：从微信群一条条抄下来的，数量有涂改、有漏行"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "门店要货(群里抄的) 12月.xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))

    cols = ["门店", "商品", "要货数", "抄单?", "备注"]
    base = [300, 340, 150, 150, 200]
    k = w / float(sum(base))
    colw = [int(v * k) for v in base]
    colw[-1] = w - sum(colw[:-1])

    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        x += cw

    rows = [
        ("城东店", "纯牛奶 250ml×24", "20", "", ""),
        ("城东店", "鸡蛋 30 枚", "12", "", ""),
        ("城东店", "青菜", "?", "", "群里没说清"),
        ("城西店", "纯牛奶 250ml×24", "15", "改 18", "又改回来了"),
        ("城西店", "面包 (临期)", "8", "", ""),
        ("城南店", "冷冻水饺", "30", "", "这个要冷冻"),
        ("城南店", "食用油 5L", "6", "?", "谁记的"),
        ("城北店", "纯牛奶 250ml×24", "", "", "漏了？"),
        ("城北店", "抽纸", "24", "", ""),
        ("县域 07 店", "大米 25kg", "10", "", "电话改单"),
        ("县域 07 店", "食用油 5L", "4", "改 6", "电话里说的"),
    ]
    y += 44
    rowh = 58
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh],
                    fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val in ("?", "改 18", "改 6") or val in ("群里没说清", "谁记的", "漏了？"):
                col = (198, 42, 42, 255)
                fw = "b"
            d.text((x + 12, y + 14), val or "—", font=font(23, fw), fill=col)
            x += cw
        y += rowh
    # 列竖线只画到内容底部，避免裁剪后残留空白格子
    xx = 0
    for cw in colw:
        d.line([xx, 46, xx, y], fill=(210, 216, 224, 255), width=1)
        xx += cw
    d.line([w - 1, 46, w - 1, y], fill=(210, 216, 224, 255), width=1)

    ny = y + 78
    d.line([24, ny + 2, 24, ny + 40], fill=(205, 50, 50, 220), width=5)
    d.text((44, ny), "16:00 之后还有人在群里补数量", font=font(26, "b"), fill=(198, 42, 42, 240))
    d.text((44, ny + 40), "改了几遍，谁也不知道哪版对", font=font(21), fill=(150, 96, 92, 235))
    return im.crop((0, 0, w, min(h, ny + 82)))


def make_dispatch_excel(seed=263, w=1120, h=980):
    """排车表：凭经验排，空驶和超载同时存在"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "排车表 12-05(老张排的).xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))

    cols = ["车牌", "线路", "门店", "件数", "装载率"]
    base = [240, 250, 130, 150, 200]
    k = w / float(sum(base))
    colw = [int(v * k) for v in base]
    colw[-1] = w - sum(colw[:-1])

    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        x += cw

    rows = [
        ("粤K·F2076", "城区 A1 线", "12", "86", "128%"),
        ("粤K·F2077", "城区 A2 线", "9", "52", "61%"),
        ("粤K·F2078", "城区 A3 线", "11", "74", "112%"),
        ("粤K·F3311", "县域 B1 线", "6", "40", "48%"),
        ("粤K·F3312", "县域 B2 线", "7", "33", "39%"),
        ("粤K·F3313", "县域 B3 线", "5", "58", "95%"),
        ("粤K·F5520", "城区 A1 线", "4", "22", "26%"),
        ("粤K·F5521", "城区 A2 线", "8", "61", "104%"),
        ("粤K·F5522", "县域 B1 线", "3", "18", "21%"),
    ]
    y += 44
    rowh = 60
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh],
                    fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val.endswith("%"):
                pct = int(val[:-1])
                if pct > 100:
                    col = (198, 42, 42, 255)
                    fw = "b"
                elif pct < 40:
                    col = (188, 122, 40, 255)
                    fw = "b"
            d.text((x + 12, y + 15), val, font=font(23, fw), fill=col)
            x += cw
        y += rowh
    # 列竖线只画到内容底部
    xx = 0
    for cw in colw:
        d.line([xx, 46, xx, y], fill=(210, 216, 224, 255), width=1)
        xx += cw
    d.line([w - 1, 46, w - 1, y], fill=(210, 216, 224, 255), width=1)

    ny = y + 78
    d.line([24, ny + 2, 24, ny + 40], fill=(205, 50, 50, 220), width=5)
    d.text((44, ny), "三台车超载、三台车跑空，谁也没提前发现", font=font(26, "b"), fill=(198, 42, 42, 240))
    d.text((44, ny + 40), "车装不下现场才拆，门店等车等到中午", font=font(21), fill=(150, 96, 92, 235))
    return im.crop((0, 0, w, min(h, ny + 82)))


def make_sign_sheet(seed=265, w=900, h=1120, title="门店签收单"):
    """纸质签收单：应到 / 实收 / 少货 / 破损，一堆空白和争议"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=(250, 248, 241, 255))
    for i in range(6):
        cy = 100 + i * 176
        d.ellipse([16, cy, 36, cy + 20], fill=(234, 230, 217, 255), outline=(206, 200, 186, 255))
    d.text((w / 2 + 10, 54), title, font=font(40, "b"), fill=(46, 56, 72, 255), anchor="mm")
    d.line([42, 112, w - 30, 112], fill=(140, 148, 162, 255), width=2)

    cols = [42, 176, 320, 452, 574, w - 30]
    heads = ["门店", "应到", "实收", "少货", "签收人"]
    top = 124
    d.rectangle([42, top, w - 30, top + 54], fill=(228, 231, 224, 255))
    cxc = [(cols[i] + cols[i + 1]) / 2 for i in range(len(heads))]
    for i, hd in enumerate(heads):
        fs = 22
        while font(fs, "b").getlength(hd) > (cols[i + 1] - cols[i]) - 14 and fs > 15:
            fs -= 1
        d.text((cxc[i], top + 27), hd, font=font(fs, "b"), fill=(56, 68, 86, 255), anchor="mm")

    rows = int((h - top - 120) / 72)
    for i in range(rows + 1):
        y = top + 54 + i * 72
        d.line([42, y, w - 30, y], fill=(176, 186, 198, 255), width=1)
    for cx in cols:
        d.line([cx, top, cx, top + 54 + rows * 72], fill=(176, 186, 198, 255), width=1)

    y0 = top + 54
    stores = ["城东", "城东", "城西", "城西", "城南", "城南", "城北", "城北",
              "县07", "县07", "县08", "县08"]
    for i in range(rows):
        y = y0 + i * 72 + 36
        d.text((cxc[0], y), stores[i % len(stores)], font=font(22), fill=(60, 72, 90, 225), anchor="mm")
        # 应到
        plan = rng.choice([20, 24, 30, 36, 40])
        d.text((cxc[1], y), str(plan), font=font(22), fill=(60, 72, 90, 225), anchor="mm")
        # 实收：有的打问号、有的被涂改、其余与应到一致
        short = 0
        if i in (3, 8):
            d.text((cxc[2], y), "?", font=font(24, "b"), fill=(196, 48, 48, 230), anchor="mm")
            short = None
        elif i in (5, 10):
            short = rng.randint(1, 3)
            d.text((cxc[2] - 12, y), str(plan - short), font=font(22), fill=(64, 74, 92, 230), anchor="mm")
            d.line([cxc[2] - 42, y + 14, cxc[2] + 20, y - 16], fill=(190, 60, 60, 215), width=3)
        else:
            d.text((cxc[2], y), str(plan), font=font(22), fill=(60, 72, 90, 225), anchor="mm")
        # 少货：实收对不上的才有数，打问号的写「?」
        if short is None:
            d.text((cxc[3], y), "?", font=font(23, "b"), fill=(198, 42, 42, 230), anchor="mm")
        elif short:
            d.text((cxc[3], y), str(short), font=font(22, "b"),
                   fill=(198, 42, 42, 230), anchor="mm")
        # 签收人：多数空着
        if rng.random() < 0.45:
            _scribble(d, cols[4] + 20, y + 6, rng.randint(50, 80), rng,
                      color=(58, 64, 80, 210), thick=3, gap_prob=0.2)

    d.text((54, h - 74), "少的那几件，谁签的、为什么少，现在找不出来", font=font(23, "b"),
           fill=(198, 50, 50, 230))
    # 红圈只框住「实收 / 少货」两列，不要圈整行
    for ri in (3, 8):
        ry = y0 + ri * 72
        d.ellipse([cols[2] - 8, ry + 8, cols[4] - 6, ry + 64],
                  outline=(206, 54, 54, 170), width=3)
    return im


def make_sticky(text_lines, w=260, h=260, color=(255, 232, 128), seed=9, real=False):
    """便利贴。real=False 时画成手写涂鸦（远景氛围用）；
    real=True 时写字形清晰的深棕文字（近景要让观众读出来）"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=6, fill=color + (255,))
    # 折角
    d.polygon([(w - 46, 0), (w - 1, 0), (w - 1, 46)], fill=tuple(min(255, int(c * 0.88)) for c in color) + (255,))
    if real:
        n = max(1, len(text_lines))
        fs = 34
        for line in text_lines:
            while font(fs, "b").getlength(line) > w - 52 and fs > 16:
                fs -= 2
        lh = int(fs * 1.42)
        total = lh * n
        y = int((h - total) / 2) + 4
        for line in text_lines:
            d.text((w / 2, y + lh / 2), line, font=font(fs, "b"),
                   fill=(104, 74, 26, 240), anchor="mm")
            y += lh
    else:
        y = 26
        for line in text_lines:
            _scribble(d, 24, y, rng.randint(90, w - 60), rng, color=(110, 84, 36, 210))
            y += 40
    return im.rotate(rng.uniform(-8, 8), expand=True, resample=Image.Resampling.BICUBIC)


def dof(im, radius=1.2):
    return im.filter(ImageFilter.GaussianBlur(radius)) if radius > 0 else im


def make_namecard(seed=40, w=320, h=186):
    """名片：姓名手写 + 电话 + 意向车型"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=6, fill=(252, 252, 250, 255),
                        outline=(206, 210, 216, 255), width=1)
    d.rectangle([0, 0, 6, h - 1], fill=(46, 84, 150, 255))
    _scribble(d, 30, 46, 110, rng, color=(48, 62, 88, 225), thick=3, gap_prob=0.05)
    d.text((30, 74), "销售顾问", font=font(20), fill=(120, 134, 152, 255))
    d.text((30, 108), "138****" + str(rng.randint(1000, 9999)), font=font(24, "b"), fill=(60, 76, 100, 255))
    _scribble(d, 30, 152, 150, rng, color=(150, 160, 176, 220), thick=2)
    return im


def _wrap_chars(text, n):
    return [text[i:i + n] for i in range(0, len(text), n)]


def make_phone(seed=51, w=540, h=1010, title="张先生 · 意向 CR-V", msgs=None):
    """手机聊天界面：客户消息散落在各人手机里"""
    rng = random.Random(seed)
    if msgs is None:
        msgs = [
            ("left", "我回去和家人商量一下，\n过两天给你电话"),
            ("right", "好的张哥，那我周四上午\n再联系您，车给您留着"),
            ("left", "这周有点忙，下周再说吧"),
            ("right", "行，下周二我再跟您确认"),
            ("left", "对了，白色那个配置\n还有现车吗？"),
        ]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=56, fill=(28, 30, 34, 255))
    d.rounded_rectangle([16, 16, w - 17, h - 17], radius=44, fill=(240, 241, 243, 255))
    # 状态栏 + 标题栏
    d.rectangle([16, 90, w - 17, 176], fill=(248, 248, 250, 255))
    d.text((w / 2, 134), title, font=font(28, "b"), fill=(40, 46, 56, 255), anchor="mm")
    d.text((40, 128), "‹", font=font(40, "b"), fill=(80, 90, 100, 255), anchor="lm")
    d.line([16, 176, w - 17, 176], fill=(220, 222, 226, 255), width=1)
    d.text((w / 2, 208), "10 月 12 日 下午 3:20", font=font(20), fill=(150, 156, 164, 255), anchor="mm")

    y = 246
    for side, txt in msgs:
        lines = []
        for seg in txt.split("\n"):
            lines += _wrap_chars(seg, 13)
        bw = min(400, max(text_w(l, 26) for l in lines) + 44)
        bh = 26 * 1.45 * len(lines) + 34
        if side == "left":
            x0 = 40
            d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=14, fill=(255, 255, 255, 255))
            col = (44, 50, 60, 255)
        else:
            x0 = w - 40 - bw
            d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=14, fill=(198, 231, 168, 255))
            col = (32, 44, 30, 255)
        for i, l in enumerate(lines):
            d.text((x0 + 22, y + 17 + i * 38), l, font=font(26), fill=col)
        y += bh + 26
    # 输入栏
    d.rectangle([16, h - 130, w - 17, h - 17], fill=(248, 248, 250, 255))
    d.rounded_rectangle([40, h - 108, w - 150, h - 42], radius=18, fill=(255, 255, 255, 255),
                        outline=(222, 224, 228, 255))
    d.text((62, h - 88), "输入消息…", font=font(24), fill=(158, 164, 172, 255))
    d.rounded_rectangle([w - 138, h - 108, w - 44, h - 42], radius=18, fill=(34, 148, 96, 255))
    d.text((w - 91, h - 75), "发送", font=font(24, "b"), fill=(255, 255, 255, 255), anchor="mm")
    return im


def make_follow_excel(seed=61, w=1180, h=860):
    """Excel 跟进表：漏记、逾期一片红"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "客户跟进表 2026-10 (最终版2).xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))
    cols = ["客户", "电话", "车型", "来源", "销售", "下次回访", "状态"]
    colw = [150, 190, 160, 130, 130, 210, 190]
    x = 0
    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    for c, cw in zip(cols, colw):
        d.text((x + 14, y + 10), c, font=font(24, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw
    rows = [
        ("王先生", "138****2210", "CR-V", "懂车帝", "小李", "10-08", "逾期 12 天"),
        ("李女士", "139****7788", "雅阁", "自然进店", "小张", "10-15", "逾期 5 天"),
        ("赵先生", "186****3344", "途观 L", "转介绍", "小王", "10-21", "待回访"),
        ("陈先生", "137****9021", "凯美瑞", "抖音", "小李", "", "跟进中"),
        ("刘女士", "188****4410", "探岳", "老客户", "小张", "", "已成交"),
        ("周先生", "135****6677", "帕萨特", "车展", "小王", "10-02", "逾期 18 天"),
        ("吴女士", "159****8823", "汉兰达", "懂车帝", "小李", "", "跟进中"),
        ("郑先生", "186****1199", "迈腾", "自然进店", "小张", "", "战败?"),
    ]
    y += 44
    rowh = 62
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh], fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val.startswith("逾期"):
                col = (198, 42, 42, 255)
                fw = "b"
            if val == "":
                d.text((x + 14, y + 16), "—", font=font(24), fill=(180, 186, 194, 255))
            else:
                d.text((x + 14, y + 16), val, font=font(24, fw), fill=col)
            x += cw
        y += rowh
    # 红圈 + 批注
    for cx, cy in [(w * 0.72, 46 + 44 + 62 * 0 + 30), (w * 0.72, 46 + 44 + 62 * 5 + 30)]:
        d.ellipse([cx - 100, cy - 24, cx + 60, cy + 24], outline=(205, 50, 50, 210), width=3)
    return im


def make_quote_sheet(seed=71, w=940, h=1240, title="广告工程报价单"):
    """纸质报价单：项目 / 规格 / 数量 / 单价 / 金额"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=6, fill=(251, 250, 246, 255))
    d.text((w / 2, 54), title, font=font(44, "b"), fill=(44, 54, 70, 255), anchor="mm")
    d.line([60, 96, w - 60, 96], fill=(150, 160, 176, 255), width=2)
    # 客户信息行
    d.text((60, 118), "客户：", font=font(26), fill=(70, 82, 100, 255))
    _scribble(d, 130, 136, 220, rng, color=(60, 74, 96, 220))
    d.text((560, 118), "日期：2026-10-08", font=font(26), fill=(70, 82, 100, 255))
    # 表头
    top = 186
    cols = [0, 210, 430, 560, 700, w]
    heads = ["项目", "规格", "数量", "单价", "金额"]
    d.rectangle([0, top, w - 1, top + 60], fill=(228, 234, 242, 255))
    for i, hd in enumerate(heads):
        d.text((cols[i] + 16, top + 15), hd, font=font(26, "b"), fill=(60, 72, 90, 255))
    rows = [
        ("门头底板", "3mm 铝塑板", "12 ㎡", "180", "2,160"),
        ("发光字", "不锈钢 背发光", "8 个", "260", "2,080"),
        ("LED 模组", "12V 防水", "60 个", "18", "1,080"),
        ("外协喷绘", "3.2m 幅宽", "1 项", "—", "680"),
        ("安装人工", "含吊车", "1 项", "—", "1,500"),
    ]
    y = top + 60
    rowh = 88
    for i, r in enumerate(rows):
        if i % 2 == 0:
            d.rectangle([0, y, w - 1, y + rowh], fill=(246, 248, 251, 255))
        d.line([0, y, w, y], fill=(196, 206, 220, 255), width=1)
        for j, val in enumerate(r):
            d.text((cols[j] + 16, y + 28), val, font=font(26, "r" if j > 1 else "r"), fill=(40, 52, 70, 255))
        y += rowh
    for cx in cols:
        d.line([cx, top, cx, y], fill=(196, 206, 220, 255), width=1)
    # 合计
    d.rectangle([0, y, w - 1, y + 86], fill=(232, 238, 246, 255))
    d.text((430, y + 26), "报价合计", font=font(28, "b"), fill=(40, 52, 70, 255))
    d.text((w - 160, y + 22), "7,500", font=font(34, "b"), fill=(30, 44, 66, 255))
    # 手写批注
    _scribble(d, 60, y + 150, 380, rng, color=(50, 66, 92, 215), thick=3, gap_prob=0.1)
    _scribble(d, 60, y + 200, 300, rng, color=(50, 66, 92, 215), thick=3, gap_prob=0.1)
    d.ellipse([w - 300, y + 120, w - 60, y + 210], outline=(208, 48, 48, 215), width=3)
    d.text((w - 268, y + 142), "成本 ?", font=font(34, "b"), fill=(200, 46, 46, 235))
    return im


def make_material_sheet(seed=73, w=1040, h=780):
    """Excel 料价表：同一材料好几个价，谁也说不清用哪个"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "材料价格表(旧)-2025.xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))
    cols = ["材料", "规格", "单位", "单价", "上次进价", "备注"]
    colw = [190, 240, 110, 160, 190, 150]
    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 14, y + 10), c, font=font(24, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw
    y += 44
    rows = [
        ("铝塑板", "3mm 白/灰", "㎡", "180", "168", "涨了?"),
        ("不锈钢字", "背发光", "个", "260", "245", "外协价变"),
        ("LED 模组", "12V 防水", "个", "18", "16", ""),
        ("亚克力", "5mm 透明", "㎡", "320", "?", "没记"),
        ("喷绘布", "3.2m 幅宽", "㎡", "22", "20", ""),
        ("焊条", "304", "kg", "42", "?", ""),
        ("吊车", "8 吨", "台班", "800", "760", "临时加价"),
        ("人工", "安装 2 人", "天", "600", "600", ""),
    ]
    rowh = 62
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh], fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val == "?":
                col = (198, 42, 42, 255)
                fw = "b"
            if val in ("涨了?", "没记", "外协价变"):
                col = (198, 100, 32, 255)
            d.text((x + 14, y + 16), val, font=font(24, fw), fill=col)
            x += cw
        y += rowh
    d.ellipse([190 + 42, 46 + 44 + 62 * 3 + 8, 190 + 340, 46 + 44 + 62 * 4 - 6],
              outline=(205, 50, 50, 205), width=3)
    return im


def make_folder_window(seed=91, w=1000, h=640):
    """Windows 资源管理器：一个客户一个文件夹，翻半天找不到"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    # 标题栏
    d.rectangle([0, 0, w - 1, 44], fill=(243, 243, 243, 255))
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([16 + i * 22, 16, 28 + i * 22, 28], fill=col + (255,))
    d.text((96, 10), "客户资料 - D:\\广告工程\\2026", font=font(22), fill=(70, 76, 86, 255))
    # 左侧导航
    d.rectangle([0, 44, 178, h - 26], fill=(249, 249, 251, 255))
    d.line([178, 44, 178, h - 26], fill=(228, 230, 236, 255), width=1)
    nav = ["桌面", "文档", "客户资料", "报价单", "回款明细"]
    for i, n in enumerate(nav):
        y = 62 + i * 44
        if n == "客户资料":
            d.rectangle([8, y - 6, 170, y + 30], fill=(226, 236, 252, 255))
        d.text((26, y), n, font=font(22), fill=(54, 62, 76, 255))
    # 内容区
    names = ["张记餐饮-门头", "李总-发光字", "华美地产-导视", "汽车城-围挡",
             "王工-楼顶大字", "新客户-待整理", "陈姐-喷绘", "老客户-补单"]
    x0, y0 = 206, 70
    cw, ch = 190, 118
    for i, n in enumerate(names):
        cx = x0 + (i % 4) * cw
        cy = y0 + (i // 4) * ch
        # 文件夹图标
        d.rounded_rectangle([cx + 10, cy + 14, cx + 74, cy + 30], radius=4, fill=(240, 178, 60, 255))
        d.rounded_rectangle([cx + 8, cy + 24, cx + 78, cy + 66], radius=5, fill=(255, 196, 87, 255))
        d.text((cx + 8, cy + 74), n, font=font(20), fill=(60, 68, 82, 255))
        if i < 2:
            d.text((cx + 8, cy + 96), "3 个文件 · 改了 5 版", font=font(16), fill=(150, 156, 166, 255))
    # 底部状态栏
    d.rectangle([0, h - 26, w - 1, h - 1], fill=(247, 248, 250, 255))
    d.text((12, h - 22), "8 个对象   已选 0 个", font=font(18), fill=(120, 126, 136, 255))
    return im


def make_order_excel(seed=93, w=1120, h=760):
    """Excel 台账：报价、材料、人工、杂费、利润，一堆 #REF!"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "广告工程台账 2026(最终版3).xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))
    cols = ["客户", "项目", "报价", "材料", "人工", "杂费", "利润"]
    colw = [170, 210, 140, 140, 130, 130, 200]
    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw
    rows = [
        ("张记餐饮", "门头改造", "18,000", "6,200", "? ", "1,100", "#REF!"),
        ("华美地产", "导视系统", "42,000", "15,800", "3,600", "?", "#REF!"),
        ("汽车城", "围挡喷绘", "8,600", "2,900", "900", "260", "2,340"),
        ("李总", "发光字", "12,800", "4,100", "1,200", "?", "#REF!"),
        ("王工", "楼顶大字", "26,000", "9,400", "2,800", "860", "?"),
        ("陈姐", "室内喷绘", "5,200", "1,700", "600", "180", "2,720"),
        ("老客户", "补单", "3,800", "1,200", "400", "?", "#REF!"),
    ]
    y += 44
    rowh = 62
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh], fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val.strip() in ("#REF!", "?", ""):
                col = (198, 42, 42, 255)
                fw = "b"
            d.text((x + 12, y + 16), val.strip() or "—", font=font(23, fw), fill=col)
            x += cw
        y += rowh
    d.ellipse([170 + 210 + 140 + 140 + 4, 46 + 44 + 62 * 4 + 6,
               170 + 210 + 140 + 140 + 136, 46 + 44 + 62 * 5 - 4],
              outline=(205, 50, 50, 200), width=3)
    return im


def make_asset_ledger(seed=111, w=900, h=1160, title="固定资产台账"):
    """手写固定资产台账：编号 / 名称 / 部门 / 使用人 / 状态"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=6, fill=(250, 248, 242, 255))
    d.text((w / 2, 56), title, font=font(40, "b"), fill=(48, 58, 76, 255), anchor="mm")
    d.line([40, 96, w - 40, 96], fill=(150, 162, 178, 255), width=2)
    top = 120
    cols = [0, 150, 400, 570, 700, w]
    heads = ["编号", "名称", "部门", "使用人", "状态"]
    d.rectangle([0, top, w - 1, top + 56], fill=(226, 232, 240, 255))
    for i, hd in enumerate(heads):
        d.text((cols[i] + 14, top + 14), hd, font=font(25, "b"), fill=(58, 70, 88, 255))
    rows = [
        ("A-0012", "联想 ThinkPad", "行政部", "张敏", "在用"),
        ("A-0013", "HP 打印机", "财务部", "李静", "在用"),
        ("A-0014", "投影仪", "市场部", "王强", "借出"),
        ("A-0015", "迈瑞监护仪", "设备科", "刘医生", "在用"),
        ("A-0016", "丰田 商务车", "总务", "陈师傅", "在用"),
        ("A-0017", "MacBook Pro", "设计部", "赵磊", "维修中"),
        ("A-0018", "佳能相机", "宣传科", "?", "找不到"),
        ("A-0019", "空调 3P", "会议室", "—", "在用"),
        ("A-0020", "服务器", "信息中心", "周工", "在用"),
        ("A-0021", "对讲机 x6", "保安队", "?", "账上没有"),
    ]
    y = top + 56
    rowh = 76
    for i, r in enumerate(rows):
        if i % 2 == 0:
            d.rectangle([0, y, w - 1, y + rowh], fill=(245, 247, 250, 255))
        d.line([0, y, w, y], fill=(196, 206, 220, 255), width=1)
        for j, (val, cx) in enumerate(zip(r, cols[:-1])):
            col = (44, 56, 74, 255)
            fw = "r"
            if val in ("?", "找不到", "账上没有"):
                col = (196, 46, 46, 255)
                fw = "b"
            d.text((cx + 14, y + 22), val, font=font(24, fw if j else "r"), fill=col)
        y += rowh
    for cx in cols:
        d.line([cx, top, cx, y], fill=(196, 206, 220, 255), width=1)
    # 红笔圈注 + 手写批注
    d.ellipse([cols[2] + 6, top + 56 + 76 * 6 + 6, cols[4] - 6, top + 56 + 76 * 7 - 6],
              outline=(205, 50, 50, 205), width=3)
    _scribble(d, 48, y + 56, 340, rng, color=(178, 44, 44, 215), thick=4, gap_prob=0.12)
    return im


def make_barcode_sheet(seed=113, w=880, h=560, n=6):
    """条码标签纸：一台一码"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=4, fill=(252, 252, 250, 255))
    lw, lh = (w - 60) // 2, (h - 60) // 3
    for i in range(n):
        x = 20 + (i % 2) * (lw + 20)
        y = 20 + (i // 2) * (lh + 10)
        d.rectangle([x, y, x + lw, y + lh], fill=(255, 255, 255, 255), outline=(206, 210, 216, 255))
        d.text((x + 14, y + 8), "资管易 · 固定资产", font=font(16), fill=(120, 128, 140, 255))
        # 条码
        bx = x + 16
        by = y + 36
        while bx < x + lw - 20:
            bw = rng.choice([2, 2, 3, 5])
            d.rectangle([bx, by, bx + bw - 1, by + 34], fill=(28, 32, 38, 255))
            bx += bw + rng.choice([2, 3, 4])
        d.text((x + 16, y + lh - 26), f"ZC-2026-{i + 12:04d}", font=font(20, "b"), fill=(40, 48, 60, 255))
    return im


def make_live_excel(seed=131, w=1140, h=800):
    """Excel 直播台账：场次 / 订单 / 佣金 全堆在一张表，扣库存靠手改"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "直播台账 11月(改2).xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))
    cols = ["场次", "商品", "售价", "成本", "库存", "佣金", "毛利"]
    colw = [150, 230, 130, 130, 130, 150, 220]
    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw
    rows = [
        ("11-05 晚场", "羊毛围巾", "59", "28", "-3", "?", "#REF!"),
        ("11-05 晚场", "保温杯", "89", "42", "12", "按 15%", "?"),
        ("11-08 场", "羊绒手套", "69", "35", "手改 0", "?", "#REF!"),
        ("11-08 场", "暖手宝", "49", "22", "8", "按 15%", "12"),
        ("11-12 场", "毛毯", "129", "60", "?", "固定 20", "#REF!"),
        ("11-12 场", "睡衣", "159", "78", "5", "?", "?"),
        ("11-15 场", "拖鞋", "39", "16", "-12", "按 15%", "#REF!"),
    ]
    y += 44
    rowh = 62
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh], fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val in ("#REF!", "?", "手改 0") or val.startswith("-"):
                col = (198, 42, 42, 255)
                fw = "b"
            d.text((x + 12, y + 16), val, font=font(23, fw), fill=col)
            x += cw
        y += rowh
    d.ellipse([colw[0] + colw[1] + colw[2] + colw[3] + 4, 46 + 44 + 62 * 6 + 6,
               colw[0] + colw[1] + colw[2] + colw[3] + 126, 46 + 44 + 62 * 7 - 4],
              outline=(205, 50, 50, 200), width=3)
    return im


def make_shipping_note(seed=133, w=760, h=980, title="发货单"):
    """手写发货单：单号、收件人、微信对单"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=6, fill=(251, 250, 246, 255))
    d.text((w / 2, 50), title, font=font(38, "b"), fill=(48, 58, 76, 255), anchor="mm")
    d.line([40, 86, w - 40, 86], fill=(150, 162, 178, 255), width=2)
    for i in range(9):
        y = 128 + i * 92
        d.text((44, y), f"{i + 1}.", font=font(24), fill=(120, 132, 150, 255))
        _scribble(d, 82, y + 22, rng.randint(150, 240), rng, gap_prob=0.15)
        _scribble(d, 350, y + 22, rng.randint(120, 250), rng, gap_prob=0.18)
        if rng.random() < 0.4:
            d.text((620, y + 4), "待确认", font=font(22, "b"), fill=(198, 46, 46, 230))
        d.line([40, y + 64, w - 40, y + 64], fill=(206, 214, 226, 255), width=1)
    return im


def make_stock_excel(seed=151, w=1120, h=780):
    """Excel 库存表：结存靠手改，改错一格整表全乱"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "库存表 11月(最终版).xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))
    cols = ["商品", "编码", "单位", "入库", "出库", "结存", "预警"]
    colw = [250, 160, 100, 120, 120, 170, 200]
    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw
    rows = [
        ("PP 打包带", "SP-0021", "卷", "120", "96", "24", "20"),
        ("纸箱 5 号", "SP-0033", "个", "800", "760", "40", "100"),
        ("封箱胶带", "SP-0044", "卷", "240", "?", "手改 60", "50"),
        ("珍珠棉", "SP-0052", "卷", "80", "62", "-8", "20"),
        ("气泡膜", "SP-0061", "卷", "60", "41", "19", "?"),
        ("五金合页", "SP-0077", "件", "400", "?", "#REF!", "150"),
        ("螺丝 M6", "SP-0088", "盒", "150", "128", "22", "30"),
        ("标签纸", "SP-0095", "卷", "90", "74", "16", "?"),
    ]
    y += 44
    rowh = 62
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh], fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val in ("#REF!", "?", "手改 60") or val.startswith("-"):
                col = (198, 42, 42, 255)
                fw = "b"
            d.text((x + 12, y + 16), val, font=font(23, fw), fill=col)
            x += cw
        y += rowh
    d.ellipse([250 + 160 + 100 + 120 + 120 + 4, 46 + 44 + 62 * 2 + 6,
               250 + 160 + 100 + 120 + 120 + 156, 46 + 44 + 62 * 3 - 4],
              outline=(205, 50, 50, 200), width=3)
    return im


def make_qr(seed=171, size=420, fg=(26, 30, 38), bg=(255, 255, 255), watermark=None):
    """画一个像真的二维码：三个定位角 + 时序线 + 随机模块"""
    rng = random.Random(seed)
    n = 29
    cell = size // (n + 4)
    qsize = cell * n
    im = Image.new("RGBA", (size, size), bg + (255,))
    d = ImageDraw.Draw(im)
    ox = (size - qsize) // 2
    oy = ox

    grid = [[0] * n for _ in range(n)]

    def finder(cx, cy):
        for y in range(-1, 8):
            for x in range(-1, 8):
                gx, gy = cx + x, cy + y
                if not (0 <= gx < n and 0 <= gy < n):
                    continue
                if x in (-1, 7) or y in (-1, 7):
                    grid[gy][gx] = 0
                elif x in (0, 6) or y in (0, 6):
                    grid[gy][gx] = 1
                elif 2 <= x <= 4 and 2 <= y <= 4:
                    grid[gy][gx] = 1
                else:
                    grid[gy][gx] = 0

    finder(0, 0)
    finder(n - 7, 0)
    finder(0, n - 7)

    # 时序线
    for i in range(8, n - 8):
        grid[6][i] = 1 if i % 2 == 0 else 0
        grid[i][6] = 1 if i % 2 == 0 else 0

    # 其余随机填
    for y in range(n):
        for x in range(n):
            if (x < 9 and y < 9) or (x > n - 9 and y < 9) or (x < 9 and y > n - 9):
                continue
            if x == 6 or y == 6:
                continue
            grid[y][x] = 1 if rng.random() < 0.48 else 0

    for y in range(n):
        for x in range(n):
            if grid[y][x]:
                d.rectangle([ox + x * cell, oy + y * cell,
                             ox + (x + 1) * cell - 1, oy + (y + 1) * cell - 1], fill=fg + (255,))

    if watermark:
        lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        txt = watermark
        fs = 30
        while text_w(txt, fs, "b") > size * 0.86 and fs > 14:
            fs -= 1
        cy = size / 2
        ld.rectangle([0, cy - fs, size, cy + fs * 1.2], fill=(255, 255, 255, 210))
        ld.text((size / 2, cy + fs * 0.1), txt, font=font(fs, "b"), fill=(120, 126, 138, 255), anchor="mm")
        im = Image.alpha_composite(im, lay)
    return im


def make_qr_site(seed=173, w=980, h=760):
    """在线二维码生成器：广告糊屏 + 水印 + 充值弹窗"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    # 浏览器栏
    d.rectangle([0, 0, w - 1, 62], fill=(238, 240, 244, 255))
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([18 + i * 22, 22, 32 + i * 22, 36], fill=col + (255,))
    d.rounded_rectangle([110, 14, w - 90, 48], radius=17, fill=(255, 255, 255, 255),
                        outline=(214, 218, 226, 255))
    d.text((126, 21), "www.mianfei-qrcode-zaixian.com", font=font(19), fill=(120, 128, 140, 255))
    d.text((w - 62, 20), "✕", font=font(24, "b"), fill=(150, 156, 166, 255))

    # 顶部广告条
    d.rectangle([0, 62, w - 1, 128], fill=(255, 232, 204, 255))
    d.text((w / 2, 84), "🎁 限时活动：开通会员 立减 30 元 · 广告位招租", font=font(22, "b"),
           fill=(186, 96, 22, 255), anchor="mm")
    d.rounded_rectangle([w - 150, 72, w - 24, 116], radius=8, fill=(240, 120, 40, 255))
    d.text((w - 87, 94), "立即开通", font=font(20, "b"), fill=(255, 255, 255, 255), anchor="mm")

    # 左侧表单
    d.text((44, 158), "内容", font=font(20), fill=(130, 136, 148, 255))
    d.rounded_rectangle([44, 188, 380, 232], radius=6, fill=(248, 249, 251, 255), outline=(222, 226, 233, 255))
    d.text((58, 198), "商品名称 / 链接…", font=font(20), fill=(160, 166, 176, 255))
    for i, lab in enumerate(["尺寸", "纠错等级", "颜色"]):
        y = 258 + i * 74
        d.text((44, y), lab, font=font(20), fill=(130, 136, 148, 255))
        for j in range(3):
            xx = 130 + j * 84
            act = (i == 0 and j == 1)
            d.rounded_rectangle([xx, y - 4, xx + 74, y + 30], radius=6,
                                fill=(66, 133, 244, 255) if act else (243, 245, 248, 255),
                                outline=None if act else (222, 226, 233, 255))
            d.text((xx + 37, y + 13), ["小", "中", "大"][j], font=font(17),
                   fill=(255, 255, 255) if act else (110, 118, 130), anchor="mm")
    d.rounded_rectangle([44, 500, 300, 556], radius=8, fill=(66, 133, 244, 255))
    d.text((172, 528), "生成二维码", font=font(22, "b"), fill=(255, 255, 255, 255), anchor="mm")
    d.text((44, 580), "⚠ 免费版导出图片带水印", font=font(18, "b"), fill=(206, 74, 40, 255))

    # 右侧二维码（带水印）
    qr = make_qr(175, 380, watermark="免费版 仅供预览")
    im.alpha_composite(qr, (450, 170))
    d.rounded_rectangle([450, 170, 830, 550], radius=10, outline=(226, 230, 236, 255), width=2)

    # 充值弹窗
    d.rounded_rectangle([470, 570, 940, 720], radius=12, fill=(255, 255, 255, 255),
                        outline=(240, 120, 40, 255), width=3)
    d.text((492, 588), "导出高清图需开通会员", font=font(24, "b"), fill=(60, 66, 78, 255))
    d.text((492, 626), "9.9 元 / 月 · 39 元 / 年", font=font(20), fill=(140, 146, 158, 255))
    d.rounded_rectangle([492, 664, 690, 706], radius=7, fill=(240, 120, 40, 255))
    d.text((591, 685), "去充值", font=font(20, "b"), fill=(255, 255, 255, 255), anchor="mm")
    d.text((710, 674), "以后再说", font=font(19), fill=(150, 156, 166, 255))
    return im


def make_price_tags(seed=177, w=820, h=980, n=6):
    """手写价签：歪歪扭扭，贴上去还行，但没法批量"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    names = [("纯棉毛巾", "19.9"), ("不锈钢杯", "39"), ("暖手宝", "49"),
             ("羊毛围巾", "59"), ("保温饭盒", "69"), ("棉拖鞋", "25")]
    for i in range(n):
        cw, ch = 340, 250
        x = 30 + (i % 2) * 380 + rng.randint(-10, 10)
        y = 40 + (i // 2) * 300 + rng.randint(-12, 12)
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=10, fill=(252, 250, 244, 255),
                             outline=(208, 202, 190, 255), width=2)
        nm, pr = names[i]
        cd.text((28, 34), nm, font=font(34, "b"), fill=(52, 60, 74, 255))
        cd.text((28, 96), "¥ " + pr, font=font(64, "b"), fill=(196, 58, 46, 255))
        _scribble(cd, 30, 190, rng.randint(120, 200), rng, color=(120, 130, 146, 220), thick=2)
        if i % 3 == 0:
            cd.text((cw - 96, 30), "手写", font=font(20), fill=(196, 120, 40, 200))
        im.alpha_composite(card.rotate(rng.uniform(-6, 6), expand=False,
                                       resample=Image.Resampling.BICUBIC), (x, y))
    return im


def make_label_sheet(seed=179, w=900, h=1100, cols=3, rows=5):
    """打印出来的标签纸：行列对不齐、有几个歪了"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    cw, ch = w // cols, h // rows
    for r_ in range(rows):
        for c_ in range(cols):
            x, y = c_ * cw, r_ * ch
            d.rectangle([x + 1, y + 1, x + cw - 2, y + ch - 2], outline=(224, 228, 234, 255), width=1)
            bad = rng.random() < 0.28
            dx = rng.randint(-8, 8) if bad else 0
            dy = rng.randint(-6, 6) if bad else 0
            qs = min(cw, ch) - 78
            qr = make_qr(seed + r_ * 10 + c_, qs, fg=(30, 34, 42))
            if bad:
                qr = qr.filter(ImageFilter.GaussianBlur(1.6))
            im.alpha_composite(qr, (x + (cw - qs) // 2 + dx, y + 20 + dy))
            d.text((x + cw / 2, y + ch - 34), f"SP-{r_ * cols + c_ + 21:04d}", font=font(19, "b"),
                   fill=(70, 78, 92, 255), anchor="mm")
    return im


def make_drone_schedule(seed=201, w=1140, h=780):
    """Excel 排期表：同一台机的日期被两个客户重叠，撞期没人发现"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, w - 1, 46], fill=(33, 115, 70, 255))
    d.text((16, 8), "无人机租期排期 (改4).xlsx", font=font(26, "b"), fill=(255, 255, 255, 255))
    cols = ["设备SN", "机型", "客户", "起租", "归还", "押金", "状态"]
    base = [190, 190, 200, 130, 130, 130, 170]
    k = w / float(sum(base))
    colw = [int(v * k) for v in base]
    colw[-1] = w - sum(colw[:-1])
    y = 46
    d.rectangle([0, y, w - 1, y + 44], fill=(235, 241, 246, 255))
    x = 0
    for c, cw in zip(cols, colw):
        d.text((x + 12, y + 10), c, font=font(23, "b"), fill=(54, 68, 86, 255))
        d.line([x, y, x, h], fill=(210, 216, 224, 255), width=1)
        x += cw
    rows = [
        ("SN-3A7F21", "Mavic 3E", "中建八局", "11-20", "11-24", "8000", "已归还"),
        ("SN-3A7F21", "Mavic 3E", "华测测绘", "11-22", "11-26", "8000", "在租"),
        ("SN-5C11D8", "M300 RTK", "电力巡检", "11-21", "11-28", "20000", "在租"),
        ("SN-5C11D8", "M300 RTK", "某影视公司", "11-25", "11-30", "?", "待确认"),
        ("SN-9B33E0", "Matrice 350", "农科院", "11-18", "11-22", "", "维修中"),
        ("SN-9B33E0", "Matrice 350", "植保队", "11-19", "11-25", "15000", "在租"),
        ("SN-2D88A4", "Mavic 3T", "消防支队", "11-23", "11-27", "9000", "在租"),
    ]
    y += 44
    rowh = 62
    for i, r in enumerate(rows):
        d.rectangle([0, y, w - 1, y + rowh], fill=(247, 250, 252, 255) if i % 2 == 0 else (255, 255, 255, 255))
        d.line([0, y, w, y], fill=(214, 220, 228, 255), width=1)
        x = 0
        for j, (val, cw) in enumerate(zip(r, colw)):
            col = (34, 46, 60, 255)
            fw = "r"
            if val in ("?", "维修中", "") or val == "在同一天":
                col = (198, 42, 42, 255)
                fw = "b"
            d.text((x + 12, y + 16), val or "—", font=font(23, fw), fill=col)
            x += cw
        y += rowh
    # 红框圈出前两行的租期重叠
    rx0 = colw[0] + colw[1] + colw[2] + 2
    d.rectangle([rx0, 46 + 44 + 4, w - colw[6] - 6, 46 + 44 + 62 * 2 - 4],
                outline=(205, 50, 50, 210), width=3)
    # 批注放在表格下方，不压数据
    ny = 46 + 44 + 62 * len(rows) + 26
    d.line([24, ny + 4, 24, ny + 44], fill=(205, 50, 50, 220), width=5)
    d.text((44, ny), "同一台机，两单重叠 2 天", font=font(28, "b"), fill=(198, 42, 42, 240))
    d.text((44, ny + 42), "排表的人没看出来，出库那天才发现", font=font(22), fill=(150, 96, 92, 235))
    return im


def make_contract(seed=203, w=820, h=1120, title="无人机租赁合同"):
    """纸质租赁合同：签字栏空着、划痕条款手写补一句"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=4, fill=(252, 251, 247, 255))
    d.text((w / 2, 52), title, font=font(38, "b"), fill=(44, 54, 70, 255), anchor="mm")
    d.line([48, 92, w - 48, 92], fill=(150, 160, 176, 255), width=2)
    # 条款
    for i in range(7):
        y = 122 + i * 74
        d.text((48, y), f"{i + 1}.", font=font(22), fill=(120, 132, 150, 255))
        _scribble(d, 82, y + 20, rng.randint(320, 520), rng, color=(96, 106, 124, 200), thick=2, gap_prob=0.2)
        if rng.random() < 0.5:
            _scribble(d, 82, y + 48, rng.randint(200, 460), rng, color=(96, 106, 124, 180), thick=2, gap_prob=0.22)
    # 手写补充条款
    y0 = 122 + 7 * 74 + 6
    d.text((48, y0 - 30), "补充：", font=font(24, "b"), fill=(60, 70, 86, 255))
    _scribble(d, 118, y0 + 4, 470, rng, color=(178, 44, 44, 225), thick=4, gap_prob=0.1)
    _scribble(d, 118, y0 + 44, 380, rng, color=(178, 44, 44, 225), thick=4, gap_prob=0.12)
    # 签字栏
    sy = h - 250
    d.line([48, sy, w - 48, sy], fill=(180, 190, 206, 255), width=1)
    for i, lab in enumerate(["出租方", "承租方"]):
        x = 60 + i * 380
        d.text((x, sy + 34), lab, font=font(24), fill=(110, 120, 136, 255))
        d.line([x, sy + 118, x + 250, sy + 118], fill=(150, 160, 176, 255), width=1)
        if i == 1:
            d.text((x + 60, sy + 78), "（没签）", font=font(26, "b"), fill=(198, 46, 46, 235))
    return im


def make_battery_tags(seed=205, w=780, h=620, n=8):
    """电池标签：循环次数、健康度全靠手写，糊的"""
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols, rows = 2, 4
    cw, ch = w // cols, h // rows
    for i in range(n):
        x = (i % cols) * cw
        y = (i // cols) * ch
        d.rounded_rectangle([x + 10, y + 10, x + cw - 10, y + ch - 10], radius=8,
                            fill=(250, 250, 246, 255), outline=(206, 210, 218, 255), width=2)
        d.text((x + 28, y + 26), f"TB-{60 + i}", font=font(26, "b"), fill=(44, 54, 70, 255))
        cyc = rng.choice(["循环 ?", "循环 138", "循环 92", "循环 210", "循环 ?", "循环 46", "循环 173", "循环 ?"])
        d.text((x + 28, y + 66), cyc, font=font(24, "b" if "?" in cyc else "r"),
               fill=(198, 42, 42, 235) if "?" in cyc else (70, 80, 96, 255))
        health = rng.choice(["健康度 ??", "健康度 92%", "健康度 78%", "健康度 61%",
                             "健康度 ?", "健康度 96%", "健康度 74%", "健康度 ?"])
        d.text((x + 28, y + 102), health, font=font(24, "b" if "?" in health else "r"),
               fill=(198, 42, 42, 235) if "?" in health else (70, 80, 96, 255))
        if i % 3 == 0:
            _scribble(d, x + 28, y + 140, rng.randint(100, 200), rng,
                      color=(160, 120, 60, 210), thick=2, gap_prob=0.2)
    return im


def gradient_overlay(w, h, c1, c2, vertical=True):
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(h if vertical else w):
        t = i / (h if vertical else w)
        a = int(255 * t)
        col = (c1[0], c1[1], c1[2], int(a * c1[3])) if len(c1) > 3 else (c1[0], c1[1], c1[2], a)
        if vertical:
            d.line([(0, i), (w, i)], fill=col)
        else:
            d.line([(i, 0), (i, h)], fill=col)
    return ov
