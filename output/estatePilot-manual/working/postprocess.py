# -*- coding: utf-8 -*-
"""docx 收尾处理：
1) 含图片的段落 keep_with_next —— 图与图注不分页
2) 标题段落 keep_with_next —— 标题不落在页尾
3) 统一图片宽度上限，避免单张图占满一页
"""
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm

MAX_W_CM = 14.4


def has_drawing(p):
    return p._p.find(".//" + qn("w:drawing")) is not None


def is_heading(p):
    name = (p.style.name or "") if p.style is not None else ""
    return name.startswith("Heading") or name.startswith("标题")


def resize_pictures(doc, max_w_cm=MAX_W_CM):
    """把超过 max_w_cm 的图片按比例缩到这个宽度。"""
    from docx.image.image import Image as DocxImage
    changed = 0
    for inline in doc.inline_shapes:
        w_cm = inline.width.cm
        if w_cm > max_w_cm + 0.01:
            ratio = max_w_cm / w_cm
            inline.height = Cm(inline.height.cm * ratio)
            inline.width = Cm(max_w_cm)
            changed += 1
    return changed


def main(path):
    doc = Document(path)

    n_img = 0
    n_head = 0
    for p in doc.paragraphs:
        if has_drawing(p):
            p.paragraph_format.keep_with_next = True
            n_img += 1
        elif is_heading(p):
            p.paragraph_format.keep_with_next = True
            n_head += 1

    # 表格里的图片段落也处理一下
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if has_drawing(p):
                        p.paragraph_format.keep_with_next = True

    n_resized = resize_pictures(doc)

    doc.save(path)
    print(f"keep_with_next: images={n_img} headings={n_head} resized={n_resized}")
    print("saved", path)


if __name__ == "__main__":
    main(sys.argv[1])
