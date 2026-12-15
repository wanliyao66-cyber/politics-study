# -*- coding: utf-8 -*-
"""
patch_ocr.py —— 针对超大行距缺口的定向二次识别
refine_ocr.py 处理常规漏行；本脚本处理「整题开头行 + 题号行」一起漏检的大缺口。
区域由 讲义/题号连续性校验 结果定位，仅把二次识别出的原图真实文字合并进 OCR 行缓存，
不推测、不编造任何文本。
"""
import os, json, sys, re, difflib
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

BASE = r"E:\工作台\考研刷题网站"
TEMP = os.path.join(BASE, "temp")
OCR_JSON = os.path.join(TEMP, "ocr_lines.json")
PAGE_IMG = os.path.join(TEMP, "page_images")
CROPS = os.path.join(TEMP, "refine_crops")

# (页, 裁剪 y0, 裁剪 y1, 说明) —— 依据 temp/match_log.json 中缺号与 OCR 行距定位
TARGETS = [
    ("p15", 1340, 1495, "卷二第 27 题题号行"),
    ("p16", 1760, 1930, "卷二第 33 题题号行"),
    ("p26", 1550, 1712, "卷三第 32 题题号行"),
]

def similar(a, b):
    """仅当两段文本几乎逐字相同才判为重复（字符集重合率会误伤中文长句）。"""
    a, b = a.strip(), b.strip()
    if a == b: return True
    if not a or not b: return False
    if abs(len(a) - len(b)) / max(len(a), len(b)) > 0.35: return False
    return difflib.SequenceMatcher(None, a, b).ratio() > 0.82

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(CROPS, exist_ok=True)
    data = json.load(open(OCR_JSON, encoding="utf-8"))
    engine = RapidOCR()
    total = 0
    for pg, y0, y1, why in TARGETS:
        im = Image.open(os.path.join(PAGE_IMG, pg + ".jpg")).convert("RGB")
        crop = im.crop((0, y0, im.width, y1))
        cp = os.path.join(CROPS, "patch_%s.png" % pg)
        crop.save(cp)
        res, _ = engine(cp)
        lines = data[pg]["lines"]
        added = []
        if res:
            for box, text, score in res:
                gy0 = min(p[1] for p in box) + y0
                gy1 = max(p[1] for p in box) + y0
                gx0 = min(p[0] for p in box)
                gx1 = max(p[0] for p in box)
                if score < 0.60: continue
                t = text.strip()
                if any(similar(t, l["text"]) for l in lines + added): continue
                # 只接受落在缺口内的行（排除上下锚点重复行）
                if gy0 <= y0 + 12 or gy1 >= y1 - 5: continue
                added.append({"x": round(gx0, 1), "y": round(gy0, 1),
                              "x2": round(gx1, 1), "y2": round(gy1, 1),
                              "text": t, "score": round(float(score), 4), "refined": True})
        if added:
            lines.extend(added)
            lines.sort(key=lambda a: (a["y"], a["x"]))
            data[pg]["lines"] = lines
            total += len(added)
        print("%s (%s): 补回 %d 行" % (pg, why, len(added)), flush=True)
        for a in added: print("   ", a["y"], a["text"][:90], flush=True)
    with open(OCR_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("=== 定向补识完成，共 %d 行 ===" % total, flush=True)

if __name__ == "__main__":
    main()
