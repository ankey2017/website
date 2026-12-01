# -*- coding: utf-8 -*-
"""
给物管通软件截图加红色标注框 + 序号徽标。
坐标按 1080x640 的预览坐标系给出，脚本按原图宽度自动缩放。
"""
import os
from PIL import Image, ImageDraw, ImageFont

SRC = r"E:\vscode\zhouji\webHome\assets\img\estatePilot"
DST = r"E:\vscode\zhouji\webHome\output\estatePilot-manual\stage2\images"
BASE_W = 1080.0

RED = (229, 30, 30)
WHITE = (255, 255, 255)
FONT_PATH = r"C:\Windows\Fonts\msyhbd.ttc"

# 文件名 -> [(x1,y1,x2,y2), ...]  预览坐标（1080 宽）
ANN = {
    "home.png": [
        (208, 143, 1046, 320),   # 1 六张指标卡
        (208, 340, 648, 612),    # 2 待催缴清单
        (660, 340, 1046, 612),   # 3 待处理工单
        (960, 90, 1048, 122, "lb"),    # 4 右上快捷按钮
    ],
    "fangwuda.png": [
        (203, 146, 332, 178, "rb"),    # 1 房屋档案/业主档案 标签
        (200, 188, 1056, 250),   # 2 筛选区
        (972, 90, 1050, 122, "lb"),    # 3 新增房屋
        (930, 305, 1046, 336, "rt"),   # 4 行操作
    ],
    "xinzfw.png": [
        (332, 118, 748, 228),    # 1 楼栋/单元/房号/面积
        (332, 232, 748, 298),    # 2 房屋性质/房屋状态
        (332, 302, 748, 356),    # 3 交付日期
        (692, 470, 748, 502, "lb"),    # 4 保存
    ],
    "wuyejf.png": [
        (203, 146, 352, 178),    # 1 收费台账/欠费催缴
        (890, 90, 968, 122),     # 2 生成应收
        (972, 90, 1050, 122),    # 3 收费登记
        (203, 322, 1046, 378),   # 4 汇总卡
    ],
    "xuanfecs.png": [
        (203, 268, 1046, 322),   # 1 欠费统计
        (203, 340, 1046, 370),   # 2 催缴提醒说明
        (203, 392, 1046, 612),   # 3 欠费清单
    ],
    "wuyejf2.png": [
        (252, 150, 822, 242),    # 1 房屋/项目/期间
        (252, 252, 822, 304),    # 2 应收/实收
        (252, 312, 822, 364),    # 3 方式/日期
        (745, 454, 822, 484, "lb"),    # 4 保存收费
    ],
    "djcs.png": [
        (334, 134, 756, 200),    # 1 业主信息条
        (334, 198, 756, 248),    # 2 催缴方式
        (334, 254, 756, 346),    # 3 沟通记录
        (672, 410, 756, 448, "lb"),    # 4 登记催缴
    ],
    "baoxgd.png": [
        (200, 146, 552, 178),    # 1 状态标签
        (200, 188, 1056, 250),   # 2 筛选
        (992, 312, 1048, 340, "rt"),   # 3 行操作
        (966, 90, 1050, 122, "lb"),    # 4 登记报修
    ],
    "baoxgd2.png": [
        (250, 143, 824, 184),    # 1 报修房号/公共区域
        (250, 196, 824, 240),    # 2 类型/紧急程度
        (250, 302, 824, 392),    # 3 报修内容
        (250, 398, 405, 460),    # 4 现场照片
    ],
    "tingcgl.png": [
        (203, 146, 1046, 182),   # 1 到期提醒
        (896, 90, 972, 122, "lb"),     # 2 登记车辆
        (972, 90, 1050, 122, "rb"),    # 3 新增车位
        (203, 350, 1046, 392),   # 4 车位台账
    ],
    "xizcw.png": [
        (332, 112, 748, 166),    # 1 编号/类型
        (332, 170, 748, 220),    # 2 区域/绑定房屋
        (332, 222, 748, 272),    # 3 月租金/状态
        (692, 414, 748, 448, "lb"),   # 4 保存
    ],
    "dengjcl.png": [
        (250, 126, 824, 176),    # 1 车牌/车主
        (250, 182, 570, 230),    # 2 联系电话
        (250, 236, 824, 286),    # 3 绑定车位/房屋
        (250, 290, 570, 338),    # 4 到期日
    ],
    "fangkdj.png": [
        (548, 171, 671, 201),    # 1 状态筛选
        (796, 293, 848, 318),    # 2 在场标记
        (930, 296, 1002, 320),   # 3 登记离开
        (972, 90, 1050, 122, "lb"),  # 4 访客登记
    ],
    "fangkdj2.png": [
        (250, 140, 824, 188),    # 1 姓名/电话
        (250, 194, 824, 244),    # 2 来访房号/业主
        (250, 252, 824, 302),    # 3 进出时间
        (250, 310, 824, 398),    # 4 来访事由
    ],
    "tongzgg.png": [
        (408, 188, 522, 222),    # 1 类型筛选
        (543, 228, 782, 272),    # 2 生效/失效日期
        (843, 292, 902, 342),    # 3 状态
        (200, 228, 400, 342),    # 4 标题列表
    ],
    "tongzgg2.png": [
        (250, 113, 824, 162),    # 1 标题
        (250, 172, 824, 218),    # 2 类型/生效日期
        (250, 226, 824, 272),    # 3 失效日期
        (250, 276, 824, 432),    # 4 正文
    ],
    "tongjbb.png": [
        (203, 152, 900, 202),    # 1 统计条件
        (203, 228, 400, 258),    # 2 三个页签
        (203, 262, 1046, 312),   # 3 汇总卡
        (203, 332, 1046, 452),   # 4 分组明细
    ],
    "zanghaogl.png": [
        (352, 252, 420, 348),    # 1 角色
        (466, 252, 622, 348),    # 2 可访问页面
        (1012, 252, 1050, 348),  # 3 停用
        (972, 90, 1050, 122),    # 4 新增账号
    ],
    "xitongsj.png": [
        (203, 146, 562, 178),    # 1 五个页签
        (212, 188, 692, 424),    # 2 基础参数
        (702, 192, 1046, 352),   # 3 运行信息
        (612, 418, 692, 450),    # 4 保存设置
    ],
    "caozrj.png": [
        (203, 146, 1004, 202),   # 1 筛选
        (203, 262, 1046, 552),   # 2 日志
        (203, 578, 508, 602),    # 3 保留期限
    ],
    "shoujtj.png": [
        (203, 148, 1046, 202),   # 1 收支汇总
        (408, 222, 722, 268),    # 2 类型/分类
        (972, 90, 1050, 122),    # 3 新增收支
        (462, 328, 748, 424),    # 4 金额/往来单位
    ],
    "shoujtj2.png": [
        (332, 118, 748, 168),    # 1 日期/类型
        (332, 174, 748, 224),    # 2 分类/金额
        (332, 228, 748, 278),    # 3 往来单位/经办人
        (332, 282, 748, 356),    # 4 备注
    ],
}


