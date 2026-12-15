# 系统模式（systemPatterns.md）

> **Memory Bank 层级**：第三层（系统架构、关键技术决策、设计模式、组件关系、数据结构、关键代码路径）
> **最后更新**：2026-12-15
> **事实基线**：当前工作区源码；行号对应 2026-12-15 快照（`index.html` 187 行、`css/style.css` 443 行、`js/storage.js` 82 行、`js/quiz.js` 272 行、`js/app.js` 697 行）
> **何时更新**：修改模块边界、加载顺序、数据结构、存储 key、判分/复制等核心逻辑、目录结构或新增脚本时。修改代码行数后需刷新受影响的行号。
> **深度参考**：`docs/context/技术架构.md`、`代码结构.md`、`数据与开发规范.md`。

---

## 1. 架构总览

项目由两条互相解耦的链路组成：

1. **浏览器运行时（产品本体）**：纯静态 HTML + CSS + 原生 JS，`file://` 直接打开；无 HTTP 服务、后端、数据库、账号、网络请求；状态在浏览器内存与 `localStorage`。
2. **离线数据构建链（开发工具）**：Python 脚本把两份原始 PDF 转为结构化题库，生成 `data/*.json` 与 `js/question-bank.js`，产出校验/测试报告；不参与网页运行时。

```mermaid
flowchart TB
  subgraph Runtime["浏览器运行时（file:// 离线）"]
    HTML["index.html<br/>页面骨架 + 脚本顺序"]
    CSS["css/style.css<br/>主题 / 字号 / 响应式 / 打印"]
    QB["js/question-bank.js<br/>window.QUESTION_BANK"]
    ST["js/storage.js<br/>window.Storage"]
    QZ["js/quiz.js<br/>window.Quiz"]
    APP["js/app.js<br/>IIFE：状态 / 渲染 / 事件"]
    LS[("localStorage<br/>record / imported_bank / prefs")]
    IMG["assets/images/paper_pNN.jpg<br/>原卷核对图"]
    HTML --> CSS
    HTML --> QB
    HTML --> ST
    HTML --> QZ
    HTML --> APP
    QB --> APP
    APP --> QZ
    QZ --> ST
    APP --> LS
    ST --> LS
    APP --> IMG
  end

  subgraph Build["离线数据构建链（Python 3.11）"]
    PDF1["试卷 PDF（42页扫描）"] --> EX["extract_pdf.py"]
    PDF2["解析 PDF（40页文字层）"] --> EX
    EX --> TMP["temp/answers_raw.json<br/>temp/ocr_lines.json<br/>temp/page_images/"]
    TMP --> RF["refine_ocr.py"] --> PT["patch_ocr.py"] --> MA["match_answers.py"]
    MA --> DATA["data/questions.json<br/>data/paper-01..04.json"]
    MA --> JSB["js/question-bank.js"]
    MA --> RPT["reports/待校验题目.json"]
    DATA --> VAL["validate_questions.py"]
    DATA --> TESTS["test_site.py / test_copy.py / final_report.py"]
  end
```

---

## 2. 关键架构决策

| 决策 | 原因 | 约束/后果 |
| --- | --- | --- |
| 题库以 `js/question-bank.js`（`window.QUESTION_BANK = {...}`）加载，而非 `fetch` 本地 JSON | 浏览器在 `file://` 下会拦截 `fetch`/XHR 读取本地 JSON，且 ES Module 受 CORS 限制 | 脚本必须经典 `<script>` 按序加载；题库修改需重建该文件；`data/*.json` 仅作真源、校验与导入模板 |
| 无框架、无打包器，ES5 风格 `var` + IIFE，模块挂 `window` | 保持零构建、可双击运行、长期可维护 | 新代码遵循既有风格；实际使用了 `closest`、`padStart`、`findIndex` 等现代 DOM/JS API，需现代 Chrome/Edge |
| 逻辑与界面分离：`quiz.js` 不碰 DOM，`app.js` 是唯一渲染层 | 判分/统计/复制文本可独立理解与测试 | `Quiz.init(bank, record)` 注入引用；`app.js` 显式调用渲染函数刷新界面 |
| 无响应式框架：状态变化后显式局部/全量重渲染 | 规模小（152 题，单卷 38 卡），字符串模板 + `innerHTML` 足够且简单 | 每次动作后调用 `renderHead/renderAnswerCard/renderQuestions/renderFooter` 或 `renderAll`；新增动作须自行触发刷新 |
| 事件委托在 `#questionList` 上通过 `data-act` 分发 | 卡片批量渲染，避免逐个绑定 | 新增按钮要同时改模板、`handleAction` 分支、重渲染与测试；主观题输入走独立 `input` 监听 |
| 全量 `localStorage` 同步保存 | 逻辑简单，刷新不丢进度 | 每次 `persist()` 都序列化整个 `record`；容量异常只 `console.warn` 返回 `false` |
| 主观题不自动判分、待校验题不判分 | 可靠性优先，避免误导 | 主观题仅 10/5/0 自评；`verified === false` 的客观题提交只置 `submitted:true, correct:null` |
| 复制文本由结构化字段生成，与 DOM/展开状态解耦 | 折叠时也要复制完整解析 | 改格式必须同步独立预期 `scripts/test_copy.py` 的 `expected_copy` |
| 题目 id `p{paper}-q{no}` 作持久化外键 | 学习记录、导入覆盖、重置前缀都依赖它 | 不随意改内置题 id；改结构需兼容旧记录 |
| 固定种子随机（`paperNo * 9301 + 49297` + LCG + Fisher-Yates） | 刷新/切回后随机顺序可复现，便于继续刷题 | 不是真随机；筛选叠加在洗牌结果上 |
| 原始 PDF 只读、构建物可重建 | 保护源数据；网页轻量 | 不嵌入 PDF；原卷核对用 `assets/images/` 压缩图（宽 1200，JPEG q82） |

