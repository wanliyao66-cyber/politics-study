# -*- coding: utf-8 -*-
"""
refine_ocr.py —— 漏行补识（第二阶段增强）
RapidOCR 检测阶段偶发漏检整行。本脚本对每页「行距异常」区间裁剪后二次识别，
仅把确实存在于原图中的行补回 temp/ocr_lines.json，不生成、不推测任何文字。
"""
import os, json, glob, io, time, sys
import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

BASE = r"E:\工作台\考研刷题网站"
TEMP = os.path.join(BASE, "temp")
OCR_JSON = os.path.join(TEMP, "ocr_lines.json")
PAGE_IMG = os.path.join(TEMP, "page_images")
CROPS = os.path.join(TEMP, "refine_crops")


def similar(a, b):
    a, b = a.strip(), b.strip()
    if a == b: return True
    if not a or not b: return False
    # 简单字符重合率
    sa, sb = set(a), set(b)
    return len(sa & sb) / max(1, min(len(sa), len(sb))) > 0.85


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(CROPS, exist_ok=True)
    data = json.load(open(OCR_JSON, encoding="utf-8"))
    engine = RapidOCR()
    total_added = 0

    for key in sorted(data.keys(), key=lambda k: int(k[1:])):
        page = int(key[1:])
        lines = data[key]["lines"]
        path = os.path.join(PAGE_IMG, "p%02d.jpg" % page)
        if not os.path.exists(path):
            print("缺图", path); continue
        img = Image.open(path).convert("RGB")
        W, H = img.size

        # 行距中位数（仅取同页、y 递增的相邻行）
        gaps = []
        for i in range(1, len(lines)):
            d = lines[i]["y"] - lines[i - 1]["y"]
            if 10 < d < 400: gaps.append(d)
        gaps.sort()
        med = gaps[len(gaps) // 2] if gaps else 70

        # 找出异常间隔
        holes = []
        for i in range(1, len(lines)):
            prev, nxt = lines[i - 1], lines[i]
            if nxt["y"] - prev["y"] > med * 1.75:
                holes.append((prev, nxt))
        if not holes:
            print(key, "无漏行区间"); continue

        added = []
        for k, (prev, nxt) in enumerate(holes):
            y0 = max(0, int(prev["y"] - med * 0.35))
            y1 = min(H, int(nxt["y2"] + med * 0.35))
            if y1 - y0 < 25: continue
            crop = img.crop((0, y0, W, y1))
            cp = os.path.join(CROPS, "%s_%d.png" % (key, k))
            crop.save(cp)
            res, _ = engine(cp)
            if not res: continue
            for box, text, score in res:
                ys = [p[1] for p in box]; xs = [p[0] for p in box]
                gy0, gy1 = min(ys) + y0, max(ys) + y0
                # 仅保留落在缺口内部、且不在锚点行范围内的行
                if gy0 < prev["y"] + med * 0.45: continue
                if gy1 > nxt["y"] - med * 0.25: continue
                if score < 0.60: continue
                t = text.strip()
                if any(similar(t, l["text"]) for l in lines + added): continue
                added.append({"x": round(min(xs), 1), "y": round(gy0, 1),
                              "x2": round(max(xs), 1), "y2": round(gy1, 1),
                              "text": t, "score": round(float(score), 4),
                              "refined": True})
        if added:
            lines.extend(added)
            lines.sort(key=lambda a: (a["y"], a["x"]))
            data[key]["lines"] = lines
            with open(OCR_JSON, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            total_added += len(added)
        print("%s: 缺口 %d 处, 补回 %d 行" % (key, len(holes), len(added)), flush=True)

    print("=== 补识完成，共补回 %d 行 ===" % total_added, flush=True)


if __name__ == "__main__":
    main()
