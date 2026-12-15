# 技术上下文（techContext.md）

> **Memory Bank 层级**：第三层（技术栈、开发环境、依赖、运行/测试/构建方式、技术约束与工具使用模式）
> **最后更新**：2026-12-15
> **事实基线**：工作区文件、`scripts/requirements.txt`、脚本顶部常量、`reports/` 测试结果
> **何时更新**：技术栈、环境路径、依赖、脚本命令、测试基线、部署/运行方式或工具链发生变化时。

---

## 1. 技术栈总览

| 层面 | 实际使用 | 说明 |
| --- | --- | --- |
| 页面 | 原生 HTML5，单页 `index.html`（187 行） | 无模板引擎、无组件框架；所有区域在同一 HTML，由 JS 控制显隐与内容 |
| 样式 | 原生 CSS3（`css/style.css`，443 行） | CSS 变量、`[data-theme]`、`[data-font]`、Grid/Flex、`color-mix`、`backdrop-filter`、媒体查询、打印样式；无 Sass/PostCSS |
| 业务脚本 | 原生 JavaScript（ES5 风格 `var` + IIFE + 字符串模板） | 无框架、无打包器、无转译、无 npm 依赖；经典 `<script src>` 按序加载，经 `window` 全局通信；不用 ES Module / `fetch` 读本地 JSON |
| 浏览器 API | `localStorage`、Clipboard API、`document.execCommand`、`Blob` + `URL.createObjectURL`、`FileReader`、File API、`scrollIntoView`、`dataset`，以及 `closest`、`padStart`、`findIndex`、`NodeList.forEach` | 存储/剪贴板均有容错或降级；需现代 Chrome / Edge |
| 运行时数据 | `js/question-bank.js`（约 331KB 生成物）+ `localStorage` | `data/*.json` 不被运行时读取，仅作真源、导入模板与校验输入 |
| 数据构建 | Python 3.11（本机 `D:\python\python.exe`） | `pymupdf` 提文字层/导页图；`rapidocr_onnxruntime` 中文 OCR；`pillow`、`numpy` 裁图；`pdfplumber` 为依赖但主流程未直接使用 |
| 自动化测试 | Python + Playwright（同步 API） | 通过 `executable_path` 调用本机 Chrome / Edge 无头模式打开 `file://` 页面；输出 JSON/Markdown 报告与截图 |
| 版本管理 | **Git 仓库（`main` 分支）** + GitHub 私有仓库 `origin`（`https://github.com/wanliyao66-cyber/politics-study.git`） | `.gitignore` 排除原始 PDF、`temp/`、`backups/`、`.workbuddy/`、408OS 资料与敏感/缓存文件；修改前仍手工备份到 `backups/YYYY-MM-DD_<主题>/`（不入库）；禁止 `push --force` |
| 后端 / 数据库 / 部署 | **无** | 无服务端、无数据库、无登录、无 CDN、无域名、无构建发布流程；交付即本地文件夹 |

---

## 2. 开发与运行环境

| 项 | 值 |
| --- | --- |
| 操作系统 | Windows（路径为 `E:\工作台\考研刷题网站`） |
| 项目根目录 | `E:\工作台\考研刷题网站`（脚本硬编码 `BASE`） |
| Python（构建/测试） | `D:\python\python.exe`（Python 3.11.9；WorkBuddy 自带 Python 3.13 缺 PDF/OCR 库，勿用） |
| 浏览器（运行/测试） | Chrome：`C:\Program Files\Google\Chrome\Application\chrome.exe`；Edge：`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` |
| 可选 OCR 交叉核对 | Tesseract 5.5 + `chi_sim`（`E:\Program Files\Tesseract-OCR\tesseract.exe`，语言包在 `temp/chi_sim.traineddata`），**不在主流程** |
| 启动入口 | 双击 `index.html` 或 `启动网站.bat`（`start "" "%~dp0index.html"`） |
| 测试打开方式 | `file:///E:/工作台/考研刷题网站/index.html`，Playwright 启动参数含 `--allow-file-access-from-files` |
| 网络 | 运行与测试均不需要联网；测试断言全程无 http/https 请求 |

> 无 `package.json`、无 `node_modules`、无 `.github`、无 `.git`。不存在前端依赖安装步骤。

---

## 3. 依赖清单

### 3.1 运行时依赖

