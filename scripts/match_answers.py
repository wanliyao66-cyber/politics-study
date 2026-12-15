# -*- coding: utf-8 -*-
"""
match_answers.py —— 结构化题库生成（第三阶段）
输入：
  temp/answers_raw.json  解析 PDF 文字层（答案 + 解析/参考答案）
  temp/ocr_lines.json    试卷 PDF 逐页 OCR 行（带坐标/置信度）
输出：
  data/questions.json          统一题库
  data/paper-01..04.json       按套卷拆分
  js/question-bank.js          兼容 file:// 直接打开的 JS 题库
  reports/待校验题目.json       无法准确识别的题目清单
  temp/match_log.json          匹配明细（供校验脚本使用）
"""
import os, re, json, sys, datetime

BASE = r"E:\工作台\考研刷题网站"
TEMP = os.path.join(BASE, "temp")
DATA = os.path.join(BASE, "data")
JS = os.path.join(BASE, "js")
REPORTS = os.path.join(BASE, "reports")

PAPER_NAMES = {
    1: "2027 考研政治终极预测 4 套卷（一）",
    2: "2027 考研政治终极预测 4 套卷（二）",
    3: "2027 考研政治终极预测 4 套卷（三）",
    4: "2027 考研政治终极预测 4 套卷（四）",
}
ANSWER_PDF = "27肖秀荣四套卷【解析高清】.pdf"
PAPER_PDF = "27肖秀荣四套卷【试卷】(1).pdf"

TYPE_INFO = {
    "single":     {"name": "单项选择题", "score": 1,  "range": (1, 16)},
    "multiple":   {"name": "多项选择题", "score": 2,  "range": (17, 33)},
    "subjective": {"name": "材料分析题", "score": 10, "range": (34, 38)},
}

# ---------------- 工具 ----------------
def norm(s):
    """OCR 常见标点/空格归一，不改动实质文字。"""
    if s is None: return ""
    s = s.strip()
    s = s.replace("\u3000", " ")
    s = re.sub(r"\s+", " ", s)
    return s

def join_lines(lines):
    """把 OCR 物理行合并为连贯文字：中文之间不加空格，英数之间保留一个空格。"""
    out = ""
    for ln in lines:
        ln = norm(ln)
        if not ln: continue
        if not out: out = ln; continue
        sep = " " if (out[-1].isascii() and out[-1].isalnum() and ln[0].isascii() and ln[0].isalnum()) else ""
        out += sep + ln
    return out.strip()

def paragraphize(t):
    """在材料/设问的段落起始标志前插入换行，改善长文本阅读体验（不改动文字内容）。"""
    t = re.sub(r"(?<!^)(?=(材料\s*[1-9１-９一二三]|摘编自|摘自|来源[:：]|（\s*[1-9]\s*）|\(\s*[1-9]\s*\)|第[一二三四五六七八九十]+[，、,]))", "\n", t)
    return re.sub(r"\n{2,}", "\n", t).strip()

def is_header(line):
    t = norm(line["text"])
    if re.match(r"^2027\s*考研政治终极预测\s*4\s*套卷", t): return True
    if re.match(r"^2027\s*考研政治终极预测", t): return True
    if re.match(r"^考研政治终极预测", t): return True
    return False

def is_page_number(line, page_h):
    t = norm(line["text"])
    if re.fullmatch(r"\d{1,2}", t) and line["y"] > page_h * 0.80: return True
    return False

def is_section_header(t):
    return bool(re.match(r"^[一二三四]、\s*(单项选择题|多项选择题|材料分析题|分析题)", t))

def is_section_tail(t):
    """题型说明的第二行（排版换行），不属于任何题目内容。"""
    return bool(re.match(
        r"^(少有两个选项|至少有两个选项|多选、少选|要求结合所学知识分析材料回答|"
        r"问题[。.]?$|一个选项是最符合题目要求的|下列每小题给出的|"
        r"共\s*\d+\s*分[。.]?$|每小题\s*\d+\s*分)", t))

def opt_match(t):
    """返回 (key, text) 或 None"""
    m = re.match(r"^([A-Da-d])\s*[.．、:：]\s*(.*)$", t)
    if not m: return None
    return m.group(1).upper(), m.group(2).strip()