def font(size):
    for p in (FONT_PATH, r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\arialbd.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def badge(draw, cx, cy, r, n, f):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=max(2, int(r * 0.16)))
    t = str(n)
    bb = draw.textbbox((0, 0), t, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), t, fill=WHITE, font=f)


def main():
    os.makedirs(DST, exist_ok=True)
    total = 0
    for name, boxes in ANN.items():
        src = os.path.join(SRC, name)
        im = Image.open(src).convert("RGB")
        k = im.width / BASE_W
        d = ImageDraw.Draw(im)
        lw = max(4, int(round(3 * k)))
        r = int(round(13 * k))
        br = int(round(16 * k))          # 徽标半径
        f = font(int(round(20 * k)))
        for i, item in enumerate(boxes, start=1):
            x1, y1, x2, y2 = item[:4]
            pos = item[4] if len(item) > 4 else "lt"
            b = [x1 * k, y1 * k, x2 * k, y2 * k]
            d.rounded_rectangle(b, radius=r, outline=RED, width=lw)
            # 徽标整体落在框外，避免遮挡界面文字
            off = br * 0.55
            if pos == "lt":
                cx, cy = b[0] - off, b[1] - off
            elif pos == "rt":
                cx, cy = b[2] + off, b[1] - off
            elif pos == "lb":
                cx, cy = b[0] - off, b[3] + off
            else:  # rb
                cx, cy = b[2] + off, b[3] + off
            # 贴边修正，保证徽标不出图
            cx = min(max(cx, br + 2), im.width - br - 2)
            cy = min(max(cy, br + 2), im.height - br - 2)
            badge(d, cx, cy, br, i, f)
        out = os.path.join(DST, name)
        im.save(out, "PNG", optimize=True)
        total += 1
        print("annotated", name, len(boxes))
    print("done", total)


if __name__ == "__main__":
    main()
