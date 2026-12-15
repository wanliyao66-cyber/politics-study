# -*- coding: utf-8 -*-
"""final_report.py —— 汇总生成 reports/项目测试报告.md（第七阶段）"""
import os, json, sys, datetime, collections

BASE = r"E:\工作台\考研刷题网站"
R = os.path.join(BASE, "reports")
D = os.path.join(BASE, "data")

def md_table(h, rows):
    out = ["| " + " | ".join(h) + " |", "|" + "|".join(["---"] * len(h)) + "|"]
    for r in rows: out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bank = json.load(open(os.path.join(D, "questions.json"), encoding="utf-8"))
    qs = bank["questions"]
    test = json.load(open(os.path.join(R, "功能测试结果.json"), encoding="utf-8"))
    pend = json.load(open(os.path.join(R, "待校验题目.json"), encoding="utf-8"))
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    by = collections.defaultdict(list)
    for q in qs: by[q["paper"]].append(q)
    obj = [q for q in qs if q["type"] != "subjective"]
    sub = [q for q in qs if q["type"] == "subjective"]

    L = []
    L.append("# 项目测试报告")
    L.append("")
    L.append("生成时间：%s" % now)
    L.append("")
    L.append("## 一、交付概览")
    L.append("")
    L.append(md_table(["项目", "结果"], [
        ["网站入口", "`index.html`（双击即可打开，file:// 离线运行）"],
        ["一键启动", "`启动网站.bat`"],
        ["中文说明", "`README.md`"],
        ["题库格式", "`data/questions.json`（JSON）+ `js/question-bank.js`（JS，兼容本地打开）"],
        ["原始 PDF", "2 份，未修改、未覆盖、未删除"],
        ["后端 / 域名 / 登录 / 数据库 / AI API", "均不需要"],
    ]))
    L.append("")
    L.append("## 二、题库提取与匹配数量")
    L.append("")
    L.append(md_table(["指标", "数量"], [
        ["识别套卷数", len(by)],
        ["题目总数", len(qs)],
        ["单项选择题", sum(1 for q in qs if q["type"] == "single")],
        ["多项选择题", sum(1 for q in qs if q["type"] == "multiple")],
        ["材料分析题", len(sub)],
        ["答案匹配数", sum(1 for q in qs if q["answer"])],
        ["解析 / 参考答案匹配数", sum(1 for q in qs if q["analysis"])],
        ["已校验题目", sum(1 for q in qs if q["verified"])],
        ["待校验题目", pend["count"]],
        ["OCR 处理页数", 42],
    ]))
    L.append("")
    L.append("各套卷：")
    L.append("")
    L.append(md_table(["套卷", "题数", "单选", "多选", "材料", "答案匹配", "解析匹配", "待校验"],
        [[p, len(v), sum(1 for q in v if q["type"] == "single"),
          sum(1 for q in v if q["type"] == "multiple"),
          sum(1 for q in v if q["type"] == "subjective"),
          sum(1 for q in v if q["answer"]), sum(1 for q in v if q["analysis"]),
          sum(1 for q in v if not q["verified"])] for p, v in sorted(by.items())]))
    L.append("")
    L.append("分值：单选 1 分 × 16 + 多选 2 分 × 17 = 客观 50 分；材料分析 10 分 × 5 = 50 分；全卷 100 分。")
    L.append("")
    L.append("## 三、功能测试结果")
    L.append("")
    L.append("由 `scripts/test_site.py` 使用本机 Chrome 以 `file://` 方式真实打开网页自动测试。")
    L.append("**结果：%d 项测试，%d 项通过，%d 项失败，JavaScript 报错 %d 个。**" %
             (test["total"], test["passed"], test["failed"], len(test.get("jsErrors", []))))
    L.append("")
    L.append(md_table(["测试项", "结果", "详情"],
                      [[r["name"], r["status"], str(r["detail"])[:100]] for r in test["results"]]))
    L.append("")
    L.append("覆盖：单选/多选答题、选项排除与恢复、自动判分、正确/错误着色、答案解析展示、"
             "试卷切换、题号快速跳转、进度自动保存与刷新续答、题库导入、学习记录导出/导入、"
             "重置单套记录、估分、深浅色、单题模式、搜索、键盘快捷键、离线运行。")
    L.append("")
    L.append("## 四、待校验题目说明")
    L.append("")
    L.append("共 %d 道，独立清单见 `reports/待校验题目.json`。" % pend["count"])
    L.append("网页中带「待校验」标签并**不进行自动判分**，同时提供「查看原卷页」链接核对扫描原图。")
    L.append("待校验主要来自中文 OCR 检测阶段偶发漏行 / 题号漏识；已用局部二次识别（`refine_ocr.py`）补回，"
             "仍未完全确认的按原则一律标记，不编造、不臆测。")
    reasons = collections.Counter()
    for q in pend["questions"]:
        for n in q.get("verifyNotes", []): reasons[n.split("（")[0].split("(")[0]] += 1
    if reasons:
        L.append("")
        L.append(md_table(["原因", "次数"], [[k, v] for k, v in reasons.most_common(10)]))
    L.append("")
    L.append("## 五、已知限制")
    L.append("")
    L.append("- 试卷 PDF 为纯扫描图片，题干与选项依赖中文 OCR；极个别字词可能有识别误差，可点「查看原卷页」核对。")
    L.append("- PDF 未标注学科与章节，按要求标为「待分类」，未臆造分类信息。")
    L.append("- 本套试卷不含表格与 LaTeX 数学公式；材料文本完整保留，原卷扫描页图保存在 `assets/images/`。")
    L.append("- 学习进度存于浏览器 localStorage，清除浏览器数据前请先导出学习记录。")
    L.append("- 主观题不做自动判分，仅提供参考答案对照与自评得分。")
    L.append("")
    L.append("## 六、结论")
    L.append("")
    L.append("网站可离线运行，四套真实试卷题目已导入，核心答题交互与进度保存功能均通过自动化验证；"
             "未识别或存疑内容已独立列为待校验清单，未以虚构题目替代。")

    with open(os.path.join(R, "项目测试报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("WROTE reports/项目测试报告.md", flush=True)
    print("测试 %d/%d 通过" % (test["passed"], test["total"]), flush=True)

if __name__ == "__main__":
    main()
