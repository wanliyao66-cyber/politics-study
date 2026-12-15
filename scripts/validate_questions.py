# -*- coding: utf-8 -*-
"""
validate_questions.py —— 题库校验与报告生成（第四 / 第七阶段）
检查：漏题、重复题、选项缺失、答案错位、解析缺失、题型与分值、来源页码。
输出：reports/提取报告.md、reports/题库校验报告.md
"""
import os, json, sys, hashlib, datetime, collections

BASE = r"E:\工作台\考研刷题网站"
DATA = os.path.join(BASE, "data")
REPORTS = os.path.join(BASE, "reports")
TEMP = os.path.join(BASE, "temp")

def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows: out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bank = json.load(open(os.path.join(DATA, "questions.json"), encoding="utf-8"))
    qs = bank["questions"]
    log = json.load(open(os.path.join(TEMP, "match_log.json"), encoding="utf-8")) if os.path.exists(os.path.join(TEMP, "match_log.json")) else []
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    issues = []
    by_paper = collections.defaultdict(list)
    for q in qs: by_paper[q["paper"]].append(q)

    # 1 题号连续性
    continuity = []
    for p in sorted(by_paper):
        nos = sorted(q["no"] for q in by_paper[p])
        missing = [n for n in range(1, 39) if n not in nos]
        dup = [n for n in set(nos) if nos.count(n) > 1]
        continuity.append((p, len(nos), missing, dup))
        if missing: issues.append("套卷 %d 缺题号 %s" % (p, missing))
        if dup: issues.append("套卷 %d 重号 %s" % (p, dup))
        if nos != list(range(1, 39)) and not missing:
            issues.append("套卷 %d 题号排序异常" % p)

    # 2 重复题干
    hashes = collections.defaultdict(list)
    for q in qs:
        h = hashlib.md5((q["stem"] + q.get("material", "")).encode("utf-8")).hexdigest()
        if q["stem"]: hashes[h].append(q["id"])
    dups = [v for v in hashes.values() if len(v) > 1]
    if dups: issues.append("发现 %d 组重复题干：%s" % (len(dups), dups[:6]))

    # 3 选项与答案
    opt_bad, ans_bad, ana_bad, src_bad, type_bad = [], [], [], [], []
    for q in qs:
        keys = [o["key"] for o in q["options"]]
        if q["type"] in ("single", "multiple"):
            if keys != ["A", "B", "C", "D"]: opt_bad.append(q["id"])
            if any(not o["text"] for o in q["options"]): opt_bad.append(q["id"] + "(空文本)")
            if not q["answer"]: ans_bad.append(q["id"] + "(缺答案)")
            else:
                if q["type"] == "single" and len(q["answer"]) != 1: ans_bad.append(q["id"] + "(单选多答案)")
                if q["type"] == "multiple" and len(q["answer"]) < 2: ans_bad.append(q["id"] + "(多选单答案)")
                if any(a not in keys for a in q["answer"]): ans_bad.append(q["id"] + "(答案超出选项)")
            expect = {"single": 1, "multiple": 2}
            if q["score"] != expect[q["type"]]: type_bad.append(q["id"])
            if q["no"] not in range(*({"single": (1, 17), "multiple": (17, 34)}[q["type"]])):
                type_bad.append(q["id"] + "(题号与题型不符)")
        else:
            if q["answer"]: ans_bad.append(q["id"] + "(主观题不应有字母答案)")
            if q["score"] != 10: type_bad.append(q["id"])
            if q["no"] not in range(34, 39): type_bad.append(q["id"] + "(题号与题型不符)")
        if not q["analysis"]: ana_bad.append(q["id"])
        if not q["source"].get("question_page") or not q["source"].get("answer_page"):
            src_bad.append(q["id"])
        if q.get("subject") != "待分类" or q.get("chapter") != "待分类":
            pass  # 允许后续补充，不算错误

    for name, arr in [("选项缺失/错位", opt_bad), ("答案缺失/错位", ans_bad),
                      ("解析缺失", ana_bad), ("来源页码缺失", src_bad), ("题型/分值异常", type_bad)]:
        if arr: issues.append("%s %d 处：%s" % (name, len(arr), arr[:8]))

    verified = sum(1 for q in qs if q["verified"])
    pending = [q for q in qs if not q["verified"]]
    notes_count = collections.Counter()
    for q in pending:
        for n in q.get("verifyNotes", []): notes_count[n.split("（")[0].split("(")[0]] += 1

    # ---- 提取报告 ----
    ex = []
    ex.append("# PDF 题库提取报告")
    ex.append("")
    ex.append("生成时间：%s" % now)
    ex.append("")
    ex.append("## 一、源文件与提取方案")
    ex.append("")
    ex.append(md_table(["文件", "页数", "内容类型", "提取方式"], [
        ["27肖秀荣四套卷【解析高清】.pdf", 40, "文字层（答案 + 解析/参考答案）", "PyMuPDF 文字层精确提取"],
        ["27肖秀荣四套卷【试卷】(1).pdf", 42, "纯扫描图片（每页一张 JPEG，约 2200×3100）", "PyMuPDF 导出页图 + RapidOCR(onnxruntime) 中文 OCR + 局部二次识别补行"],
    ]))
    ex.append("")
    ex.append("说明：试卷 PDF 无文字层（0 字符），题干与选项只能通过中文 OCR 获取；"
              "解析 PDF 有完整文字层，答案与解析为逐字提取，未经改写。")
    ex.append("提取方案选型时曾用 Tesseract 5.5 + chi_sim 语言包对样张做对比识别，"
              "其对 ①②③④ 等符号识别明显弱于 RapidOCR，故正式流程采用 RapidOCR；"
              "该语言包保存在 `temp/chi_sim.traineddata`。")
    ex.append("")
    ex.append("## 二、提取数量")
    ex.append("")
    ex.append(md_table(["指标", "数量"], [
        ["识别套卷数", len(by_paper)],
        ["题目总数", len(qs)],
        ["客观题（单选 16 + 多选 17，每套 33）", sum(1 for q in qs if q["type"] != "subjective")],
        ["主观题（材料分析 34–38，每套 5）", sum(1 for q in qs if q["type"] == "subjective")],
        ["答案匹配数", sum(1 for q in qs if q["answer"] or q["analysis"])],
        ["解析/参考答案匹配数", sum(1 for q in qs if q["analysis"])],
        ["已校验题目", verified],
        ["待校验题目", len(pending)],
        ["OCR 页数", len([f for f in os.listdir(os.path.join(TEMP, "page_images")) if f.endswith('.jpg')])],
    ]))
    ex.append("")
    ex.append("## 三、各套卷明细")
    ex.append("")
    rows = []
    for p, n, miss, dup in continuity:
        pq = by_paper[p]
        rows.append([p, n, sum(1 for q in pq if q["type"] == "single"),
                     sum(1 for q in pq if q["type"] == "multiple"),
                     sum(1 for q in pq if q["type"] == "subjective"),
                     sum(1 for q in pq if q["answer"]),
                     sum(1 for q in pq if q["analysis"]),
                     sum(1 for q in pq if not q["verified"]),
                     ",".join(map(str, miss)) or "无"])
    ex.append(md_table(["套卷", "题数", "单选", "多选", "材料", "答案匹配", "解析匹配", "待校验", "缺号"], rows))
    ex.append("")
    ex.append("## 四、待校验原因分布")
    ex.append("")
    ex.append(md_table(["原因", "出现次数"], [[k, v] for k, v in notes_count.most_common()]) if notes_count else "无待校验题目。")
    ex.append("")
    ex.append("## 五、处理原则")
    ex.append("")
    ex.append("- 解析 PDF 文字层逐字提取，未概括、未删减。")
    ex.append("- 题干与选项来自 OCR；对 OCR 检测漏行另做局部二次识别补回，不推测、不编造文本。")
    ex.append("- 凡存在漏行、选项缺失、答案异常等情形一律标记「待校验」，网页端不自动判分。")
    ex.append("- 原始 PDF 文件名与页码写入每道题的 source 字段，网页可点击「查看原卷页」核对。")
    ex.append("- PDF 未标注学科与章节，按要求统一标记为「待分类」，不臆造分类信息。")

    # ---- 校验报告 ----
    vr = []
    vr.append("# 题库校验报告")
    vr.append("")
    vr.append("生成时间：%s；题库文件：`data/questions.json`" % now)
    vr.append("")
    vr.append("## 一、校验结论")
    vr.append("")
    vr.append("**%s**：共校验 %d 道题，发现 %d 类问题，%d 道题标记为待校验。" %
              ("通过（存在标记项，不影响可运行性）" if not issues else "发现问题", len(qs), len(issues), len(pending)))
    vr.append("")
    vr.append(md_table(["校验项", "结果", "详情"], [
        ["题号连续性", "✓ 通过" if not any(x[2] or x[3] for x in continuity) else "✗ 异常",
         "; ".join("卷%d 缺 %s" % (p, m) for p, n, m, d in continuity if m) or "1–38 连续"],
        ["重复题目", "✓ 通过" if not dups else "✗ 异常", "%d 组重复题干" % len(dups)],
        ["选项完整性", "✓ 通过" if not opt_bad else "✗ 异常", "%d 处异常" % len(opt_bad)],
        ["答案匹配准确性", "✓ 通过" if not ans_bad else "✗ 异常", "%d 处异常" % len(ans_bad)],
        ["解析完整性", "✓ 通过" if not ana_bad else "✗ 异常", "%d 处缺失" % len(ana_bad)],
        ["来源页码", "✓ 通过" if not src_bad else "✗ 异常", "%d 处缺失" % len(src_bad)],
        ["题型与分值", "✓ 通过" if not type_bad else "✗ 异常", "%d 处异常" % len(type_bad)],
    ]))
    vr.append("")
    if issues:
        vr.append("## 二、问题清单")
        vr.append("")
        for s in issues: vr.append("- " + s)
        vr.append("")
    vr.append("## %s、答案错位抽检" % ("二" if not issues else "三"))
    vr.append("")
    vr.append("答案均来自解析 PDF 文字层，按「套卷 + 题号」与试卷题目一一匹配；"
              "并交叉核对单选为单字母、多选为 2–4 个字母、答案字母均落在 A–D 选项内。")
    sample = [q for q in qs if q["answer"]][:12]
    vr.append("")
    vr.append(md_table(["题号", "题型", "答案", "选项", "解析长度"],
                       [[q["id"], q["typeName"], "".join(q["answer"]),
                         "".join(o["key"] for o in q["options"]) or "—", len(q["analysis"])] for q in sample]))
    vr.append("")
    vr.append("## %s、待校验题目" % ("三" if not issues else "四"))
    vr.append("")
    vr.append("共 %d 道，独立清单见 `reports/待校验题目.json`；网页中带「待校验」标签且不参与自动判分。" % len(pending))
    if pending:
        vr.append("")
        vr.append(md_table(["题号", "原因"], [[q["id"], "；".join(q.get("verifyNotes", []))[:110]] for q in pending[:60]]))
        if len(pending) > 60: vr.append("\n（仅列出前 60 条，完整清单见 JSON）")

    with open(os.path.join(REPORTS, "提取报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(ex) + "\n")
    with open(os.path.join(REPORTS, "题库校验报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(vr) + "\n")
    print("题目 %d，待校验 %d，问题类 %d" % (len(qs), len(pending), len(issues)), flush=True)
    for s in issues: print("  !", s, flush=True)
    print("WROTE reports/提取报告.md, reports/题库校验报告.md", flush=True)

if __name__ == "__main__":
    main()
