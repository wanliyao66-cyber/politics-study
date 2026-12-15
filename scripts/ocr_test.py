# -*- coding: utf-8 -*-
"""RapidOCR 单页识别测试：输出带坐标文本行与置信度。"""
import sys, time
sys.stdout.reconfigure(encoding="utf-8")
from rapidocr_onnxruntime import RapidOCR

img = sys.argv[1] if len(sys.argv) > 1 else r"E:\工作台\考研刷题网站\temp\sample_p01.jpeg"
engine = RapidOCR()
t0 = time.time()
result, elapse = engine(img)
print("ELAPSE", elapse, "TIME", round(time.time() - t0, 2), "LINES", len(result) if result else 0)
if result:
    for box, text, score in result:
        xs = [p[0] for p in box]; ys = [p[1] for p in box]
        print("y=%4d x=%4d s=%.3f | %s" % (min(ys), min(xs), score, text))