**零第三方依赖**。仅有本地文件：`index.html`、`css/style.css`、`js/question-bank.js`、`js/storage.js`、`js/quiz.js`、`js/app.js`；按需打开 `assets/images/paper_p01.jpg`～`paper_p42.jpg`。

### 3.2 构建与测试依赖（`scripts/requirements.txt`）

| 包 | 版本约束 | 用途 |
| --- | --- | --- |
| `pymupdf` | `>=1.24` | 解析 PDF 文字层、导出试卷页图、压缩核对图 |
| `pdfplumber` | `>=0.11` | 已列入依赖，主流程未直接使用 |
| `pillow` | `>=10` | 页面图裁剪、缩放与压缩（依赖满足） |
| `numpy` | `>=1.26` | 图像/数组处理（OCR 前置依赖） |
| `rapidocr_onnxruntime` | `>=1.4` | 试卷扫描页中文 OCR（带坐标/置信度） |
| `playwright` | `>=1.40` | 网页自动化测试（使用本机 Chrome/Edge，不下载内置浏览器） |

可选：Tesseract-OCR 5.x + `chi_sim`（仅前期样张对比，已证明对 ①②③④ 等符号弱于 RapidOCR，不参与正式流程）。

---

## 4. 运行、测试与构建命令

> 以下命令均在项目根目录 `E:\工作台\考研刷题网站` 执行。`D:\python\python.exe` 已装好依赖；换机器需 `pip install -r scripts/requirements.txt`。

### 4.1 运行网站

- 双击 `index.html` 或 `启动网站.bat`（推荐 Chrome / Edge）。
- 不需要启动任何服务器。

### 4.2 日常校验与回归测试

```bat
:: 题库校验与报告（不修改题库）→ reports/提取报告.md、reports/题库校验报告.md
D:\python\python.exe scripts\validate_questions.py

:: 功能自动化测试（Chrome，28 项）→ reports/功能测试结果.json、reports/网页截图.png
D:\python\python.exe scripts\test_site.py

:: 一键复制自动化测试（Chrome 14 + Edge 14 = 28 项）→ reports/复制功能测试报告.md、reports/复制功能测试结果.json
D:\python\python.exe scripts\test_copy.py

:: 汇总项目测试报告 → reports/项目测试报告.md
D:\python\python.exe scripts\final_report.py
```

`test_site.py` / `test_copy.py` 全通过退出码 0，否则 1；缺失浏览器时对应项记 FAIL。测试会覆盖 `reports/` 中对应结果文件，**不要手改结果 JSON 冒充通过**。

### 4.3 重建题库（可选，耗时较长）

```bat
D:\python\python.exe scripts\extract_pdf.py
D:\python\python.exe scripts\refine_ocr.py
D:\python\python.exe scripts\patch_ocr.py
D:\python\python.exe scripts\match_answers.py
D:\python\python.exe scripts\validate_questions.py
D:\python\python.exe scripts\test_site.py
D:\python\python.exe scripts\test_copy.py
D:\python\python.exe scripts\final_report.py
```

- 必须按顺序执行；OCR 结果按页缓存于 `temp/ocr_lines.json`，可断点续跑；`extract_pdf.py` 支持 `--ocr-only` / `--answers-only`。
- 只改答案/解析文字可直接改 `temp/answers_raw.json` 后 `extract_pdf.py --answers-only` 再 `match_answers.py`（参考脚本用法；常规修改请遵循 `data/questions.json` 真源同步三者）。

### 4.4 辅助分析脚本

| 脚本 | 命令 | 作用 |
| --- | --- | --- |
| `analyze_pdf.py` | `python scripts/analyze_pdf.py` | 分析两份 PDF 页数/文字/图片/字体 → `temp/pdf_analysis.json` |
| `dump_text.py` | `python scripts/dump_text.py` | 导出文字层 → `temp/text_answer.txt`、`temp/text_paper.txt` |
| `ocr_test.py` | `python scripts/ocr_test.py [图片路径]` | RapidOCR 单页测试，默认 `temp/sample_p01.jpeg` |

### 4.5 当前基线（2026-12-15）

| 项 | 结果 |
| --- | --- |
| `validate_questions.py` | 152 题，0 类问题，7 题待校验 |
| `test_site.py` | 28/28 通过，JS 报错 0（`testedAt: 2026-12-15 12:19`） |
| `test_copy.py` | 28/28 通过（Chrome 14 + Edge 14，`time: 2026-12-15 12:18:33`） |
| `final_report.py` | 已生成 `reports/项目测试报告.md`（注意：该汇总报告时间为 2026-12-13 16:03，未含后续复制测试；功能测试结果 JSON 为 12-15 最新） |