---

## 3. 目录结构与角色

```text
E:\工作台\考研刷题网站\
├─ index.html                      运行时入口：DOM 骨架 + 4 个经典脚本（187 行）
├─ 启动网站.bat                    Windows 一键用默认浏览器打开 index.html
├─ README.md                       用户使用说明（功能、目录、题库来源、重建步骤、测试统计、Git 说明）
├─ AGENTS.md                       跨工具 AI 入口（指向 docs/context 与规则）
├─ .clinerules/memory-bank.md      Memory Bank 读取/更新规则（项目 AI 开发规则）
├─ .gitignore                      Git 忽略规则（敏感信息/私人数据/缓存/408OS 资料）
├─ docs/context/                   项目上下文文档统一归档
│  ├─ README.md                    上下文索引与阅读/维护说明
│  ├─ 项目说明.md / 技术架构.md / 代码结构.md / 数据与开发规范.md   四份深度上下文文档
│  └─ memory-bank/                 Cline 风格 Memory Bank（6 份核心文档）
├─ css/
│  └─ style.css                    主题变量、布局、卡片、复制、抽屉/弹窗、响应式、打印（443 行）
├─ js/
│  ├─ question-bank.js             自动生成内置题库（window.QUESTION_BANK，约 331KB，3 行）
│  ├─ storage.js                   localStorage 封装（window.Storage，82 行）
│  ├─ quiz.js                      状态机/判分/排序/搜索/复制文本/统计（window.Quiz，272 行）
│  └─ app.js                       界面状态、渲染、事件、主题、导入导出（私有 IIFE，697 行）
├─ data/
│  ├─ questions.json               统一题库真源（{meta, papers, questions}，152 题）
│  └─ paper-01.json ~ paper-04.json 按套卷拆分（{meta, questions}，各 38 题，无 papers）
├─ assets/images/
│  └─ paper_p01.jpg ~ paper_p42.jpg 试卷扫描页压缩图（宽 1200）
├─ scripts/                        Python 构建、校验、测试脚本（11 个 .py + requirements.txt）
├─ reports/                        校验/测试报告、待校验清单、截图（11 个文件）
├─ 以下仅本地保留（.gitignore 排除，不入库）：
├─ temp/                           PDF/OCR 中间产物与缓存（约 155MB，非运行时依赖）
├─ backups/                        修改前手工备份（如 2026-12-15_新增一键复制功能/）
├─ .workbuddy/                     AI 工作区日志与长期记忆
├─ 01_安装包与文件结构分析/ ~ 06_可运行Demo/、README_408OS.md   408OS 研究资料（非刷题站运行时，勿改）
├─ 27肖秀荣四套卷【试卷】(1).pdf     原始试卷（42 页扫描，只读数据源）
└─ 27肖秀荣四套卷【解析高清】.pdf     原始解析（40 页文字层，只读数据源）
```

**运行必需**：`index.html`、`css/style.css`、`js/question-bank.js`、`js/storage.js`、`js/quiz.js`、`js/app.js`；可选展示资源：`assets/images/`。其余目录均非运行时依赖。

---

## 4. 模块关系与加载顺序

`index.html` 底部固定顺序（182–185 行）：

```html
<script src="js/question-bank.js"></script>
<script src="js/storage.js"></script>
<script src="js/quiz.js"></script>
<script src="js/app.js"></script>
```

| 顺序 | 文件 | 对外暴露 | 职责 | 依赖 |
| --- | --- | --- | --- | --- |
| 1 | `js/question-bank.js` | `window.QUESTION_BANK` | 纯数据快照，结构与 `data/questions.json` 一致 | 无 |
| 2 | `js/storage.js` | `window.Storage` | 3 个 `localStorage` key 的读写、导入导出、重置 | `localStorage` |
| 3 | `js/quiz.js` | `window.Quiz` | 与界面无关的状态机、判分、排序/筛选/搜索、复制文本、统计估分 | `init(bank, record)` 注入；持久化调用 `window.Storage.saveRecord` |
| 4 | `js/app.js` | 无（私有 IIFE） | 加载/合并题库、`ui` 状态、事件绑定、DOM 渲染、主题字号、抽屉/弹窗、复制交互、导入导出入口 | 前三个全局对象 + `index.html` 的 DOM id |

**依赖方向**：`app → quiz → storage → localStorage`；`app → storage`，`app → QUESTION_BANK`。`storage` 不依赖 `quiz`；`quiz` 不触碰 DOM；没有事件总线/响应式绑定，状态变化后由 `app` 显式重渲染。`quiz.js` 通过 `window.Storage.saveRecord(record)` 保存其持有的 `record` 引用（与 `app.RECORD` 为同一对象）。

---

## 5. 运行时状态与数据结构

### 5.1 `app.js` 私有状态

| 变量 | 含义 |
| --- | --- |
| `BANK` | 合并后的题库：`{meta, papers, questions}`（内置 + 已导入包） |
| `RECORD` | 学习记录对象，与 `Quiz` 内部 `record` 同一引用 |
| `PREFS` | 界面偏好 `{theme, font, view, mode}` |
| `ui.paper` | 当前套卷 id；启动优先取 `RECORD.paper`（有效时），否则最小套卷 id |
| `ui.index` | 当前题在 `ui.order` 中的下标 |
| `ui.order` | 当前卷按顺序/随机排列后再经筛选的题目数组 |
| `ui.view` | `all`（整卷）或 `single`（单题），持久化 |
| `ui.mode` | `sequential` 或 `random`，持久化 |
| `ui.filters` | `{subject, year, paper, type, chapter}`，仅内存；`paper` 不参与 `refreshOrder` 过滤 |

