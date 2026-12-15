# -*- coding: utf-8 -*-
"""
test_copy.py —— 「一键复制题目及解析」功能自动化测试
在 Chrome / Edge 的 file:// 本地离线环境下，逐项验证：
  1. 单选题（含解析折叠）
  2. 多选题（含解析折叠）
  3. 材料分析题（完整材料 + 参考答案 + 解析）
  4. 解析折叠 / 展开两种状态复制内容一致
  5. 切换题目、切换套卷后内容准确
  6. 整卷模式 / 单题模式均可用
  7. 按钮反馈（复制成功）、无障碍提示、深色/浅色、移动端
  8. navigator.clipboard 不可用时的 execCommand 备用方案与手动复制弹窗兜底
  9. 全程无 http/https 请求、无 JS 报错

输出：reports/复制功能测试结果.json、reports/复制功能测试报告.md
"""
import os, sys, json, datetime
from playwright.sync_api import sync_playwright

BASE = r"E:\工作台\考研刷题网站"
INDEX = "file:///" + BASE.replace("\\", "/") + "/index.html"
BROWSERS = [
    ("Chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    ("Edge", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]
REPORT_JSON = os.path.join(BASE, "reports", "复制功能测试结果.json")
REPORT_MD = os.path.join(BASE, "reports", "复制功能测试报告.md")

results = []


def check(name, fn):
    try:
        detail = fn()
        results.append({"name": name, "status": "PASS", "detail": detail or ""})
        print("[PASS]", name, detail or "", flush=True)
        return True
    except Exception as e:
        results.append({"name": name, "status": "FAIL", "detail": str(e)})
        print("[FAIL]", name, str(e), flush=True)
        return False


def expected_copy(q, paper_name):
    """按需求文档独立拼装预期文本（不调用网页内实现）。"""
    L = []
    L.append("【" + paper_name + "】")
    L.append("第%d题（%s，%d分）" % (q["no"], q["typeName"], q["score"]))
    if q.get("material") and q["material"].strip():
        L.append("【材料】")
        L.append(q["material"].strip())
    L.append("【题目】")
    L.append(q["stem"].strip())
    if q.get("options"):
        L.append("【选项】")
        for o in q["options"]:
            L.append("%s. %s" % (o["key"], (o.get("text") or "").strip()))
    if q.get("answer"):
        L.append("【正确答案】")
        L.append("".join(q["answer"]))
    if q["type"] in ("single", "multiple"):
        L.append("【答案解析】")
        L.append((q.get("analysis") or "").strip() or "（题库暂无解析内容）")
    else:
        L.append("【参考答案】")
        L.append((q.get("analysis") or "").strip() or "（题库暂无参考答案）")
    s = q.get("source") or {}
    src = []
    if s.get("question_pdf"):
        src.append("试卷：" + s["question_pdf"] + (" 第 %s 页" % s["question_page"] if s.get("question_page") else ""))
    if s.get("answer_pdf"):
        src.append("解析：" + s["answer_pdf"] + (" 第 %s 页" % s["answer_page"] if s.get("answer_page") else ""))
    if src:
        L.append("【来源】")
        L.append("\n".join(src))
    return "\n".join(L)


def norm(s):
    return (s or "").replace("\r\n", "\n").replace("\r", "\n")


def read_clip(page):
    return page.evaluate("() => navigator.clipboard.readText()")


def find_questions(page):
    return page.evaluate("""() => {
      const qs = window.QUESTION_BANK.questions;
      const papers = window.QUESTION_BANK.papers;
      const pick = fn => { const q = qs.find(fn); return q ? JSON.parse(JSON.stringify(q)) : null; };
      return {
        papers: papers,
        single: pick(q => q.paper===1 && q.type==='single' && q.verified===true),
        multiple: pick(q => q.paper===1 && q.no===22 && q.type==='multiple'),
        subjective: pick(q => q.paper===1 && q.type==='subjective' && q.verified===true) || pick(q => q.paper===1 && q.type==='subjective'),
        q10: pick(q => q.paper===1 && q.no===10 && q.type==='single'),
        p2q22: pick(q => q.paper===2 && q.no===22 && q.type==='multiple'),
        p2single: pick(q => q.paper===2 && q.type==='single' && q.verified===true)
      };
    }""")


def run_browser(p, label, exe):
    print("\n========== %s ==========" % label, flush=True)
    errs, net_reqs = [], []
    browser = p.chromium.launch(executable_path=exe, headless=True,
                                args=["--allow-file-access-from-files"])
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    page.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
    page.on("request", lambda r: net_reqs.append(r.url) if r.url.startswith("http") else None)
    page.goto(INDEX, wait_until="load")
    page.wait_for_timeout(600)

    D = find_questions(page)
    pnames = {p_["id"]: p_["name"] for p_ in D["papers"]}

    check(label + " · file:// 离线打开无 JS 报错、无网络请求", lambda: (
        "标题=" + page.title()) if (not errs and not net_reqs) else
        (_ for _ in ()).throw(Exception("errors=%s net=%s" % (errs[:3], net_reqs[:3]))))

    n_cards = page.locator(".q-card[data-id]").count()
    n_btns = page.locator(".q-card .copy-btn").count()
    check(label + " · 每张题目卡片右上角均有复制按钮", lambda: "%d 卡片 / %d 按钮" % (n_cards, n_btns)
          if n_cards == 38 and n_btns == 38 else (_ for _ in ()).throw(Exception("数量不匹配 %d/%d" % (n_cards, n_btns))))

    def assert_copy(q, paper_name, expect_collapsed=True, check_feedback=True):
        card = page.locator('.q-card[data-id="%s"]' % q["id"])
        card.scroll_into_view_if_needed()
        if expect_collapsed:
            assert card.locator(".q-analysis").count() == 0, "复制前解析应处于折叠状态"
        btn = card.locator(".copy-btn")
        btn.click()
        page.wait_for_timeout(450)
        if check_feedback:
            assert "copied" in (btn.get_attribute("class") or ""), "按钮未切换为已复制态"
            assert btn.get_attribute("data-tip") == "复制成功", "按钮提示未变为复制成功"
            assert btn.get_attribute("aria-label") == "复制题目及解析"
            toast = page.locator("#copyToast")
            assert "show" in (toast.get_attribute("class") or ""), "未出现复制成功提示"
            assert toast.text_content().strip() == "复制成功", "提示文案不是复制成功"
        got = norm(read_clip(page))
        exp = expected_copy(q, paper_name)
        assert got == exp, "复制内容与预期不一致\n--- got ---\n%s\n--- exp ---\n%s" % (got[:500], exp[:500])
        # 关键字段完整、未截断
        assert q["analysis"].strip() in got, "解析缺失或被截断"
        assert q["stem"].strip() in got, "题干缺失或被截断"
        if q["type"] in ("single", "multiple"):
            assert "【正确答案】" in got and "".join(q["answer"]) in got
            for o in q["options"]:
                assert o["text"].strip() in got, "选项 %s 缺失" % o["key"]
        if q.get("material"):
            assert q["material"].strip() in got and "【材料】" in got
        return "长度 %d 字符" % len(got)

    # 1. 单选题（解析折叠）
    sq = D["single"]
    check(label + " · 单选题：解析折叠时复制题目+答案+完整解析", lambda: assert_copy(sq, pnames[1]))

    # 2. 多选题（解析折叠）
    mq = D["multiple"]
    check(label + " · 多选题：解析折叠时复制题目+答案+完整解析", lambda: assert_copy(mq, pnames[1]))

    # 3. 材料分析题（解析折叠）
    subj = D["subjective"]
    def test_subjective():
        detail = assert_copy(subj, pnames[1])
        got = norm(read_clip(page))
        assert "【参考答案】" in got and subj["analysis"].strip() in got
        assert "【选项】" not in got, "主观题不应含选项段"
        return detail
    check(label + " · 材料分析题：复制完整材料+参考答案+解析", test_subjective)

    # 4. 解析展开后复制，内容应与折叠时完全一致
    def test_expanded():
        card = page.locator('.q-card[data-id="%s"]' % mq["id"])
        card.locator('[data-act="analysis"]').click()
        page.wait_for_timeout(200)
        assert card.locator(".q-analysis").count() == 1, "解析未展开"
        assert card.locator(".q-analysis .ana-body").inner_text().strip() == mq["analysis"].strip()
        card.locator(".copy-btn").click()
        page.wait_for_timeout(450)
        got = norm(read_clip(page))
        exp = expected_copy(mq, pnames[1])
        assert got == exp, "展开解析后的复制内容与折叠时不一致"
        return "展开/折叠复制结果一致 · 长度 %d" % len(got)
    check(label + " · 解析展开状态复制完整解析（与折叠态一致）", test_expanded)

    # 5. 切换题目后复制准确
    def test_switch_question():
        q10 = D["q10"]
        page.locator('.ac-item[data-no="10"]').click()
        page.wait_for_timeout(250)
        cur = page.locator('.q-card[data-id="%s"]' % q10["id"])
        cur.scroll_into_view_if_needed()
        cur.locator(".copy-btn").click()
        page.wait_for_timeout(450)
        got = norm(read_clip(page))
        assert got == expected_copy(q10, pnames[1]), "切题后复制内容不是第10题"
        assert "第10题" in got and q10["stem"].strip() in got
        assert q10["analysis"].strip() in got
        return "已切换至第10题并准确复制"
    check(label + " · 切换不同题目后复制内容准确对应当前题目", test_switch_question)

    # 6. 单题模式
    def test_single_view():
        page.locator('.view-tab[data-view="single"]').click()
        page.wait_for_timeout(250)
        assert page.locator(".q-card[data-id]").count() == 1, "单题模式应只显示 1 张卡片"
        card = page.locator(".q-card[data-id]").first
        qid = card.get_attribute("data-id")
        # 通过下一题切换
        page.locator("#btnNext").click()
        page.wait_for_timeout(250)
        card = page.locator(".q-card[data-id]").first
        qid2 = card.get_attribute("data-id")
        assert qid2 != qid, "单题模式未切换题目"
        qdata = page.evaluate("id => JSON.parse(JSON.stringify(window.QUESTION_BANK.questions.find(q => q.id===id)))", qid2)
        card.locator(".copy-btn").click()
        page.wait_for_timeout(450)
        got = norm(read_clip(page))
        assert got == expected_copy(qdata, pnames[qdata["paper"]]), "单题模式复制内容错误"
        page.locator('.view-tab[data-view="all"]').click()
        page.wait_for_timeout(200)
        return "单题模式复制 %s 成功 · 长度 %d" % (qid2, len(got))
    check(label + " · 单题模式下复制按钮可用且内容准确", test_single_view)

    # 7. 切换套卷
    def test_switch_paper():
        page.locator('.paper-chip', has_text="第 2 套").click()
        page.wait_for_timeout(350)
        q = D["p2q22"]
        card = page.locator('.q-card[data-id="%s"]' % q["id"])
        card.scroll_into_view_if_needed()
        assert card.locator(".q-analysis").count() == 0
        card.locator(".copy-btn").click()
        page.wait_for_timeout(450)
        got = norm(read_clip(page))
        assert got == expected_copy(q, pnames[2]), "切卷后复制内容不匹配第二套第22题"
        assert pnames[2] in got.split("\n")[0] and "（二）" in got.split("\n")[0]
        assert pnames[1] not in got, "切卷后仍残留第一套信息"
        return "第二套第22题 · 长度 %d" % len(got)
    check(label + " · 切换套卷后复制内容准确对应新套卷", test_switch_paper)

    # 8. 备用复制方案：禁用 navigator.clipboard，走 execCommand
    def test_legacy_fallback():
        fctx = browser.new_context(viewport={"width": 1280, "height": 860})
        fctx.grant_permissions(["clipboard-read", "clipboard-write"])
        fp = fctx.new_page()
        ferrs = []
        fp.on("pageerror", lambda e: ferrs.append(str(e)))
        fp.add_init_script("Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true });")
        fp.goto(INDEX, wait_until="load")
        fp.wait_for_timeout(500)
        has_clip = fp.evaluate("() => !!(navigator.clipboard && navigator.clipboard.writeText)")
        assert has_clip is False
        q = fp.evaluate("() => JSON.parse(JSON.stringify(window.QUESTION_BANK.questions.find(q => q.paper===1 && q.no===22)))")
        pname = fp.evaluate("() => window.QUESTION_BANK.papers[0].name")
        card = fp.locator('.q-card[data-id="%s"]' % q["id"])
        card.locator(".copy-btn").click()
        fp.wait_for_timeout(500)
        assert not ferrs, "备用方案报错: %s" % ferrs
        assert "copied" in (card.locator(".copy-btn").get_attribute("class") or ""), "备用方案未标记复制成功"
        reader = fctx.new_page()  # 未注入禁用脚本，用于读取真实剪贴板
        reader.goto(INDEX, wait_until="load")
        got = norm(reader.evaluate("() => navigator.clipboard.readText()"))
        exp = expected_copy(q, pname)
        assert got == exp, "备用方案写入剪贴板的内容不正确"
        fctx.close()
        return "navigator.clipboard 不可用时 execCommand 备用成功 · 长度 %d" % len(got)
    check(label + " · 备用复制方案（execCommand）离线可用", test_legacy_fallback)

    # 9. 极端兜底：自动复制全部失败时弹窗手动复制
    def test_manual_dialog():
        fctx = browser.new_context(viewport={"width": 1280, "height": 860})
        fp = fctx.new_page()
        fp.add_init_script("""
          Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true });
          document.execCommand = function () { return false; };
        """)
        fp.goto(INDEX, wait_until="load")
        fp.wait_for_timeout(500)
        q = fp.evaluate("() => JSON.parse(JSON.stringify(window.QUESTION_BANK.questions.find(q => q.paper===1 && q.no===34)))")
        pname = fp.evaluate("() => window.QUESTION_BANK.papers[0].name")
        fp.locator('.q-card[data-id="%s"] .copy-btn' % q["id"]).click()
        fp.wait_for_timeout(300)
        assert fp.locator("#modalMask").is_visible(), "未弹出手动复制窗口"
        val = fp.locator("#copyFbText").input_value()
        assert norm(val) == expected_copy(q, pname), "手动复制窗口文本不完整"
        assert "复制题目及解析" in fp.locator("#modal .modal-head span").inner_text()
        fp.locator("#btnCloseModal").click()
        fp.wait_for_timeout(150)
        # 关闭后估分弹窗标题应仍正确
        fp.locator("#btnEstimate").click()
        fp.wait_for_timeout(150)
        assert fp.locator("#modal .modal-head span").inner_text() == "本次卷面估分"
        fp.locator("#btnCloseModal").click()
        fctx.close()
        return "自动复制失败时弹窗含完整文本并可全选"
    check(label + " · 自动复制全部失败时兜底为手动复制弹窗", test_manual_dialog)

    # 10. 深浅色 + 悬停提示 + 移动端
    def test_theme_and_mobile():
        # 悬停提示
        card = page.locator(".q-card[data-id]").first
        btn = card.locator(".copy-btn")
        btn.hover()
        page.wait_for_timeout(250)
        tip = btn.evaluate("el => getComputedStyle(el, '::after').content")
        assert "复制题目及解析" in tip, "悬停提示文案不正确: %s" % tip
        vis = btn.evaluate("el => getComputedStyle(el, '::after').visibility")
        assert vis == "visible", "悬停提示未显示"
        # 深色模式
        page.locator("#btnTheme").click()
        page.wait_for_timeout(250)
        theme = page.evaluate("() => document.documentElement.dataset.theme")
        assert theme == "dark"
        btn.click()
        page.wait_for_timeout(400)
        assert "copied" in (btn.get_attribute("class") or "") or "复制成功" in page.locator("#copyToast").inner_text()
        # 移动端
        page.locator("#btnTheme").click()
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(350)
        overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
        assert overflow <= 1, "移动端出现横向溢出 %dpx" % overflow
        card = page.locator(".q-card[data-id]").first
        box = card.locator(".copy-btn").bounding_box()
        vb = page.evaluate("() => window.innerWidth")
        assert box and box["x"] >= 0 and box["x"] + box["width"] <= vb, "移动端复制按钮超出视口"
        assert box["width"] >= 30 and box["height"] >= 30, "移动端点击热区过小"
        card.locator(".copy-btn").scroll_into_view_if_needed()
        card.locator(".copy-btn").click()
        page.wait_for_timeout(450)
        assert "copied" in (card.locator(".copy-btn").get_attribute("class") or ""), "移动端点击复制无效"
        page.set_viewport_size({"width": 1440, "height": 900})
        return "悬停提示/深色模式/390px 移动端均正常，无横向溢出"
    check(label + " · 悬停提示、深色模式与移动端适配", test_theme_and_mobile)

    # 11. 复制不改变答题记录
    def test_record_intact():
        before = page.evaluate("() => localStorage.getItem('ky_politics_record_v1') || ''")
        page.locator(".q-card[data-id] .copy-btn").first.click()
        page.wait_for_timeout(400)
        after = page.evaluate("() => localStorage.getItem('ky_politics_record_v1') || ''")
        assert before == after, "复制操作改动了学习进度记录"
        return "localStorage 学习记录未被复制操作修改"
    check(label + " · 复制不修改学习进度记录", test_record_intact)

    check(label + " · 全程无新增 JS 报错", lambda: "0 错误" if not errs else
          (_ for _ in ()).throw(Exception("; ".join(errs[:3]))))
    browser.close()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with sync_playwright() as p:
        for label, exe in BROWSERS:
            if not os.path.exists(exe):
                check(label + " 浏览器存在", lambda: (_ for _ in ()).throw(Exception("未找到 " + exe)))
                continue
            run_browser(p, label, exe)

    passed = sum(1 for r in results if r["status"] == "PASS")
    total = len(results)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump({"time": now, "passed": passed, "total": total, "results": results},
                  f, ensure_ascii=False, indent=2)

    lines = [
        "# 「一键复制题目及解析」功能测试报告", "",
        "- 测试时间：%s" % now,
        "- 测试环境：Windows · Chrome / Edge · `file://` 本地离线打开",
        "- 测试脚本：`scripts/test_copy.py`",
        "- 结果：**%d / %d 通过**" % (passed, total), "",
        "| # | 测试项 | 结果 | 说明 |", "| --- | --- | --- | --- |",
    ]
    for i, r in enumerate(results, 1):
        d = str(r["detail"]).replace("|", "\\|").replace("\n", " ")
        lines.append("| %d | %s | %s | %s |" % (i, r["name"], "✅ PASS" if r["status"] == "PASS" else "❌ FAIL", d))
    lines += ["", "> 测试覆盖：单选、多选、材料分析；解析折叠/展开；切题、切卷；单题/整卷模式；"
                  "备用 execCommand 方案；手动复制兜底；悬停提示；深色模式；390px 移动端；学习记录不被修改。"]
    with open(REPORT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\nTOTAL: %d / %d PASS" % (passed, total))
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