---

## 5. 脚本与产物清单

| 脚本 | 关键常量 / 入口 | 输入 → 输出 |
| --- | --- | --- |
| `scripts/extract_pdf.py` | `ANSWER_PAPER_RANGES = {1:(1,9), 2:(10,20), 3:(21,30), 4:(31,40)}`、`export_paper_images()`、`run_ocr()`、`main()` | 两份 PDF → `temp/answers_raw.json`、`temp/page_images/pNN.jpg`、`assets/images/paper_p01–p42.jpg`、`temp/ocr_lines.json` |
| `scripts/refine_ocr.py` | `main()` | `temp/ocr_lines.json` + `temp/page_images/` → 写回 `temp/ocr_lines.json`（补 `refined:true` 行） |
| `scripts/patch_ocr.py` | `TARGETS`（p15/p16/p26 固定 y 区间） | `temp/ocr_lines.json` → 写回 |
| `scripts/match_answers.py` | `BASE/TEMP/DATA/JS/REPORTS`、`PAPER_NAMES`、`ANSWER_PDF`、`PAPER_PDF`、`TYPE_INFO` | `temp/answers_raw.json` + `temp/ocr_lines.json` → `data/questions.json`、`data/paper-01..04.json`、`js/question-bank.js`、`reports/待校验题目.json`、`temp/match_log.json` |
| `scripts/validate_questions.py` | `BASE/DATA/REPORTS` | `data/questions.json` → `reports/提取报告.md`、`reports/题库校验报告.md` |
| `scripts/test_site.py` | `BASE`、`INDEX`、`CHROME`、`REPORT` | `index.html` → `reports/功能测试结果.json`、`reports/网页截图.png` |
| `scripts/test_copy.py` | `BASE`、`INDEX`、`BROWSERS`（Chrome/Edge）、`REPORT_JSON`、`REPORT_MD` | `index.html` → `reports/复制功能测试结果.json`、`reports/复制功能测试报告.md` |
| `scripts/final_report.py` | `BASE` | `data/questions.json` + `reports/功能测试结果.json` + `reports/待校验题目.json` → `reports/项目测试报告.md` |
| `scripts/analyze_pdf.py` / `dump_text.py` / `ocr_test.py` | 见 4.4 | 辅助分析 |
| `scripts/requirements.txt` | — | Python 依赖声明 |

**硬编码路径**：除 `ocr_test.py`（默认样张为绝对路径）外，构建与测试脚本顶部都写死 `BASE = r"E:\工作台\考研刷题网站"`。迁移目录、改文件夹名时必须逐个修改；`test_site.py` 写死 Chrome 路径；`test_copy.py` 写死 Chrome 与 Edge 路径。产物文件：

- `data/questions.json`（152 题，`{meta, papers, questions}`，约 371KB）
- `data/paper-01.json`～`paper-04.json`（各 38 题，`{meta, questions}`，约 92–97KB/个）
- `js/question-bank.js`（3 行：2 行注释 + 单行 `window.QUESTION_BANK = {...};`，约 331KB）
- `assets/images/paper_p01.jpg`～`paper_p42.jpg`（42 张，宽 1200，JPEG 质量 82，共约 15MB）
- `reports/`（11 个文件：4 份 Markdown 报告、3 个 JSON、3 张复制按钮 PNG、1 张网页截图 PNG）
- `temp/`（约 155MB / 172 个文件：OCR 缓存、页图、裁剪图、日志等，可重建、非运行时依赖）
- `backups/2026-12-15_新增一键复制功能/`（`index.html`、`css/`、`js/`、`README.md` 旧版副本）
- `backups/2026-12-15_Git仓库初始化与文档归档/`（文档/规则归档前副本：`AI项目上下文/`、`memory-bank/`、`.clinerules/`、`AGENTS.md`、`README.md`）

---

## 6. 测试方法与环境约束

