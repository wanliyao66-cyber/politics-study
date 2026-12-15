# -*- coding: utf-8 -*-
"""
extract_pdf.py —— PDF 原始内容提取（第一阶段）
职责：
  A. 从《解析高清》PDF 的文字层提取「答案 + 解析/参考答案」→ temp/answers_raw.json
  B. 从《试卷》PDF（纯扫描图片版）导出页面图 → temp/page_images/、assets/images/
  C. 用 RapidOCR（中文 OCR，onnxruntime）逐页识别 → temp/ocr_lines.json（带坐标与置信度，可断点续跑）

不修改任何原始 PDF。
用法： python extract_pdf.py [--ocr-only] [--answers-only]
"""
import os, re, sys, json, glob, argparse, time
import pymupdf as fitz

BASE = r"E:\工作台\考研刷题网站"
TEMP = os.path.join(BASE, "temp")
PAGE_IMG = os.path.join(TEMP, "page_images")
ASSET_IMG = os.path.join(BASE, "assets", "images")
OCR_JSON = os.path.join(TEMP, "ocr_lines.json")
ANSWERS_JSON = os.path.join(TEMP, "answers_raw.json")

ANSWER_PDF = os.path.join(BASE, "27肖秀荣四套卷【解析高清】.pdf")
PAPER_PDF = os.path.join(BASE, "27肖秀荣四套卷【试卷】(1).pdf")

# ---------- 套卷分段（解析 PDF 40 页，依据页眉确认） ----------
ANSWER_PAPER_RANGES = {1: (1, 9), 2: (10, 20), 3: (21, 30), 4: (31, 40)}

# 页眉/页脚噪声行（解析 PDF 文字层）
NOISE_PATTERNS = [
    r"^2027\s*考研政治终极预测", r"^2027考研政治终极预测", r"^套卷\s*$",
    r"^考研政治终极预测\s*4\s*套卷", r"^2027\s*考研政治终极预测\s*4\s*套卷",
    r"^亏研政治", r"^2021\s*考研政治咨询", r'^["“]?V\s+AN', r"^\s*$",
    r"^简析\s*$", r"^\d{1,3}\s*$",
]

def is_noise(line):
    s = line.strip()
    for p in NOISE_PATTERNS:
        if re.match(p, s):
            return True
    return False