### 5.2 题库数据结构

`data/questions.json` / `window.QUESTION_BANK`：

```json
{
  "meta": {
    "name": "2027 考研政治终极预测 4 套卷",
    "generated": "2026-12-13 16:01",
    "source_pdfs": ["27肖秀荣四套卷【试卷】(1).pdf", "27肖秀荣四套卷【解析高清】.pdf"],
    "question_count": 152, "paper_count": 4, "answer_matched": 152, "pending_count": 7
  },
  "papers": [
    { "id": 1, "name": "2027 考研政治终极预测 4 套卷（一）", "year": 2027, "subject": "待分类", "questionCount": 38 }
  ],
  "questions": [
    {
      "id": "p1-q1", "paper": 1, "paperName": "2027 考研政治终极预测 4 套卷（一）", "no": 1,
      "type": "single", "typeName": "单项选择题",
      "subject": "待分类", "chapter": "待分类", "year": 2027,
      "stem": "……", "material": "",
      "options": [{"key": "A", "text": "……"}, {"key": "B", "text": "……"}, {"key": "C", "text": "……"}, {"key": "D", "text": "……"}],
      "answer": ["B"], "analysis": "……", "score": 1,
      "source": {"question_pdf": "…", "question_page": 1, "answer_pdf": "…", "answer_page": 1},
      "verified": true, "verifyNotes": []
    }
  ]
}
```

字段约束要点：

| 字段 | 约束 |
| --- | --- |
| `id` | 唯一，`p{paper}-q{no}`；是 `RECORD.answers` 的 key，不可随意改 |
| `type` / `typeName` | `single`/`multiple`/`subjective`；展示名「单项选择题 / 多项选择题 / 材料分析题」 |
| `subject` / `chapter` / `year` | 当前全为「待分类」/「待分类」/`2027`；筛选下拉从全库唯一值动态生成 |
| `stem` / `material` | 题干（主观题为设问）；材料无则 `""` |
| `options` | 客观题 A–D 四项且文本非空；主观题 `[]` |
| `answer` | 大写字母数组；单选 1 个、多选 2–4 个且属于 A–D；主观题 `[]` |
| `analysis` | 客观题答案解析、主观题参考答案，非空并保留换行 |
| `score` | 单选 1、多选 2、材料分析 10 |
| `source` | `question_pdf`、`question_page`、`answer_pdf`、`answer_page`（页码整数，`answer_page` 可为 `null`） |
| `verified` / `verifyNotes` | `false` 时显示待校验且不判分；`verifyNotes` 为原因数组（已校验为空数组） |

`data/paper-0N.json` 顶层为 `{meta, questions}`：`meta` 在公共 meta 基础上多 `paper`、`paperName`；**无 `papers` 数组**；题目与主库该卷逐字段一致。

**当前数据快照**：4 套 × 38 题 = 152（单选 64、多选 68、材料分析 20）；528 个选项；解析合计约 4.4 万字；已校验 145、待校验 7（`p1-q34`、`p2-q35`、`p2-q38`、`p3-q2`、`p3-q36`、`p3-q38`、`p4-q38`）；其中仅 `p3-q2` 是待校验客观题（单选），其余 6 题为主观题。题号 1–16 单选 1 分、17–33 多选 2 分、34–38 材料分析 10 分，每卷客观 50 + 主观 50 = 100。

### 5.3 `localStorage` 运行时数据

| key | 类型 | 默认/空值 | 说明 |
| --- | --- | --- | --- |
| `ky_politics_record_v1` | object | `{version:1, updated:"", answers:{}, paper:1, current:1}` | 学习记录 |
| `ky_politics_imported_bank_v1` | array | `[]` | 已导入题库包数组，每项含 `questions`、可选 `papers`、`sourceFile` |
| `ky_politics_prefs_v1` | object | `{theme:"light", font:"normal", view:"all", mode:"sequential"}` | 界面偏好 |

**Record**：

```json
{
  "version": 1,
  "updated": "2026-12-15T04:20:00.000Z",
  "answers": {
    "p1-q1": {
      "selected": ["B"], "excluded": ["A"],
      "submitted": true, "correct": true, "partial": false,
      "self": "", "selfScore": null, "analysisOpen": true
    }
  },
  "paper": 1,
  "current": 1
}
```

| 字段 | 说明 |
| --- | --- |
| `updated` | 每次 `saveRecord()` 写 `new Date().toISOString()` |
| `answers[id]` | 题 id → 答题状态；由 `Quiz.state(id)` 懒创建默认状态 `{selected:[],excluded:[],submitted:false,correct:null,partial:false,self:"",selfScore:null,analysisOpen:false}`（不立即保存，但 `cardHtml` 渲染每张卡片都会调用它） |
| `selected` / `excluded` | 已选 / 已排除选项 key 数组，互斥 |
| `submitted` / `correct` / `partial` | 客观题提交、全对、少选标记；主观题不使用 |
| `self` / `selfScore` | 主观题个人作答文本 / 自评分数（number 或 `null`） |
| `analysisOpen` | 解析是否展开；提交客观题自动 `true`，重新作答置 `false` |
| `paper` | 上次套卷 id，启动时优先恢复 |
| `current` | 最近跳转/翻题题号；会写入但**启动时不恢复当前题位置** |

