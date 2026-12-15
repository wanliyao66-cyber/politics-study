# 考研政治刷题网站 · 使用说明

一个**完全本地、离线可用**的个人刷题网站。把 `27肖秀荣四套卷` 两份 PDF 自动转成结构化题库，
以类似 [keesay.cn 政治真题](https://keesay.cn/politics/paper/politics-2024) 的方式进行交互式答题。

> 网站不嵌 PDF、不联网、不需要服务器 / 域名 / 登录 / 数据库 / AI API。
> 原始 PDF 保持原样，从未被修改、覆盖或删除。

---

## 一、快速开始

**双击 `启动网站.bat`，或直接双击 `index.html`。**

浏览器会以 `file://` 方式打开，即可开始刷题。推荐 Chrome / Edge。
所有答题进度自动保存在浏览器本地（localStorage），关掉网页再打开会继续。

---

## 二、界面与功能

### 答题
- 点击选项作答；**单选题**只能选一个，**多选题**可多选（全对才得分）。
- 每个选项右上角有「排除」按钮，可排除错误选项（删除线 + 降低透明度），点「恢复」撤销。
- 点「提交答案」自动判分：正确选项绿色、误选选项红色；少选显示「△ 少选，未得全分」。
- 点「查看解析」展开**完整答案解析／参考答案**，默认不展示答案，避免影响独立思考。
- 「重新作答」可撤销提交；材料分析题可输入个人作答、对照参考答案并自评（满分/一半/零分），**不做不可靠的自动判分**。
- 带「待校验」标签的题目**不自动判分**，并提示对照原卷核对。

### 一键复制题目及解析（2026-12-15 新增）
- 每道题目卡片**右上角**新增复制按钮（两个重叠方框图标），鼠标悬停显示「复制题目及解析」；整卷模式与单题模式均可使用。
- 点击后一次性复制当前题目的全部内容：套卷名称、题号 / 题型 / 分值、材料（如有）、完整题干、全部选项、正确答案、完整答案解析（主观题为参考答案），以及来源 PDF 文件名与页码。
- **直接读取结构化题库字段**（`stem` / `material` / `options` / `answer` / `analysis` / `source`），与解析是否展开无关：**即使解析处于折叠状态，也会同时复制题目、答案和完整解析**。
- 复制反馈：按钮变绿并切换为 ✓，提示文案变为「复制成功」，页面底部同时弹出「复制成功」轻提示（约 1.8 秒后恢复）。
- 离线剪贴板兼容：依次尝试 `navigator.clipboard.writeText` → 隐藏 `textarea` + `document.execCommand('copy')` → 手动复制弹窗（自动全选全文，按 Ctrl+C / ⌘+C 即可）。适配 Chrome / Edge 以 `file://` 本地打开的离线环境。
- 不联网、不引入任何 CDN；复制操作不会修改答题进度或学习记录。

### 导航
- 顶栏「第 1 套 ~ 第 4 套」自由切换套卷。
- 左侧**答题卡**用颜色直观展示每道题状态（正确/错误/少选/已答/待校验/自评），点击题号快速跳转。
- 「上一题 / 下一题」按钮、键盘 `↑` `↓` 切题、`←` `→` 切卷。
- 「整卷模式」一次列出全部题目（贴近参考网站，方便滚动刷题）；「单题模式」只显示一题，方便截图。
- 左栏可按**学科 / 年份 / 套卷 / 题型 / 章节**筛选，并可切换**顺序 / 随机**刷题。
- 顶栏放大镜或按 `/` 可**搜索题干、选项、解析关键词**。

### 学习进度
- 自动统计正确率、答对/答错/未完成数量、客观题得分；卷头进度条与答题卡同步。
- 底部「估分」查看本次卷面得分（客观 50 分 + 主观 50 分 = 100 分）。
- 右上角 ☰ 工具抽屉中：
  - **导出 / 导入学习记录**（避免清缓存丢数据）；
  - **重置单套试卷的答题记录**；
  - **导入 JSON 题库** / 清除已导入题库（新增试卷无需改网页）。

### 显示
- 浅色 / 深色模式；4 档字号；电脑端与移动端响应式布局。
- 题目卡片右上角标注分值，底部标注**原始 PDF 文件名与页码**，并有「查看原卷页」链接可直接打开该页扫描图核对。

### 键盘快捷键

| 键 | 作用 |
| --- | --- |
| `↑` `↓` | 上一题 / 下一题 |
| `←` `→` | 上一套 / 下一套 |
| `A` `B` `C` `D` | 选择 / 取消当前题选项 |
| `Enter` | 提交答案 |
| `Space` | 展开 / 收起解析 |
| `/` | 搜索题目 |
| `Esc` | 关闭弹窗 / 抽屉 |

---

## 三、目录结构

```
E:\工作台\考研刷题网站\
├── index.html                          网站入口，双击即用
├── 启动网站.bat                        一键启动
├── README.md                           本说明
├── AGENTS.md                           跨工具 AI 开发入口
├── .clinerules/memory-bank.md          AI 开发规则（Memory Bank 读取 / 更新机制）
├── .gitignore                          Git 忽略规则（敏感信息 / 私人数据 / 缓存 / 408OS 资料）
├── css/style.css                       样式（含深浅色主题）
├── js/
│   ├── question-bank.js               兼容 file:// 的 JS 题库（自动生成）
│   ├── app.js                          界面渲染与交互
│   ├── quiz.js                         答题 / 判分逻辑
│   └── storage.js                      进度保存 / 导入导出
├── data/
│   ├── questions.json                  统一题库（原始 JSON，可导入）
│   └── paper-01.json ~ paper-04.json    按套卷拆分
├── assets/images/paper_pNN.jpg         试卷扫描页压缩图（原卷核对用）
├── scripts/
│   ├── extract_pdf.py / refine_ocr.py / patch_ocr.py / match_answers.py
│   ├── validate_questions.py / test_site.py / test_copy.py / final_report.py
│   ├── analyze_pdf.py / dump_text.py / ocr_test.py
│   └── requirements.txt                Python 依赖
├── reports/                            校验 / 测试报告、待校验清单、网页与复制按钮截图
├── docs/context/                       项目上下文文档（统一归档，索引见 docs/context/README.md）
│   ├── README.md                       上下文索引与阅读 / 维护说明
│   ├── 项目说明.md                      项目介绍、现有功能、界面布局与使用方式
│   ├── 技术架构.md                      双链路架构、技术栈、数据流
│   ├── 代码结构.md                      目录结构、模块关系、DOM / 函数级代码定位
│   ├── 数据与开发规范.md                 数据结构、存储契约、接口、硬编码与开发规范
│   └── memory-bank/                    Cline 风格 Memory Bank（六份核心文档）
│       ├── projectbrief.md / productContext.md / systemPatterns.md
│       └── techContext.md / activeContext.md / progress.md
│
├── 以下仅本地保留，已由 .gitignore 排除，不进入 Git 仓库 ──────────────────────
├── temp/                               提取中间产物（OCR 行、页图、日志）
├── backups/                            修改前手工备份
├── .workbuddy/                         AI 工作区日志与长期记忆
├── 01_安装包与文件结构分析/ ~ 06_可运行Demo/、README_408OS.md   408OS 独立研究资料
└── 27肖秀荣四套卷【解析高清】.pdf / 27肖秀荣四套卷【试卷】(1).pdf   原始 PDF（只读数据源）
```

---

## 四、题库是怎么来的

| 文件 | 特征 | 处理方式 |
| --- | --- | --- |
| 解析高清 PDF | 40 页，**有文字层** | PyMuPDF 逐页提取「题号 → 答案 → 解析/参考答案」全文，逐字保留 |
| 试卷 PDF | 42 页，**无文字层**（纯扫描 JPEG，约 2200×3100） | 导出页图 → RapidOCR（onnxruntime）中文识别 → 结构化题号/题干/选项 |

- 按**套卷 + 题号**把试卷题目与解析 PDF 的答案精确匹配。
- 试卷说明行标明：1–16 单选（1 分）、17–33 多选（2 分）、34–38 材料分析（10 分），全卷 100 分。
- OCR 检测阶段偶有漏行，用 `refine_ocr.py` 对行距异常区域裁剪后**二次识别补回**，不推测、不编造任何文字。
- 凡存在漏行、选项缺失、答案异常等情况，一律标记「待校验」并列入 `reports/待校验题目.json`；网页端不对其自动判分。
- PDF 未标注学科/章节，按要求统一标为「待分类」，不臆造分类。

### 重新生成题库（可选）

使用已装好依赖的 Python 3.11（本机 `D:\python\python.exe`）：

```bat
D:\python\python.exe scripts\extract_pdf.py
D:\python\python.exe scripts\refine_ocr.py
D:\python\python.exe scripts\patch_ocr.py
D:\python\python.exe scripts\match_answers.py
D:\python\python.exe scripts\validate_questions.py
D:\python\python.exe scripts\test_site.py
D:\python\python.exe scripts\final_report.py
```

`extract_pdf.py` 的 OCR 结果按页缓存于 `temp/ocr_lines.json`，可断点续跑；只更新答案时加 `--answers-only`。

### 导入新题库

网页 ☰ → 「导入 JSON 题库」，选择符合以下结构的 JSON 即可（也可用 `data/paper-01.json` 作为模板）：

```json
{
  "papers": [{"id": 5, "name": "新试卷", "year": 2027}],
  "questions": [{
    "id": "p5-q1", "paper": 5, "no": 1,
    "type": "single", "typeName": "单项选择题",
    "subject": "待分类", "chapter": "待分类", "year": 2027,
    "stem": "题干", "material": "",
    "options": [{"key": "A", "text": "..."}, {"key": "B", "text": "..."},
                {"key": "C", "text": "..."}, {"key": "D", "text": "..."}],
    "answer": ["A"], "analysis": "解析全文", "score": 1,
    "source": {"question_pdf": "...", "question_page": 1},
    "verified": true, "verifyNotes": []
  }]
}
```

`type` 取 `single` / `multiple` / `subjective`；`verified: false` 的题目不会被自动判分。

---

## 五、本次交付统计

| 指标 | 数量 |
| --- | --- |
| 识别套卷 | 4 套（各 38 题，题号 1–38 连续、无漏题无重复） |
| 提取题目总数 | **152** |
| 单选 / 多选 / 材料分析 | 64 / 68 / 20 |
| 答案匹配数 | **152 / 152**（客观题答案 132/132 + 主观题参考答案 20/20） |
| 解析与参考答案匹配数 | **152 / 152**（解析全文约 4.4 万字） |
| 结构化选项总数 | 528 |
| 已校验题目 | 145 |
| 待校验题目 | **7**（独立清单 `reports/待校验题目.json`） |
| OCR 处理页数 | 42 页（另做局部二次识别补回 48 行 + 定向补回 4 行） |
| 功能自动化测试 | **28 / 28 通过，JavaScript 报错 0** |
| 一键复制功能测试（Chrome + Edge） | **28 / 28 通过**（覆盖单选 / 多选 / 材料分析、解析折叠与展开、切题切卷、单题 / 整卷、备用剪贴板方案、深浅色与移动端） |

### 新增「一键复制题目及解析」测试范围

`D:\python\python.exe scripts\test_copy.py` 在 Chrome 与 Edge 的 `file://` 离线环境下实测：

- 单选题、多选题、材料分析题：复制内容与预期逐字符一致，解析全文未截断；
- 解析折叠时复制成功，展开后复制内容与折叠时完全一致；
- 切换题目、切换套卷、单题模式 / 整卷模式后复制内容准确对应当前题目；
- `navigator.clipboard` 不可用时 `execCommand('copy')` 备用方案成功；自动复制全部失败时弹出手动复制弹窗；
- 悬停提示、复制成功反馈、深色模式、390px 移动端均正常，无横向溢出；
- 全程无网络请求、无 JS 报错，复制不修改学习进度记录。

详见 `reports/复制功能测试报告.md`。

详见 `reports/提取报告.md`、`reports/题库校验报告.md`、`reports/项目测试报告.md`。

---

## 六、注意事项

- 题干与选项来自中文 OCR，虽经二次补识，仍可能有极个别识别误差；每道题都提供「查看原卷页」链接核对，**以官方出版物为准**。
- 解析与参考答案来自 PDF 文字层，为逐字提取，未经改写。
- 学习进度存在浏览器 localStorage 中；清除浏览器数据前请先「导出学习记录」。
- 网站纯静态离线运行；`js/question-bank.js` 是 JS 格式题库，用于绕开浏览器对 `file://` 读取本地 JSON 的限制；`data/*.json` 保留原始 JSON 供核对与导入。
- 题目与解析仅供个人学习参考。

---

## 七、版本管理与 GitHub 仓库

- **远程仓库**：`origin` → `https://github.com/wanliyao66-cyber/politics-study.git`（GitHub 私有仓库），主分支 `main`。
- **已纳入版本管理**：`index.html`、`css/`、`js/`、`data/`、`assets/images/`、`scripts/`、`reports/`、`启动网站.bat`、`README.md`、`AGENTS.md`、`.clinerules/`、`docs/context/`、`.gitignore`。
- **仅本地保留（`.gitignore` 排除）**：两份原始 PDF、`temp/`、`backups/`、`.workbuddy/`、`01_*`～`06_*`、`README_408OS.md`，以及 `.env`、密钥 / 证书、凭据文件、依赖与缓存。
- **常用命令**（项目根目录）：

```bat
git status --short
git add <文件或目录>
git commit -m "说明"
git push origin main
```

- **约定**：提交前确认 `git status --short` 只包含预期文件；不提交任何密钥、密码、Token、个人账号或本机私有数据；不强制推送覆盖远程历史；更新上下文文档后与代码一并提交。