def split_inline_options(t):
    """双栏选项偶尔被 OCR 合并为一行（如 "C.文本D.文本"），按粘连的选项标记拆回两行。
    仅依据原图中确实存在的文字切分，不新增内容。"""
    m = re.match(r"^([A-Da-d])\s*[.．]\s*(.*)$", t)
    if not m: return [t]
    body = m.group(2)
    m2 = re.search(r"([B-Db-d])\s*[.．]\s*(\S.*)$", body)
    if not m2 or m2.start() == 0: return [t]
    prev = body[m2.start() - 1]
    # 前一字符为中文/中文标点（而非空格）时，判定为双栏粘连
    if ord(prev) < 128: return [t]
    first = m.group(1).upper() + ". " + body[:m2.start()].strip()
    second = m2.group(1).upper() + ". " + m2.group(2).strip()
    return [first, second]

def qnum_match(t):
    m = re.match(r"^(\d{1,2})\s*[.．]\s*(.*)$", t)
    if not m: return None
    n = int(m.group(1))
    if not (1 <= n <= 38): return None
    return n, m.group(2).strip()

# ---------------- 载入全局行序列 ----------------
def load_lines():
    d = json.load(open(os.path.join(TEMP, "ocr_lines.json"), encoding="utf-8"))
    rows = []
    for key in sorted(d.keys(), key=lambda k: int(k[1:])):
        page = int(key[1:])
        lines = d[key]["lines"]
        h = max([l["y2"] for l in lines], default=3200)
        for l in lines:
            t = norm(l["text"])
            if not t: continue
            if is_header(l) or is_page_number(l, h): continue
            rows.append({"page": page, "y": l["y"], "x": l["x"], "x2": l["x2"],
                         "y2": l["y2"], "score": l["score"], "text": t})
    rows.sort(key=lambda r: (r["page"], r["y"], r["x"]))
    return rows

# ---------------- 套卷分段 ----------------
def detect_paper_starts(rows):
    """用「题号 1. 行」的出现位置划分套卷；辅以页眉（一）（二）等。"""
    starts = []
    for r in rows:
        q = qnum_match(r["text"])
        if q and q[0] == 1:
            starts.append(r["page"])
    # 去重（同页多次出现取一次），保留递增
    uniq = []
    for p in starts:
        if not uniq or p > uniq[-1]: uniq.append(p)
    return uniq[:4]

def paper_of_page(page, starts):
    p = 1
    for i, s in enumerate(starts):
        if page >= s: p = i + 1
    return p

# ---------------- 题块切分 ----------------
def split_questions(rows, starts):
    """按题号行切分；允许跳号（OCR 漏识题号时由连续性检查补待校验条目）。"""
    blocks = []
    cur = None
    for r in rows:
        q = qnum_match(r["text"])
        # 题号行必须位于左栏起始位置（排除右栏偶然数字）
        if q and r["x"] < 400:
            no, rest = q
            p = paper_of_page(r["page"], starts)
            ok = (cur is None) or (p != cur["paper"] and no == 1) or (p == cur["paper"] and no > cur["no"])
            if ok:
                if cur: blocks.append(cur)
                cur = {"paper": p, "no": no, "page": r["page"],
                       "lines": [dict(r, text=rest)] if rest else [], "raw_first": r}
                continue
        if cur:
            cur["lines"].append(r)
    if cur: blocks.append(cur)
    return blocks