**重要**：不能以 `answers` 中是否存在 key 判断是否已作答，应检查 `submitted`、`selected.length`、`selfScore` 等字段。导出包装为 `{type:"ky-politics-record", version:1, exportedAt, record}`；导入兼容包装与裸记录，仅校验 `rec.answers` 为对象。

**Prefs**：`theme: light|dark`；`font: normal|small|large|xlarge`；`view: all|single`；`mode: sequential|random`。筛选条件、当前题索引、抽屉/搜索开关不持久化。

---

## 6. 关键代码路径（按修改场景）

### 6.1 `index.html` 节点地图

| 区域 | 行号 | 关键 id / class |
| --- | --- | --- |
| 顶部栏 | 11–28 | `#topbar`、`#brandHome`、`#paperSwitch`、`#btnSearch`、`#btnTheme`（`#themeIcon`）、`#btnFont`、`#btnTools` |
| 搜索栏 | 30–34 | `#searchbar[hidden]`、`#searchInput`、`#searchResults` |
| 答题卡 | 40–55 | `#sidebar`、`#sideProgress`、`#scoreMini`、`#answerCard`、`.legend` |
| 筛选 | 57–78 | `#filterCard`、`#btnClearFilter`、`#fSubject`、`#fYear`、`#fPaper`、`#fType`、`#fChapter`、`.mode-btn[data-mode]` |
| 卷头与视图 | 82–95 | `#main`、`#breadcrumb`、`#paperTitle`、`#paperMeta`、`#progressFill`、`#progressText`、`.view-tab[data-view]` |
| 题目与翻页 | 97–107 | `#questionList`、`#pager`、`#btnPrev`、`#pagerInfo`、`#btnNext`、`#disclaimer` |
| 底栏 | 111–120 | `#fbScore`、`#btnEstimate`、`#fbStat` |
| 抽屉 | 122–166 | `#drawerMask`、`#drawer`、`#btnCloseDrawer`、`#btnExport/#btnImport/#btnResetPaper`、`#btnImportBank/#btnClearBank/#bankInfo`、`#btnTheme2/#btnFont2/#fontTip` |
| 反馈/弹窗/文件 | 168–180 | `#copyToast`、`#modalMask`、`#modal`、`#modalBody`、`#btnCloseModal`、`#fileRecord`、`#fileBank[multiple]` |
| 脚本 | 182–185 | 固定加载顺序 |

### 6.2 启动路径

`init()`（`app.js` 674–696）→ `loadBank()`（24–43，内置 + 导入包合并）→ `Storage.loadRecord()` / `Storage.loadPrefs()` → `Quiz.init(BANK, RECORD)` → 恢复 `ui.paper/view/mode` → `applyTheme` / `applyFont` → `renderFilters()` → `refreshOrder(false)` → `bind()` → `renderAll(false)`。DOM 未就绪时监听 `DOMContentLoaded`。

`loadBank()` 合并规则：复制内置 `meta/papers/questions`；对每个导入包跳过无 `questions` 数组项；逐题按 `id` 查找，同 `id` **整题替换**，否则追加；导入包 `papers` 按 `id` 去重追加（不覆盖内置试卷）；后导入覆盖先导入。

### 6.3 `app.js` 函数地图

| 行号 | 函数/变量 | 职责 |
| --- | --- | --- |
| 7–21 | `BANK, RECORD, PREFS, ui`、`$`、`esc`、`el` | 状态与工具（`esc` 转义 HTML；`el` 用 `innerHTML`） |
| 24–43 | `loadBank()` | 合并内置与导入题库 |
| 45–53 | `paperName(no)`、`paperIds()` | 套卷名称回退；从题目提取去重排序的套卷 id |
| 56–69 | `refreshOrder(keepIndex)` | `Quiz.paperQuestions(ui.paper, ui.mode)` 后按 `type/subject/year/chapter` 过滤；不读取 `filters.paper` |
| 73–82 | `renderPaperSwitch()` | 顶栏套卷胶囊 |
| 84–97 | `renderHead()` | 标题、面包屑、元信息、进度条与进度文字（含待校验） |
| 100–117 | `renderAnswerCard()` | 38 个题号、状态类、当前高亮、完成数、客观小分 |
| 119–143 | `uniq`、`fillSelect`、`renderFilters()` | 从全库生成 5 个下拉并回填 |
| 146–154 | `qSourceHtml(q)` | 来源文案与 `assets/images/paper_pNN.jpg` 链接（页码补零两位） |
| 156–176 | `optionHtml(q, o, s, graded)` | 选项选中/排除/判分样式与排除恢复按钮 |
| 178–186 | `analysisHtml(q, s)` | 展开后的「正确答案 + 解析」或「参考答案」 |
| 188–198 | `copyBtnHtml()` | 复制按钮 SVG（复制/对勾）、`data-tip`、`aria-label` |
| 200–261 | `cardHtml(q, isFocus)` | 单题卡片完整模板（含标签、待校验提示、材料、题干、选项/主观作答、操作行、解析） |
| 263–279 | `renderQuestions(scrollToFocus)` | 整卷渲染 `ui.order` 或单题当前题；空列表提示；调用 `renderPager`；可选滚动聚焦 |
| 281–291 | `renderPager()`、`scrollFocused()` | 页码与上下题禁用态；当前卡片 `scrollIntoView` |
| 294–304 | `renderFooter()`、`renderAll(scroll)` | 底栏统计；依次刷新套卷切换/卷头/答题卡/题目/底栏 |
| 307–313 | `switchPaper(no)` | 改 `ui.paper/index`、写 `RECORD.paper` 保存、重算顺序、全量渲染、滚回顶部 |
| 315–328 | `jumpTo(id)` | 跨卷先切卷；被筛选隐藏则 `clearFilters()`；写 `RECORD.current`；局部刷新 |
| 330–338 | `go(delta)` | 上下题；越界返回；写 `RECORD.current`；刷新答题卡/列表/底栏 |
| 340–343 | `clearFilters()` | 重置 `ui.filters` 与 5 个下拉为 `all` |
| 346–365 | `showCopyToast()`、`markCopied(btn)` | 轻提示与按钮成功态，约 1.8 秒复原 |
| 367–386 | `legacyCopy(text)` | 隐藏只读 `textarea` + `execCommand('copy')` |
| 388–400 | `showCopyFallback(text)` | 复用 `#modal` 展示只读全文并全选，改标题为「手动复制题目及解析」 |
| 402–415 | `copyToClipboard(text, done)` | 三级降级调度 |
| 417–425 | `copyQuestion(id, btn)` | 取套卷标题 → `Quiz.formatCopy` → 复制 → 成功反馈 |
| 427–446 | `handleAction(act, key, card, value, ev, trigger)` | `data-act` 分发：`copy/select/exclude/restore/clear-ex/submit/unsubmit/analysis/selfscore`；末尾局部重渲染 |
| 449–464 | `applyTheme`、`FONTS`、`applyFont`、`cycleFont` | 主题/字号切换并写偏好 |
| 467–484 | `showEstimate()`、`row()` | 估分弹窗（恢复标题「本次卷面估分」） |
| 487–500 | `download()`、`showBankInfo()` | Blob 下载；题库统计信息文案 |
| 503–671 | `bind()` | 全部事件绑定（题目列表委托、翻页、主题字号、视图/模式、筛选、抽屉弹窗、导入导出、重置、搜索、快捷键） |
| 674–696 | `init()` + 启动判断 | 初始化 |

