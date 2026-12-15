# -*- coding: utf-8 -*-
"""导出 PDF 文字层到 temp/text_*.txt，便于人工/程序分析排版。"""
import os, glob
import pymupdf as fitz

BASE = r"E:\工作台\考研刷题网站"
TEMP = os.path.join(BASE, "temp")

def main():
    for p in sorted(glob.glob(os.path.join(BASE, "*.pdf"))):
        name = os.path.splitext(os.path.basename(p))[0]
        doc = fitz.open(p)
        parts = []
        for i, page in enumerate(doc):
            parts.append("\n========== PAGE %d ==========\n" % (i + 1))
            parts.append(page.get_text("text"))
        doc.close()
        out = os.path.join(TEMP, "text_%s.txt" % ("answer" if "解析" in name else "paper"))
        with open(out, "w", encoding="utf-8") as f:
            f.write("".join(parts))
        print("WROTE", out, os.path.getsize(out))

if __name__ == "__main__":
    main()