1. **浏览器**：Playwright 通过 `executable_path` 启动本机 Chrome/Edge 无头模式，不下载内置浏览器；测试拼接 `file:///...` URL 并加 `--allow-file-access-from-files`。
2. **测试覆盖**：
   - `test_site.py` 28 项：`file://` 打开无报错、题库渲染 38 张卡片、JS 题库 152 题/4 套、单选正确判分、解析展开、localStorage 写入、多选少选/全选、排除/恢复、答题卡 38 题号与跳转、切卷、深色模式、单题模式、下一题、搜索、刷新续答、估分、导出、批量导入题库、清除导入题库、重置本套、快捷键、页面截图。
   - `test_copy.py` 每个浏览器 14 项：离线无报错无网络请求、每卡一个复制按钮、单选/多选/材料分析复制、折叠/展开一致、切题、单题模式、切卷、`execCommand` 备用方案、手动复制弹窗兜底、悬停/深色/移动端、复制不改学习记录、全程无 JS 报错。
3. **新增/修改功能要求**：至少回归 `test_site.py` 与 `test_copy.py`；涉及题库变更先跑 `validate_questions.py`；新功能在 `test_site.py` 增加 `check(...)` 或新增独立脚本并登记；覆盖正常路径、边界/空数据、提交锁定、刷新持久化、深色与 390px 移动端无横向溢出、无 JS 报错与无网络请求。
4. **复制格式变更**：必须同步修改 `scripts/test_copy.py` 中独立实现的 `expected_copy()`，并在 Chrome 与 Edge 都验证。
5. **手工冒烟**：双击 `index.html` 与 `启动网站.bat` 各一次；确认进度刷新保留、控制台无错误、`file://` 下复制可用。
6. **截图文件**：`reports/复制按钮_浅色.png`、`复制按钮_深色.png`、`复制按钮_移动端.png` 为人工留存截图（`test_copy.py` 不生成），修改复制样式后可人工更新。

---

## 7. 技术约束与开发规范

### 7.1 必须遵守

1. **`file://` 离线优先**：不新增网络请求、CDN、外部字体/图片、登录、后端；不用 `fetch()` 读本地 JSON；不改 ES Module；新增脚本为经典脚本，在 `app.js` 之前且依赖对象之后加载并挂 `window`。
2. **保持零构建风格**：ES5 `var` + IIFE + 字符串模板；不引入 React/Vue/TypeScript/打包器，除非用户明确要求并接受运行方式变化。
3. **题库一致性**：`data/questions.json` 真源、`data/paper-*.json` 分卷、`js/question-bank.js` 运行时快照三者同步；不手改 `question-bank.js`。
4. **ID 与存储兼容**：`id = p{paper}-q{no}`、三个 `localStorage` key 与状态字段语义保持稳定；改结构要写兼容读取/迁移并更新导入导出验证。
5. **业务规则稳定**：判分规则、待校验不判分、主观题仅自评、复制文本不变量不可悄然改变；变更须同步测试与文档。
6. **样式兼容**：使用 CSS 变量；检查深浅色、四档字号、390px 移动端与打印；可交互控件保留焦点可见与 `aria-label`/`title`；复制按钮移动端热区约 ≥30×30px。
7. **转义安全**：进入 `innerHTML` 的题库/用户文本走 `esc()` 或 `textContent`；复制文本为纯文本。
8. **容量与性能**：当前全量渲染/保存可接受；大题库需评估 DOM 数量、`localStorage` 配额与搜索耗时，重大方案需先确认需求。
9. **只读保护**：不改两份原始 PDF；不改 `01_*`～`06_*`、`README_408OS.md`；不把 `temp/`、`reports/`、`backups/` 作为运行时资源；不删除 `docs/context/`、`docs/context/memory-bank/`、`.workbuddy/`、`backups/`。
10. **敏感信息**：不写密钥、密码、Token、个人账号；项目本身无此类配置。

### 7.2 硬编码假设（改动前全局搜索）