`bind()` 关键位置：题目列表 click 503–510；主观题 input 511–516；卡片聚焦同步 518–524；视图 tabs 533–540；模式按钮 541–548；筛选 550–557；抽屉/弹窗 560–565；导出/导入记录 567–581；重置本套 582–585；导入/清除题库 586–615；搜索 617–643；键盘快捷键 645–670。

### 6.4 `quiz.js` 函数地图

| 行号 | 函数 | 职责与要点 |
| --- | --- | --- |
| 10–12 | `bank`, `record`, `qid(paper, no)` | 注入引用；id 生成 `p{paper}-q{no}` |
| 14–26 | `state(id)` | 懒创建并返回 `record.answers[id]`，兼容旧数据补齐 `selected/excluded` 数组；不持久化 |
| 28–37 | `getById`, `isObjective`, `isGradable` | 按 id 线性查找；`single/multiple` 为客观；`isObjective && verified !== false` 可判分 |
| 39–70 | `toggle`, `exclude`, `restore`, `clearExcluded` | 选择（单选替换、多选增删；提交后锁定；重新选中自动取消排除）、排除、恢复、清空排除；每次 `persist()` |
| 72–74 | `setSelf`, `setSelfScore`, `setAnalysisOpen` | 主观作答、自评、解析展开；保存 |
| 77–103 | `submit(id)` | 不可判分：置 `submitted=true, correct=null` 返回 `{graded:false, reason:'pending'\|'subjective'}`；可判分：排序比对得 `correct/partial`，置 `submitted=true, analysisOpen=true`，返回 `{graded:true, correct, partial, correctKeys, wrongKeys, reason:''}` |
| 106–110 | `unsubmit(id)` | 清 `submitted/correct/partial/analysisOpen`，保留已选/排除/作答/自评 |
| 112 | `persist()` | `window.Storage && Storage.saveRecord(record)` |
| 115–126 | `paperQuestions(paperNo, mode)` | 按卷取题按 `no` 排序；`random` 模式固定种子洗牌 |
| 129–138 | `filterQuestions(f)` | 全库多条件过滤辅助；**当前 `app.js` 未调用**（`refreshOrder` 自行过滤） |
| 140–147 | `search(kw)` | 小写子串匹配题干/材料/解析/选项文本 |
| 154–200 | `formatCopy(q, paperTitle)` | 生成复制纯文本，见 6.6 |
| 203–215 | `cardStatus(q)` | 返回 `''/pending/done/correct/wrong/partial/self`；`verified:false` 优先 `pending` |
| 217–238 | `stats(paperNo)` | `{total, objective, subjective, answered, correct, wrong, partial, unanswered, pending, selfGraded}`；`pending` 只计待校验客观题 |
| 241–259 | `estimate(paperNo)` | 客观题只给 `submitted && correct===true` 计分；主观题累加 `typeof selfScore === 'number'`；返回得分、满分、`wrongIds` |
| 261–271 | `window.Quiz` 导出 | 上述公开方法 |

### 6.5 答题与判分数据流

```text
点击选项/按钮或快捷键
  → #questionList 委托 click → handleAction(act, key, card, value, ev, trigger)
  → Quiz.toggle/exclude/restore/clearExcluded/submit/unsubmit/setAnalysisOpen/setSelfScore
  → 修改 RECORD.answers[q.id] → Quiz.persist() → Storage.saveRecord(RECORD)
  → renderHead() + renderAnswerCard() + renderQuestions(false) + renderFooter()
```

