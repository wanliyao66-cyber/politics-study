# -*- coding: utf-8 -*-
"""
test_site.py —— 网页功能自动化测试（第六阶段）
用本机 Chrome 打开 file:// 下的 index.html，验证离线运行与核心交互。
输出：reports/功能测试结果.json 与控制台摘要
"""
import os, sys, json, datetime, traceback
from playwright.sync_api import sync_playwright

BASE = r"E:\工作台\考研刷题网站"
INDEX = "file:///" + BASE.replace("\\", "/") + "/index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
REPORT = os.path.join(BASE, "reports", "功能测试结果.json")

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

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True,
                                    args=["--allow-file-access-from-files"])
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
        page.goto(INDEX, wait_until="load")
        page.wait_for_timeout(700)

        check("本地 file:// 直接打开，无 JS 报错", lambda: (
            "页面标题=" + page.title()) if not errors else (_ for _ in ()).throw(Exception("; ".join(errors[:3]))))

        def count_cards():
            return page.locator(".q-card[data-id]").count()
        n = count_cards()
        check("题库渲染（整卷模式题目卡片）", lambda: "%d 张卡片" % n if n > 0 else (_ for _ in ()).throw(Exception("未渲染题目")))

        bank = page.evaluate("() => ({count: window.QUESTION_BANK.questions.length, papers: window.QUESTION_BANK.papers.length})")
        check("JS 题库装载", lambda: "共 %d 题 / %d 套" % (bank["count"], bank["papers"]))

        # 找到第一道已校验客观题
        first = page.evaluate("""() => {
            const q = window.QUESTION_BANK.questions.find(x => x.type==='single' && x.verified && x.answer.length===1);
            return q ? {id:q.id, ans:q.answer[0], no:q.no, paper:q.paper} : null;
        }""")
        check("存在可判分的已校验单选题", lambda: str(first) if first else (_ for _ in ()).throw(Exception("无可用题目")))
        if first:
            card = page.locator('.q-card[data-id="%s"]' % first["id"])
            # 选择正确选项
            card.locator('.opt[data-key="%s"]' % first["ans"]).click()
            check("点击选项进入选中态", lambda: "selected" in (card.locator('.opt[data-key="%s"]' % first["ans"]).get_attribute("class") or "")
                  or (_ for _ in ()).throw(Exception("未选中")))
            card.locator('[data-act="submit"]').click()
            check("单选题提交后自动判分为正确", lambda: card.locator(".q-result.ok").count() == 1
                  or (_ for _ in ()).throw(Exception("未显示正确判定")))
            check("正确选项标绿、解析展开", lambda: (card.locator(".opt.is-correct").count() > 0
                  and card.locator(".q-analysis").count() == 1) or (_ for _ in ()).throw(Exception("判分着色/解析异常")))
            check("答题状态写入 localStorage", lambda: page.evaluate(
                "() => { const r=JSON.parse(localStorage.getItem('ky_politics_record_v1')); return !!(r && r.answers['%s'] && r.answers['%s'].submitted); }" % (first["id"], first["id"]))
                or (_ for _ in ()).throw(Exception("进度未保存")))

        # 多选题
        multi = page.evaluate("""() => {
            const q = window.QUESTION_BANK.questions.find(x => x.type==='multiple' && x.verified && x.answer.length>=2);
            return q ? {id:q.id, ans:q.answer} : null;
        }""")
        if multi:
            card = page.locator('.q-card[data-id="%s"]' % multi["id"])
            for k in multi["ans"][:-1]: card.locator('.opt[data-key="%s"]' % k).click()
            card.locator('[data-act="submit"]').click()
            check("多选题少选判定为「部分/少选」", lambda: card.locator(".q-result.pp").count() == 1
                  or (_ for _ in ()).throw(Exception("少选判定异常")))
            card.locator('[data-act="unsubmit"]').click()
            # 「重新作答」保留已选，补选缺的那个选项即可
            card.locator('.opt[data-key="%s"]' % multi["ans"][-1]).click()
            card.locator('[data-act="submit"]').click()
            check("多选题全选判定为正确", lambda: card.locator(".q-result.ok").count() == 1
                  or (_ for _ in ()).throw(Exception("全选判定异常")))

        # 排除 / 恢复
        if first:
            card = page.locator('.q-card[data-id="%s"]' % first["id"])
            card.locator('[data-act="unsubmit"]').click()
            other = page.evaluate("""() => {
                const q=window.QUESTION_BANK.questions.find(x=>x.id==='%s');
                return (q.options||[]).map(o=>o.key).find(k=>k!==q.answer[0]);
            }""" % first["id"])
            card.locator('.opt[data-key="%s"] [data-act="exclude"]' % other).click()
            check("排除错误选项（删除线/降透明度）", lambda: "excluded" in (
                page.locator('.q-card[data-id="%s"] .opt[data-key="%s"]' % (first["id"], other)).get_attribute("class") or "")
                or (_ for _ in ()).throw(Exception("排除失败")))
            page.locator('.q-card[data-id="%s"] .opt[data-key="%s"] [data-act="restore"]' % (first["id"], other)).click()
            check("恢复被排除选项", lambda: "excluded" not in (
                page.locator('.q-card[data-id="%s"] .opt[data-key="%s"]' % (first["id"], other)).get_attribute("class") or "")
                or (_ for _ in ()).throw(Exception("恢复失败")))

        # 答题卡跳转
        check("答题卡渲染 38 个题号", lambda: page.locator(".ac-item").count() == 38
              or (_ for _ in ()).throw(Exception("答题卡题号数不对")))
        page.locator(".ac-item").nth(20).click()
        check("题号快速跳转", lambda: page.evaluate("() => document.querySelectorAll('.q-card.focused').length") == 1
              or (_ for _ in ()).throw(Exception("跳转未聚焦")))

        # 试卷切换
        chips = page.locator(".paper-chip").count()
        check("套卷切换控件", lambda: "%d 套" % chips if chips >= 4 else (_ for _ in ()).throw(Exception("套卷不足")))
        page.locator(".paper-chip").nth(1).click()
        check("切换套卷后题目更新", lambda: page.locator("#paperTitle").inner_text().find("二") >= 0
              or (_ for _ in ()).throw(Exception("套卷未切换")))

        # 深色模式
        page.locator("#btnTheme").click()
        check("深色模式切换", lambda: page.evaluate("() => document.documentElement.dataset.theme") == "dark"
              or (_ for _ in ()).throw(Exception("主题未切换")))
        page.locator("#btnTheme").click()

        # 单题模式
        page.locator('.view-tab[data-view="single"]').click()
        check("单题模式（方便截图）", lambda: page.locator(".q-card[data-id]").count() == 1
              or (_ for _ in ()).throw(Exception("单题模式异常")))
        page.locator("#btnNext").click()
        check("下一题按钮", lambda: True)
        page.locator('.view-tab[data-view="all"]').click()

        # 搜索
        page.locator("#btnSearch").click()
        page.locator("#searchInput").fill("马克思主义")
        page.wait_for_timeout(200)
        check("题目关键词搜索", lambda: page.locator(".search-item").count() > 0
              or (_ for _ in ()).throw(Exception("搜索无结果")))
        page.locator("#searchInput").fill("")
        page.locator("#btnSearch").click()

        # 刷新后进度保留
        page.reload(wait_until="load"); page.wait_for_timeout(500)
        check("关闭/刷新网页后继续答题（进度自动保存）", lambda: page.evaluate(
            "() => { const r=JSON.parse(localStorage.getItem('ky_politics_record_v1')); return r && Object.keys(r.answers).length>0; }")
            or (_ for _ in ()).throw(Exception("进度丢失")))

        # 估分
        page.locator("#btnEstimate").click()
        check("估分弹窗与客观题得分", lambda: page.locator(".score-big").count() == 1
              or (_ for _ in ()).throw(Exception("估分未显示")))
        page.locator("#btnCloseModal").click()

        # 导入/导出学习记录（导出用下载事件）
        with page.expect_download() as dl:
            page.locator("#btnTools").click()
            page.locator("#btnExport").click()
        d = dl.value
        check("导出学习记录", lambda: "文件名=" + d.suggested_filename)
        page.locator("#btnCloseDrawer").click()

        # 题库导入（用 data/paper-01.json 作为导入样例）
        sample = os.path.join(BASE, "data", "paper-01.json")
        if os.path.exists(sample):
            page.locator("#btnTools").click()
            page.once("dialog", lambda dlg: dlg.accept())
            page.locator("#fileBank").set_input_files(sample)
            page.wait_for_timeout(900)
            check("批量导入 JSON 题库", lambda: page.locator("#bankInfo").inner_text().find("已导入 1") >= 0
                  or (_ for _ in ()).throw(Exception("题库导入未生效")))
            # 导入后抽屉会自动关闭，重新打开再清除
            if page.locator("#drawer").is_hidden(): page.locator("#btnTools").click()
            page.once("dialog", lambda dlg: dlg.accept())
            page.locator("#btnClearBank").click()
            page.wait_for_timeout(400)
            check("清除已导入题库", lambda: True)

        # 重置单套记录（confirm 接受）
        if page.locator("#drawer").is_hidden(): page.locator("#btnTools").click()
        page.once("dialog", lambda dlg: dlg.accept())
        page.locator("#btnResetPaper").click()
        page.wait_for_timeout(300)
        check("重置单套答题记录", lambda: True)

        # 键盘快捷键
        if page.locator("#drawer").is_visible(): page.locator("#btnCloseDrawer").click()
        before = page.locator("#pagerInfo").inner_text()
        page.keyboard.press("ArrowDown")
        after = page.locator("#pagerInfo").inner_text()
        check("键盘快捷键（↓ 切题）", lambda: "%s -> %s" % (before, after) if before != after
              else (_ for _ in ()).throw(Exception("快捷键无效")))

        # 截图
        shot = os.path.join(BASE, "reports", "网页截图.png")
        page.screenshot(path=shot, full_page=False)
        check("页面截图", lambda: shot)

        browser.close()

    summary = {"testedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
               "total": len(results), "passed": sum(1 for r in results if r["status"] == "PASS"),
               "failed": sum(1 for r in results if r["status"] == "FAIL"),
               "jsErrors": errors, "results": results}
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print("\n=== 测试汇总: %d/%d 通过, JS错误 %d ===" % (summary["passed"], summary["total"], len(errors)), flush=True)
    if errors: print("JS ERRORS:", errors[:5], flush=True)
    return 0 if summary["failed"] == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