| 位置 | 假设 |
| --- | --- |
| `scripts/match_answers.py` | 4 套名称/年份、题号 1–16 单选 / 17–33 多选 / 34–38 主观、分值 1/2/10、`subject/chapter` 固定「待分类」、`range(1,5)` 与 1–38 校验 |
| `scripts/extract_pdf.py` | 各卷解析页段 `{1:(1,9), 2:(10,20), 3:(21,30), 4:(31,40)}`；两份 PDF 文件名与根目录固定 |
| `scripts/patch_ocr.py` | p15/p16/p26 三个固定裁剪 y 区间，仅适用当前扫描件 |
| `scripts/validate_questions.py` | 每卷 1–38 连续、题型/分值规则、选项必须 A–D 四项 |
| `scripts/test_site.py` | 整卷卡片 > 0、答题卡 38 个题号、切卷控件 ≥ 4、用 `data/paper-01.json` 导入、依赖 `p1-q1` 等可判分题 |
| `scripts/test_copy.py` | 期望 38 张卡片/38 个复制按钮；依赖 `p1-q1`、`p1-q22`、`p1-q34`、`p1-q10`、`p2-q22` 等 |
| 所有构建/测试脚本 | `BASE = r"E:\工作台\考研刷题网站"`；浏览器路径；Git 仓库已初始化（`main` → GitHub 私有仓库），`.gitignore` 排除本地产物与 408OS 资料 |
| `js/app.js` | `assets/images/paper_pNN.jpg` 由 `source.question_page` 拼出（不检查存在）；默认静态文案含 38 题；`showBankInfo` 文案中的「内置题库」实际用合并后的 `BANK` |
| `data/*.json` | `subject/chapter` 全「待分类」，`year` 全 2027 |

---

## 8. 部署与分发

- **部署方式**：复制整个项目文件夹（至少包含运行时必需文件与 `assets/images/`）到任意本地目录即可使用；无需安装、构建、服务器或域名。
- **迁移注意**：纯网页运行不依赖硬编码路径（相对路径引用 `css/`、`js/`、`assets/`）；但 Python 构建/测试脚本的 `BASE` 与浏览器路径需同步修改。
- **浏览器存储隔离**：`localStorage` 按浏览器与 `file://` 策略隔离；换浏览器/设备/用户配置或清数据会丢失进度，迁移进度用「导出/导入学习记录」。
- **GitHub 私有仓库**：`origin` → `https://github.com/wanliyao66-cyber/politics-study.git`，主分支 `main`；已于 2026-12-15 首次推送并验证（92 个文件，远程 `main` 与本地 HEAD 一致）。入库内容为源码、题库数据、脚本、测试报告/截图与上下文文档；`.gitignore` 排除原始 PDF、`temp/`、`backups/`、`.workbuddy/`、408OS 资料、`.env*`、密钥/证书/凭据与依赖缓存。`docs/context/` 统一存放项目上下文文档。
- **无发布流程**：没有 CI/CD、无线上环境、无版本号文件；2026-12-15 起使用 Git 版本管理（`main` 分支），本机仍保留 `backups/` 手工备份与 `reports/` 记录（备份不入库）。

---

## 9. 工具使用模式与排障速查

| 场景 | 做法 |
| --- | --- |
| 修改前 | 备份将改动的源文件到 `backups/YYYY-MM-DD_<主题>/`（保持相对路径，参照 `backups/2026-12-15_新增一键复制功能/`） |
| 改完后 | 跑 `validate_questions.py`（如涉及数据）、`test_site.py`、`test_copy.py`；更新 `README.md`（用户可见变化）、`docs/context/` 四份文档、`docs/context/memory-bank/` 相关文档、`.workbuddy/memory/YYYY-MM-DD.md` |
| 提交前 | `git status --short` 确认仅包含预期文件（无 `.workbuddy/`、`temp/`、`backups/`、PDF、408OS 资料与敏感文件）→ `git add` 指定文件 → `git commit` → 需要时 `git push origin main`；禁止强推覆盖远程历史 |
| 页面空白/样式异常 | 确认 `css/`、`js/`、`assets/images/` 与 `index.html` 相对位置未变；看浏览器控制台；确认用现代 Chrome/Edge 双击打开 |
| 进度丢失 | 检查是否换了浏览器/清站点数据；用工具抽屉导入之前导出的记录 |
| 测试报浏览器不存在 | 核对 `test_site.py` / `test_copy.py` 顶部 Chrome/Edge 路径与 `BASE` |
| 测试报缺 Python 库 | 用 `D:\python\python.exe`（已装依赖），或 `pip install -r scripts/requirements.txt` |
| 复制在 `file://` 下失败 | 代码已三级降级；检查是否被浏览器策略限制，手动弹窗会兜底 |
| 题库改了网页不生效 | 可能只改了 `data/questions.json` 未重建 `js/question-bank.js`，或浏览器缓存；按构建链重建三份产物 |
| 导入题库不生效/报错 | 检查 JSON 是否有非空 `questions` 数组、字段是否完整；`localStorage` 可能超配额（写入失败只 `console.warn` 且返回 `false`） |