判分细节：`submit()` 将 `selected` 与 `answer` 各自 `slice().sort()` 后逐项比较；`exact` 为长度相同且每项相等；`partial = !exact && q.type === 'multiple' && sel.length > 0 && allInAnswer && sel.length < sortedAns.length`；`correct = exact`。`unsubmit` 后保留已选。待校验客观题点提交仍写 `submitted:true, correct:null`，`stats()` 仍计入 `pending` 而非 `answered`；`estimate()` 仅计 `correct === true`。

### 6.6 一键复制数据流

```text
点击 .q-card 右上角 .copy-btn（data-act="copy"）
  → #questionList 委托 click → handleAction('copy', ...)（ev.stopPropagation()）
  → copyQuestion(q.id, btn)
  → 取套卷标题：BANK.papers 同 id 的 name，否则 q.paperName，否则「第 N 套卷」
  → Quiz.formatCopy(q, title)   // 纯字段拼装，不依赖 DOM/analysisOpen
  → copyToClipboard(text, cb)
       1) navigator.clipboard.writeText(text) 成功 → cb(true)
       2) 失败/不存在 → legacyCopy()（只读 textarea + execCommand('copy')）成功 → cb(true)
       3) 仍失败 → showCopyFallback(text)：复用 #modal 展示全文并全选 → cb(false)
  → 成功：markCopied(btn)（.copied、data-tip="复制成功"，1.8s 复原）
          + showCopyToast('复制成功')（.show，1.8s 复原）
  → 失败：showCopyFallback 内 showCopyToast('自动复制失败，请手动复制', warn)
```

`formatCopy` 输出段（段间单换行，条件不满足整段省略）：`【标题】` → `第{no}题（{typeName}，{score}分）` → `【材料】`（material 非空）→ `【题目】` → `【选项】`（options 非空，每行 `{key}. {text}`）→ `【正确答案】`（answer 非空）→ `【答案解析】`（客观）/`【参考答案】`（主观）→ `【来源】`（有 `question_pdf` 或 `answer_pdf` 时，两行「试卷：…」「解析：…」，有页码追加 ` 第 {page} 页`）。不含 `self`/`selfScore`/对错状态。

**注意**：`handleAction('copy')` 的 `stopPropagation()` 不会阻止同一 `#questionList` 上后注册的聚焦同步监听（518–524），因此整卷模式下点非当前题复制按钮会把 `ui.index` 切到该卡片并刷新答题卡/页码（不改 `RECORD`，不重绘题目卡片）。

### 6.7 导航、筛选、搜索、导入导出

- **切卷** `switchPaper(no)`：`ui.paper=no; ui.index=0; RECORD.paper=no` 保存 → `refreshOrder(false)` → `renderAll(false)` → 滚回顶部；不重置筛选。
- **筛选**：`fType/fSubject/fYear/fChapter` 写入 `ui.filters` → `refreshOrder(false)` → `renderQuestions(true)`；`fPaper` 选非 `all` 时直接 `switchPaper(Number(value))` 返回；`refreshOrder` 不读取 `f.paper`（语义为切卷）；顶栏切卷不回写该下拉。
- **搜索**：`Quiz.search(kw)` 全库匹配 → 前 40 条渲染；点击/`Enter` → `jumpTo(id)`（跨卷先切卷；被筛选隐藏则 `clearFilters()`；设置 `ui.index` 与 `RECORD.current` 后局部刷新）。
- **导出记录**：`Storage.exportRecord()` → `Blob` → 临时 `<a download>`。
- **导入记录**：`#fileRecord` → `FileReader.readAsText(utf-8)` → `Storage.importRecord` → `Quiz.init(BANK, RECORD)` → `ui.paper = RECORD.paper || 1`（不校验该卷是否存在）→ `refreshOrder` → `renderAll`。
- **重置本套**：`confirm` → `Storage.resetPaper(RECORD, ui.paper)`（删除 `answers` 中 `p{paper}-` 前缀 key）→ `renderAll(false)`。
- **导入题库**：`#fileBank`（multiple）→ 逐文件解析，归一为 `{questions, papers?}` 并加 `sourceFile` → `Storage.saveImportedBank(packs)` → `loadBank()` / `Quiz.init` → `renderFilters` / `refreshOrder` / `renderAll`；只校验 `questions` 非空数组。
- **清除导入题库**：`confirm` → `Storage.clearImportedBank()` → 重新 `loadBank/Quiz.init` → 重建界面。

### 6.8 `storage.js` 接口

| 行号 | 成员 | 语义 |
| --- | --- | --- |
| 8–10 | `K_RECORD`, `K_BANK`, `K_PREFS` | 见 5.3 |
| 12–25 | `read`, `write` | try/catch 包裹 `localStorage` + JSON；读失败返回 fallback；写失败 `console.warn` 并返回 `false` |
| 26–28 | `blankRecord()` | 空白记录 |
| 32–40 | `loadRecord()`, `saveRecord(rec)` | 校验 `answers` 对象；保存前写 `updated` |
| 42–49 | `resetPaper(rec, paperNo)` | 删除 `p{paperNo}-*` 并保存 |
| 50–64 | `exportRecord()`, `importRecord(text)` | 导出包装（2 空格缩进）；导入支持包装/裸记录，仅校验 `answers` 对象 |
| 67–72 | `loadImportedBank`, `saveImportedBank`, `clearImportedBank` | 读写数组包；清除直接 `removeItem` |
| 75–78 | `loadPrefs()`, `savePrefs(p)` | 默认偏好 |
| 81 | `window.Storage = Storage` | 导出 |

### 6.9 DOM `data-*` 协议