def extract_answers():
    """按页→套卷→题号 提取答案与解析全文。"""
    doc = fitz.open(ANSWER_PDF)
    pages = {}
    for i, page in enumerate(doc):
        pages[i + 1] = page.get_text("text")
    doc.close()

    out = {}
    for paper_no, (p_start, p_end) in ANSWER_PAPER_RANGES.items():
        # 构造带页码的行（供题块记录来源页码）
        lines = []
        for pn in range(p_start, p_end + 1):
            for ln in pages.get(pn, "").splitlines():
                if not is_noise(ln):
                    lines.append({"text": ln.rstrip(), "page": pn})

        # 按题号切块：形如 "1." / "4.答案 C" / "37.参考答案(1)..." / "38. 参考答案..."
        blocks = []
        cur = None
        qre = re.compile(r"^\s*(\d{1,2})\s*[.．]\s*(.*)$")
        for item in lines:
            m = qre.match(item["text"])
            if m and 1 <= int(m.group(1)) <= 38:
                if cur:
                    blocks.append(cur)
                cur = {"no": int(m.group(1)), "page": item["page"],
                       "first": m.group(2).strip(), "lines": []}
            elif cur:
                cur["lines"].append(item["text"])
        if cur:
            blocks.append(cur)

        qs = {}
        for b in blocks:
            no = b["no"]
            first = b["first"]
            body_lines = b["lines"]
            answer = ""
            # 情形1: "4.答案 C" / "2.答案 B"
            ma = re.match(r"^答案\s*[:：]?\s*([A-Da-d]{1,4})\s*$", first)
            # 情形2: 首行即答案字母；或首行空、下一行是答案字母
            bare = re.fullmatch(r"[(（]?\s*([A-Da-d]{1,4})\s*[)）]?", first.strip())
            nxt_bare = re.fullmatch(r"\s*[(（]?\s*([A-Da-d]{1,4})\s*[)）]?\s*", body_lines[0]) if body_lines else None
            if ma:
                answer = ma.group(1).upper()
            elif bare:
                answer = bare.group(1).upper()
            elif first == "" and nxt_bare:
                answer = nxt_bare.group(1).upper()
                body_lines.pop(0)
            elif re.match(r"^参考答案", first):
                answer = ""  # 主观题
                body_lines = [first] + body_lines
            else:
                # 主观题首行可能是 "(1)..." 等参考答案正文
                answer = ""
                if first:
                    body_lines = [first] + body_lines

            # 清理页眉残留（正文中可能夹带）
            cleaned = [l for l in body_lines if not is_noise(l)]
            analysis = "\n".join(cleaned).strip()
            # 合并 PDF 换行：中文行末直接拼接，英文/数字间保留空格
            analysis = join_pdf_lines(analysis)
            qs[str(no)] = {
                "no": no,
                "answer": answer,
                "analysis": analysis,
                "source_pdf": os.path.basename(ANSWER_PDF),
                "source_page": b["page"],
            }
        out[str(paper_no)] = {"paper": paper_no, "questions": qs,
                              "page_range": [p_start, p_end]}
        print("解析PDF 套卷%d: 提取 %d 题 (页码 %d-%d)" % (paper_no, len(qs), p_start, p_end), flush=True)

    with open(ANSWERS_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("WROTE", ANSWERS_JSON, flush=True)

def join_pdf_lines(text):
    """PDF 文字层每行硬换行，合并为连贯段落；保留 (1)(2) 等分段。"""
    lines = text.split("\n")
    out = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if not out:
            out.append(ln)
            continue
        prev = out[-1]
        # 新段落标志：(1)/(2)/第一，/第二， 等
        if re.match(r"^[(（]\s*[1-9一二三四五六]\s*[)）]|^第[一二三四五六七八九十]+[，、]", ln):
            out.append("\n" + ln)
            continue
        # 句号/问号结尾且下一行是新的括号编号，已处理；其余直接拼接
        sep = " " if (prev and prev[-1].isascii() and ln and ln[0].isascii()) else ""
        out[-1] = prev + sep + ln
    return "\n".join(out)

# ---------- 试卷 PDF 图片导出 ----------
def export_paper_images():
    os.makedirs(PAGE_IMG, exist_ok=True)
    os.makedirs(ASSET_IMG, exist_ok=True)
    doc = fitz.open(PAPER_PDF)
    info = []
    for i, page in enumerate(doc):
        xref = page.get_images(full=True)[0][0]
        im = doc.extract_image(xref)
        p = os.path.join(PAGE_IMG, "p%02d.jpg" % (i + 1))
        with open(p, "wb") as f:
            f.write(im["image"])
        # 网页核对用的压缩图
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(im["image"])).convert("RGB")
            w = 1200
            img = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)
            dst = os.path.join(ASSET_IMG, "paper_p%02d.jpg" % (i + 1))
            img.save(dst, "JPEG", quality=82, optimize=True)
        except Exception as e:
            print("压缩图失败", i + 1, e, flush=True)
        info.append({"page": i + 1, "file": p, "width": im["width"], "height": im["height"],
                     "source_pdf": os.path.basename(PAPER_PDF)})
    doc.close()
    print("导出试卷页图 %d 张" % len(info), flush=True)
    return info

# ---------- OCR ----------
def run_ocr():
    from rapidocr_onnxruntime import RapidOCR
    engine = RapidOCR()
    cache = {}
    if os.path.exists(OCR_JSON):
        try:
            cache = json.load(open(OCR_JSON, encoding="utf-8"))
        except Exception:
            cache = {}
    imgs = sorted(glob.glob(os.path.join(PAGE_IMG, "p*.jpg")))
    print("待 OCR 页数:", len(imgs), "已缓存:", len(cache), flush=True)
    for idx, path in enumerate(imgs):
        key = os.path.basename(path).replace(".jpg", "")
        if key in cache:
            continue
        t0 = time.time()
        result, _ = engine(path)
        lines = []
        if result:
            for box, text, score in result:
                xs = [p[0] for p in box]; ys = [p[1] for p in box]
                lines.append({
                    "x": round(min(xs), 1), "y": round(min(ys), 1),
                    "x2": round(max(xs), 1), "y2": round(max(ys), 1),
                    "text": text, "score": round(float(score), 4),
                })
        lines.sort(key=lambda a: (a["y"], a["x"]))
        cache[key] = {"page": int(key[1:]), "lines": lines}
        # 每页立即落盘，支持断点续跑
        with open(OCR_JSON, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=1)
        print("OCR %s: %d 行, %.1fs (%d/%d)" % (key, len(lines), time.time() - t0, idx + 1, len(imgs)), flush=True)
    print("OCR DONE, total pages:", len(cache), flush=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ocr-only", action="store_true")
    ap.add_argument("--answers-only", action="store_true")
    a = ap.parse_args()
    if not a.ocr_only:
        extract_answers()
        export_paper_images()
    if not a.answers_only:
        run_ocr()

if __name__ == "__main__":
    main()
