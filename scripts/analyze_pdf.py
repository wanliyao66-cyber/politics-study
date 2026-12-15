# -*- coding: utf-8 -*-
"""PDF 结构分析：页数、文字层、图片、字体、排版概览。仅分析，不修改原文件。"""
import os, sys, json, glob
import pymupdf as fitz

BASE = r"E:\工作台\考研刷题网站"
OUT = os.path.join(BASE, "temp", "pdf_analysis.json")

def analyze(path):
    doc = fitz.open(path)
    info = {
        "file": os.path.basename(path),
        "size_bytes": os.path.getsize(path),
        "page_count": doc.page_count,
        "metadata": doc.metadata,
        "pages": []
    }
    total_text = 0
    total_images = 0
    for i, page in enumerate(doc):
        txt = page.get_text("text")
        imgs = page.get_images(full=True)
        d = page.get_text("dict")
        fonts = set()
        sizes = []
        for b in d.get("blocks", []):
            if b.get("type") == 0:
                for l in b.get("lines", []):
                    for s in l.get("spans", []):
                        fonts.add(s.get("font", ""))
                        sizes.append(round(s.get("size", 0), 1))
        total_text += len(txt)
        total_images += len(imgs)
        info["pages"].append({
            "page": i + 1,
            "width": round(page.rect.width, 1),
            "height": round(page.rect.height, 1),
            "chars": len(txt),
            "images": len(imgs),
            "fonts": sorted(fonts),
            "size_range": [min(sizes), max(sizes)] if sizes else [],
            "head": txt[:300].replace("\n", "\\n"),
        })
    info["total_chars"] = total_text
    info["total_images"] = total_images
    doc.close()
    return info

def main():
    pdfs = sorted(glob.glob(os.path.join(BASE, "*.pdf")))
    results = []
    for p in pdfs:
        print("ANALYZING:", os.path.basename(p), flush=True)
        r = analyze(p)
        results.append(r)
        print("  pages=%d chars=%d images=%d" % (r["page_count"], r["total_chars"], r["total_images"]), flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print("SAVED:", OUT)

if __name__ == "__main__":
    main()