| 协议 | 位置 | 语义 |
| --- | --- | --- |
| `.q-card[data-id]` / `#q-{id}` | 题目卡片 | 读取题 id / 滚动锚点 |
| `.opt[data-key]` + `data-act="select"` | 选项行 | 切换选中（提交后内部锁定） |
| `data-act="exclude"` / `"restore"` + `data-key` | 选项内小按钮 | 排除 / 恢复并阻止冒泡 |
| `data-act="clear-ex"` | 操作行 | 清空全部排除项 |
| `data-act="submit"` / `"unsubmit"` | 操作行 | 提交 / 重新作答 |
| `data-act="analysis"` | 操作行 | 切换解析展开 |
| `data-act="selfscore"` + `data-v` | 主观题自评 | 写入 `selfScore` |
| `data-act="self"`（textarea） | 主观题作答框 | `input` 事件调用 `Quiz.setSelf`，不走 click |
| `data-act="copy"` | 卡片头 `.copy-btn` | 复制当前题 |
| `.view-tab[data-view]` / `.mode-btn[data-mode]` | 视图/模式按钮 | 切换并保存偏好 |

新增操作按钮时需同时补模板、`handleAction` 分支、重渲染与测试。

---

## 7. 样式与视觉结构（`css/style.css`）

| 行号 | 区块 | 内容 |
| --- | --- | --- |
| 6–65 | 变量与主题 | `:root` 浅色变量（`--bg`、`--bg-panel`、`--text`、`--accent`、`--correct`、`--wrong`、`--partial`、`--warn`、`--fs-base` 等）、`[data-theme="dark"]` 覆盖、`[data-font=small|large|xlarge]` 字号/行高 |
| 67–84 | 基础重置 | `box-sizing`、body 字体背景、控件继承、`[hidden]{display:none!important}` |
| 86–121 | 顶栏 | sticky 顶栏、品牌、套卷胶囊、图标按钮 |
| 123–143 | 搜索 | 搜索栏与结果浮层 |
| 145–190 | 布局与侧栏 | 1280px 双栏网格（224px + 1fr + 24px gap）、粘性侧栏、答题卡、图例、筛选、模式按钮 |
| 192–205 | 卷头与视图 | 面包屑、标题、元信息、进度条、视图 tabs |
| 207–228 | 题目卡片 | 卡片、题号、标签、分值、来源 |
| 230–282 | 一键复制 | 复制按钮、悬停 `::after` 提示、`.copied` 成功态、`#copyToast`、手动复制文本框；触屏隐藏悬停提示 |
| 284–361 | 题目内容 | 题干、材料、选项状态、操作按钮、解析、主观题文本框与自评、待校验提示 |
| 363–369 | 翻页与声明 | 上/下题按钮、页码、免责声明 |
| 371–381 | 底部估分条 | 固定底栏与左右信息 |
| 383–411 | 抽屉与弹窗 | 遮罩、右侧抽屉、按钮行、快捷键列表、估分弹窗 |
| 413–437 | 响应式 | `≤980px` 单栏/侧栏两列；`≤680px` 移动端（8 列答题卡、隐藏次要信息、排除按钮常显） |
| 438–443 | 打印 | 隐藏交互元素，仅保留卡片正文 |

样式惯例：颜色一律走 CSS 变量（含 `color-mix`、`backdrop-filter`），切换主题/字号只改 `<html>` 的 `data-theme` / `data-font`；新增 UI 必须同时检查浅色、深色、四档字号、390px 移动端与打印。

---

## 8. 离线数据构建链（开发期）

| 阶段 | 脚本 | 核心动作 | 主要输出 |
| --- | --- | --- | --- |
| 提取 | `scripts/extract_pdf.py` | PyMuPDF 读解析 PDF 文字层并按套卷/题号切块；导出试卷每页原图并压缩 1200px 核对图；RapidOCR 逐页识别并缓存（`--ocr-only` / `--answers-only`） | `temp/answers_raw.json`、`temp/page_images/p01–p42.jpg`、`assets/images/paper_p01–p42.jpg`、`temp/ocr_lines.json` |
| 补识（常规） | `scripts/refine_ocr.py` | 按行距中位数 1.75 倍找缺口，裁剪缺口及上下文二次 OCR，仅接收落在缺口内、置信度 ≥0.60、非重复的行（`refined:true`） | 更新 `temp/ocr_lines.json` |
| 补识（定向） | `scripts/patch_ocr.py` | 对 `TARGETS` 中 3 个硬编码大缺口（p15/p16/p26 固定 y 区间）定向二次识别 | 更新 `temp/ocr_lines.json` |
| 结构化 | `scripts/match_answers.py` | 过滤页眉页码；定位套卷起点；切题块；拆双栏粘连选项；按题号判题型；匹配答案与解析；分离材料与设问；质量检查生成 `verified/verifyNotes` | `data/questions.json`、`data/paper-01..04.json`、`js/question-bank.js`、`reports/待校验题目.json`、`temp/match_log.json` |
| 校验 | `scripts/validate_questions.py` | 题号连续性/重号、重复题干 md5、选项完整、答案合法、解析非空、来源页码、题型分值、统计、待校验原因 | `reports/提取报告.md`、`reports/题库校验报告.md` |
| 功能测试 | `scripts/test_site.py` | Playwright + 本机 Chrome `file://`，28 项功能检查 | `reports/功能测试结果.json`、`reports/网页截图.png` |
| 复制测试 | `scripts/test_copy.py` | Chrome 与 Edge 各 14 项复制检查 | `reports/复制功能测试报告.md`、`reports/复制功能测试结果.json` |
| 汇总 | `scripts/final_report.py` | 汇总题库、功能测试、待校验清单 | `reports/项目测试报告.md` |