# ---------------- 块内解析 ----------------
def parse_block(b):
    """解析题干、选项；返回结构 + 质量标记"""
    lines = b["lines"]
    notes = []
    low_scores = [l for l in lines if l["score"] < 0.85]
    if low_scores:
        notes.append("存在 %d 行 OCR 置信度低于 0.85" % len(low_scores))

    # 检测漏行：同页内相邻行 y 间隔超过中位行距 1.7 倍
    gaps = []
    for i in range(1, len(lines)):
        a, c = lines[i - 1], lines[i]
        if a["page"] == c["page"] and c["y"] - a["y"] > 0:
            gaps.append(c["y"] - a["y"])
    if gaps:
        gaps.sort()
        med = gaps[len(gaps) // 2]
        if med > 0:
            big = [g for g in gaps if g > med * 1.75]
            if big: notes.append("检测到 %d 处疑似漏行（行距异常）" % len(big))

    # 展开被 OCR 合并进同一行的双栏选项
    expanded = []
    for l in lines:
        for piece in split_inline_options(l["text"]):
            expanded.append(dict(l, text=piece))

    stem_lines, options, trailing = [], [], []
    in_opts = False
    for l in expanded:
        t = l["text"]
        if is_section_header(t) or is_section_tail(t):
            continue
        om = opt_match(t)
        if om:
            in_opts = True
            options.append({"key": om[0], "text": [om[1]],
                            "x": l["x"], "y": l["y"], "page": l["page"]})
        elif in_opts:
            # 选项区之后出现的正文行：多为题号漏识导致的下一题内容，不并入选项
            trailing.append(t)
        else:
            stem_lines.append(t)
    if trailing:
        notes.append("选项区后出现 %d 行未归类文本（疑似下一题题号漏识）" % len(trailing))

    stem = join_lines(stem_lines)
    opts = []
    for o in options:
        opts.append({"key": o["key"], "text": join_lines(o["text"])})

    # 同一 y 的四栏/双栏选项按 x 排序后，key 应自然为 A,B,C,D；此处按 key 去重与排序
    by_key = {}
    for o in opts:
        if o["key"] not in by_key: by_key[o["key"]] = o
        else: by_key[o["key"]]["text"] += " " + o["text"]
    keys_sorted = sorted(by_key.keys())
    opts = [by_key[k] for k in keys_sorted]

    return {"stem": stem, "options": opts, "notes": notes,
            "line_count": len(lines), "min_score": min([l["score"] for l in lines], default=1),
            "page": b["page"]}

# ---------------- 主流程 ----------------
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    answers = json.load(open(os.path.join(TEMP, "answers_raw.json"), encoding="utf-8"))
    rows = load_lines()
    starts = detect_paper_starts(rows)
    print("套卷起始页:", starts, flush=True)
    blocks = split_questions(rows, starts)
    print("切分题块:", len(blocks), flush=True)

    questions, pending, log = [], [], []
    for b in blocks:
        p, no = b["paper"], b["no"]
        parsed = parse_block(b)
        ans_rec = answers.get(str(p), {}).get("questions", {}).get(str(no))
        answer_str = ans_rec["answer"] if ans_rec else ""
        analysis = ans_rec["analysis"] if ans_rec else ""

        # 题型：按题号范围（试卷说明行标注）
        if no <= 16: qtype = "single"
        elif no <= 33: qtype = "multiple"
        else: qtype = "subjective"
        ti = TYPE_INFO[qtype]

        notes = list(parsed["notes"])
        opts = parsed["options"]
        stem = parsed["stem"]

        # 质量校验
        if qtype in ("single", "multiple"):
            keys = [o["key"] for o in opts]
            if keys != ["A", "B", "C", "D"]:
                notes.append("选项不完整或错位（识别到 %s）" % (",".join(keys) or "无"))
            if any(not o["text"] for o in opts):
                notes.append("存在空选项文本")
            if not answer_str:
                notes.append("未匹配到客观题答案")
            elif any(c not in "ABCD" for c in answer_str):
                notes.append("答案格式异常")
            elif qtype == "single" and len(answer_str) != 1:
                notes.append("单选题答案非单字母")
            elif qtype == "multiple" and len(answer_str) < 2:
                notes.append("多选题答案少于两个字母")
            if len(answer_str) > 1 and any(o["key"] not in "ABCD" for o in opts):
                notes.append("答案字母超出选项范围")
        else:
            if len(stem) < 30: notes.append("主观题题干过短，可能漏识")
            if not analysis: notes.append("未匹配到参考答案")

        if not stem: notes.append("题干为空")
        if not analysis: notes.append("解析为空")
        if parsed["min_score"] < 0.70: notes.append("存在低置信度(<0.70)识别行")

        verified = len(notes) == 0
        # 材料分析题：把「材料」与「设问」分开呈现（若可识别）
        material = ""
        if qtype == "subjective":
            head = re.sub(r"^结合材料回答问题\s*[:：]?\s*", "", stem).strip()
            m = re.search(r"[（(]\s*1\s*[）)]", head)
            if m and m.start() > 40:
                material = paragraphize(head[:m.start()].strip())
                stem = "结合材料回答问题：" + paragraphize(head[m.start():].strip())
            else:
                # 未识别到设问编号时，整段作为题干展示，不丢内容
                stem = paragraphize(head)

        q = {
            "id": "p%d-q%d" % (p, no),
            "paper": p, "paperName": PAPER_NAMES.get(p, "第 %d 套" % p),
            "no": no, "type": qtype, "typeName": ti["name"],
            "subject": "待分类", "chapter": "待分类", "year": 2027,
            "stem": stem, "material": material,
            "options": opts if qtype != "subjective" else [],
            "answer": list(answer_str) if answer_str else [],
            "analysis": analysis, "score": ti["score"],
            "source": {
                "question_pdf": PAPER_PDF, "question_page": parsed["page"],
                "answer_pdf": ANSWER_PDF,
                "answer_page": ans_rec["source_page"] if ans_rec else None,
            },
            "verified": verified, "verifyNotes": notes,
        }
        questions.append(q)
        log.append({"id": q["id"], "paper": p, "no": no, "type": qtype,
                    "answer": answer_str, "stem_len": len(q["stem"]) + len(material),
                    "options": [o["key"] for o in opts], "analysis_len": len(analysis),
                    "verified": verified, "notes": notes, "page": parsed["page"],
                    "ocr_lines": parsed["line_count"], "min_score": round(parsed["min_score"], 3)})
        if not verified: pending.append(q)

    questions.sort(key=lambda x: (x["paper"], x["no"]))

    # 题号连续性检查
    for p in range(1, 5):
        nos = sorted([q["no"] for q in questions if q["paper"] == p])
        missing = [n for n in range(1, 39) if n not in nos]
        dup = [n for n in set(nos) if nos.count(n) > 1]
        print("套卷%d: %d 题, 缺号 %s, 重号 %s" % (p, len(nos), missing, dup), flush=True)
        for q in questions:
            if q["paper"] == p and q["no"] in missing:
                pass
        if missing:
            for n in missing:
                log.append({"id": "p%d-q%d" % (p, n), "paper": p, "no": n, "missing": True,
                            "notes": ["题号缺失：OCR 未能识别该题"]})
                pending.append({"id": "p%d-q%d" % (p, n), "paper": p, "no": n,
                                "type": "unknown", "stem": "", "options": [],
                                "answer": [], "analysis": "",
                                "verified": False, "verifyNotes": ["题号缺失：OCR 未能识别该题"],
                                "source": {"question_pdf": PAPER_PDF}})

    # 写出
    os.makedirs(DATA, exist_ok=True); os.makedirs(REPORTS, exist_ok=True)
    meta = {
        "name": "2027 考研政治终极预测 4 套卷",
        "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "source_pdfs": [PAPER_PDF, ANSWER_PDF],
        "question_count": len(questions), "paper_count": len(set(q["paper"] for q in questions)),
        "answer_matched": sum(1 for q in questions if q["answer"] or q["analysis"]),
        "pending_count": len(pending),
    }
    bank = {"meta": meta,
            "papers": [{"id": p, "name": PAPER_NAMES[p], "year": 2027, "subject": "待分类",
                        "questionCount": sum(1 for q in questions if q["paper"] == p)}
                       for p in sorted(set(q["paper"] for q in questions))],
            "questions": questions}

    with open(os.path.join(DATA, "questions.json"), "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=1)
    for p in range(1, 5):
        with open(os.path.join(DATA, "paper-%02d.json" % p), "w", encoding="utf-8") as f:
            json.dump({"meta": dict(meta, paper=p, paperName=PAPER_NAMES[p]),
                       "questions": [q for q in questions if q["paper"] == p]},
                      f, ensure_ascii=False, indent=1)
    with open(os.path.join(JS, "question-bank.js"), "w", encoding="utf-8") as f:
        f.write("/* 由 scripts/match_answers.py 自动生成 · 请勿手工编辑 */\n")
        f.write("/* 兼容 file:// 本地双击打开，无需 fetch 本地 JSON */\n")
        f.write("window.QUESTION_BANK = ")
        json.dump(bank, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    with open(os.path.join(REPORTS, "待校验题目.json"), "w", encoding="utf-8") as f:
        json.dump({"count": len(pending), "questions": pending}, f, ensure_ascii=False, indent=1)
    with open(os.path.join(TEMP, "match_log.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)

    print("\n=== 生成完成 ===", flush=True)
    print("题目总数:", len(questions), "答案匹配:", meta["answer_matched"],
          "待校验:", len(pending), flush=True)
    for p in range(1, 5):
        pq = [q for q in questions if q["paper"] == p]
        print("  卷%d: %d 题, 待校验 %d" % (p, len(pq), sum(1 for q in pq if not q["verified"])), flush=True)

if __name__ == "__main__":
    main()