**重建顺序**：`extract_pdf → refine_ocr → patch_ocr → match_answers → validate_questions → test_site → test_copy → final_report`（OCR 按页缓存在 `temp/ocr_lines.json`，可断点续跑）。构建链重要约束：

- 补识只补 OCR 真实识别行，不生成、不推测文字；`parse_block` 或质量检查产生任何 `notes` 即设 `verified:false` 并入待校验清单。
- 当前套卷名、题型区间/分值、页段、年份、分类均硬编码为 4 套卷；`patch_ocr.py` 区间仅适用于当前扫描件；换卷或改题量须同步改脚本与测试。
- 网页压缩图统一宽 1200、JPEG 质量 82。

---

## 9. 耦合矩阵与修改影响面

| 改动类型 | 必须联动检查 |
| --- | --- |
| 新增/修改题目、答案、解析、分类 | 改生成链或数据源 → 重建 `data/questions.json`、`data/paper-*.json`、`js/question-bank.js` → 重跑 `validate_questions.py` 与测试 → 更新文档 |
| 改判分/答题状态/统计/估分 | `js/quiz.js`（必要时 `js/storage.js` 兼容旧记录）→ `js/app.js` 渲染 → `scripts/test_site.py` → 报告与文档 |
| 改复制按钮/文案/格式/降级 | 按钮/交互 `js/app.js`；格式 `js/quiz.js` 的 `formatCopy` + `scripts/test_copy.py` 的 `expected_copy`；样式 `css/style.css`；测试报告/文档 |
| 改界面结构/交互/主题/布局 | `index.html` + `css/style.css` + `js/app.js`（必要时 `js/quiz.js`）→ 测试/截图 → 文档 |
| 改持久化 key 或记录结构 | `js/storage.js` + `js/quiz.js` + `js/app.js` 导入导出 → 旧记录兼容 → 测试与文档 |
| 改题库规模/新增套卷 | 构建链硬编码（`PAPER_NAMES`、`TYPE_INFO`、`ANSWER_PAPER_RANGES`、`range(1,5)`）+ `validate_questions.py` + `test_site.py`/`test_copy.py` 的 38 张卡片/特定题 id 假设 + 前端静态文案（如「0/38」虽由 JS 动态覆盖） |
| 新增脚本 | 必须经典脚本、在 `app.js` 之前、依赖对象之后加载并挂 `window`；更新 `index.html` 与文档 |

---

## 10. 项目内模式与惯例

- **代码风格**：ES5 风格 `var`、IIFE、`'use strict'`、字符串拼接模板 + `innerHTML`；公共模块用 `window.X = ...` 导出；缩进 2 空格；中文注释分节 `/* ---- */`。
- **文本转义**：进入 `innerHTML` 的题干/选项/解析/来源文件名走 `esc()`；注意 `q.no`、`q.id`、`source.question_page` 等直接拼接，未来接收不可信题库需补严格校验。
- **持久化即保存**：每次状态变更立即 `persist()`；偏好变化立即 `savePrefs`；没有防抖/差异保存。
- **重渲染约定**：`renderAll` 用于切卷、导入记录、重置本套、导入/清除题库；`handleAction` 末尾局部四连刷新；`go` 轻量刷新；筛选/视图/模式只刷题目列表。
- **随机可复现**：固定种子 LCG，避免刷新后顺序跳变。
- **降级兜底**：剪贴板三级；`localStorage` 读写 try/catch；导出用 Blob；不依赖网络。
- **文档驱动**：项目上下文文档统一归档在 `docs/context/`：四份深度文档（`项目说明.md`、`技术架构.md`、`代码结构.md`、`数据与开发规范.md`）+ `memory-bank/` 六份记忆文档，每次修改必须同步；`memory-bank/` 供跨会话快速恢复，四份深度文档供函数级/行号级细节。
- **版本管理与变更安全**：Git 仓库（`main`）远程 `origin` 指向 GitHub 私有仓库 `wanliyao66-cyber/politics-study`；修改前仍手工备份到 `backups/YYYY-MM-DD_<主题>/`（保留相对路径，不入库）；只提交预期文件，`temp/`、`backups/`、`.workbuddy/`、原始 PDF、408OS 资料与敏感/凭据文件不入库；禁止 `push --force` 覆盖远程历史。

---

## 11. 扩展点速查（新需求如何接入）

| 需求 | 最小改动路径 |
| --- | --- |
| 新增卡片操作按钮 | `cardHtml`/子模板加 `data-act` → `handleAction` 加分支 → 必要时 `quiz.js` 加状态方法 → 更新重渲染 → `test_site.py` 加检查 → 文档 |
| 新增答题状态字段 | `quiz.state` 默认值 + 旧数据兼容 → 相关方法 → `cardStatus`/`stats`/`estimate` → 导入导出说明 → 测试 → 文档 |
| 新增界面区块/弹窗 | `index.html` 结构 → `css/style.css` 使用 CSS 变量 → `app.js` 渲染/事件 → 深浅色/移动端/打印检查 → 测试 |
| 新增用户偏好 | `storage.loadPrefs` 默认值 → `app.init` 恢复 → 交互处 `savePrefs` → 样式通过 `data-*` 驱动 → 文档 |
| 新增题库字段 | 更新生成链与三份数据 → `app.js` 渲染（经 `esc`）→ 若参与复制同步 `formatCopy` 与 `test_copy.py` → 文档 |
| 新增测试脚本 | 遵循 `test_site.py`/`test_copy.py` 模式（Playwright + 本机浏览器 + `file://`），输出到 `reports/` 并登记到 `techContext.md`/`progress.md` |
