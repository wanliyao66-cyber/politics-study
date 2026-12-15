# 项目进度（progress.md）

> **Memory Bank 层级**：第五层（当前状态、已完成功能、待办、已知问题、决策演进；恢复工作时先看）
> **最后更新**：2026-12-15
> **事实基线**：源码文件、`data/questions.json`、`reports/` 报告（2026-12-15）
> **何时更新**：功能/数据/测试/问题状态变化后；重大里程碑或方向调整后。

---

## 1. 总体状态

| 维度 | 状态 |
| --- | --- |
| 产品可用性 | ✅ 可运行、已交付；双击 `index.html` 或 `启动网站.bat` 即用 |
| 题库数据 | ✅ 4 套 × 38 题 = 152 题；答案/解析匹配 152/152；校验 0 类问题；⚠ 7 题待校验 |
| 核心功能 | ✅ 答题判分、解析、主观自评、答题卡、筛选搜索、估分、持久化、导入导出、导入题库、主题字号、响应式、打印、一键复制 |
| 自动化测试 | ✅ 功能 28/28、复制 28/28（Chrome+Edge），JS 报错 0，网络请求 0 |
| 文档与规则 | ✅ `README.md`、`docs/context/` 四份、`docs/context/memory-bank/` 六份、`.clinerules/memory-bank.md`、`AGENTS.md`、`.workbuddy/memory/` |
| 进行中的业务开发 | 无 |
| 版本管理 | ✅ Git 仓库（`main` 分支）+ GitHub 私有仓库 `origin`；`.gitignore` 排除敏感信息、私人数据、缓存与 408OS 资料；仍保留 `backups/` 手工备份（不入库）；已推送并完成上传验证（2026-12-15） |

---

## 2. 里程碑与交付记录

| 日期 | 里程碑 | 主要产物 |
| --- | --- | --- |
| 2026-12-13 | 从两份 PDF 提取题库并完成纯静态刷题网站全流程交付 | `data/questions.json`、`data/paper-01..04.json`、`js/question-bank.js`、`assets/images/paper_p01–p42.jpg`、`index.html`、`css/style.css`、`js/{storage,quiz,app}.js`、`scripts/*`、`启动网站.bat`、`README.md`、`reports/`（提取/校验/项目测试报告、待校验清单、网页截图） |
| 2026-12-14 | 408OS PDF 阅读器逆向研究与可运行 Demo（独立研究资料，与刷题站并存，未改刷题站文件） | `01_安装包与文件结构分析/`、`02_逆向分析报告/`、`03_技术架构图/`、`04_GitHub开源项目/`、`05_复刻开发方案/`、`06_可运行Demo/`、`README_408OS.md` |
| 2026-12-15（上午） | 新增「一键复制题目及解析」并通过 Chrome+Edge 测试；原有功能回归通过 | `index.html`、`js/app.js`、`js/quiz.js`、`css/style.css`、`scripts/test_copy.py`、`reports/复制功能测试报告.md`、`reports/复制功能测试结果.json`、3 张复制按钮截图；备份 `backups/2026-12-15_新增一键复制功能/`；`README.md` 更新 |
| 2026-12-15（中午） | 建立 `docs/context/` 四份深度上下文文档与 `docs/context/memory-bank/` 六份 Memory Bank 核心文档（原位于 `AI项目上下文/` 与根目录 `memory-bank/`） | `docs/context/项目说明.md`、`技术架构.md`、`代码结构.md`、`数据与开发规范.md`；`docs/context/memory-bank/{projectbrief,productContext,systemPatterns,techContext,activeContext,progress}.md`；`.clinerules/memory-bank.md`、`AGENTS.md`；更新 `.workbuddy/memory/MEMORY.md` 与当天日志 |
| 2026-12-15（下午） | Git 仓库初始化（`main`）、上下文文档统一归档 `docs/context/`、配置 `.gitignore`、首次提交并推送 GitHub 私有仓库；同步更新规则/文档/README | `.gitignore`、`docs/context/*`、`docs/context/memory-bank/*`、`AGENTS.md`、`.clinerules/memory-bank.md`、`README.md`；整理前备份 `backups/2026-12-15_Git仓库初始化与文档归档/`；GitHub 私有仓库 `wanliyao66-cyber/politics-study`（main） |

> **上传验证（2026-12-15）**：GitHub 私有仓库 `wanliyao66-cyber/politics-study`，默认分支 `main`；首次推送后远程 `main` 与本地 HEAD 一致，共 92 个文件；远程文件树中无 `temp/`、`backups/`、`.workbuddy/`、`01_*`～`06_*`、`README_408OS.md`、PDF 或 `.env` 文件。

---

## 3. 已完成功能清单

### 3.1 用户可见功能

| 功能 | 状态 | 入口 / 关键实现 |
| --- | --- | --- |
| 双击离线打开（`file://`）、一键 bat 启动 | ✅ | `index.html`、`启动网站.bat` |
| 4 套卷切换（顶栏胶囊 / `←` `→` / 品牌回第一套） | ✅ | `app.js` `renderPaperSwitch`、`switchPaper` |
| 整卷模式 / 单题模式 | ✅ | `app.js` `renderQuestions`、`.view-tab`；偏好保存 |
| 单选 / 多选选择与提交判分 | ✅ | `quiz.js` `toggle`、`submit`；`app.js` `optionHtml`、`handleAction` |
| 选项排除 / 恢复 / 恢复全部排除项 | ✅ | `quiz.js` `exclude/restore/clearExcluded` |
| 多选少选标记（`partial`，估分 0 分） | ✅ | `quiz.js` `submit`；`app.js` 结果文案 |
| 重新作答 | ✅ | `quiz.js` `unsubmit` |
| 解析默认折叠 / 展开（按钮、`Space`） | ✅ | `quiz.js` `setAnalysisOpen`；`app.js` `analysisHtml` |
| 材料分析题：材料展示、个人作答本机保存、满分/一半/零分自评 | ✅ | `quiz.js` `setSelf`、`setSelfScore`；`app.js` `cardHtml` |
| 待校验题标签、提示、不自动判分 | ✅ | `quiz.js` `isGradable`、`cardStatus`；`app.js` `cardHtml` |
| 答题卡 38 题号状态着色、当前高亮、点击跳转 | ✅ | `quiz.js` `cardStatus`；`app.js` `renderAnswerCard`、`jumpTo` |
| 筛选（学科/年份/套卷/题型/章节）+ 清除 | ✅（部分筛选无数据区分度） | `app.js` `renderFilters`、`refreshOrder`、`clearFilters` |
| 顺序 / 随机（固定种子可复现） | ✅ | `quiz.js` `paperQuestions` |
| 搜索题干/材料/解析/选项并跳转 | ✅ | `quiz.js` `search`；`app.js` 搜索绑定、`jumpTo` |
| 上一题 / 下一题按钮与 `↑` `↓` | ✅ | `app.js` `go`、`renderPager` |
| 进度条、卷头统计、答题卡小分、底栏总分 | ✅ | `quiz.js` `stats`、`estimate`；`app.js` `renderHead`、`renderFooter` |
| 估分弹窗 | ✅ | `app.js` `showEstimate`；`quiz.js` `estimate` |
| 一键复制题目及解析（含三级剪贴板降级与反馈） | ✅ | `quiz.js` `formatCopy`；`app.js` `copyBtnHtml`、`copyQuestion`、`copyToClipboard` |
| 来源 PDF 文件名/页码与「查看原卷页」 | ✅ | `app.js` `qSourceHtml`；`assets/images/paper_pNN.jpg` |
| 导出 / 导入学习记录 | ✅ | `storage.js` `exportRecord/importRecord`；`app.js` 抽屉按钮 |
| 重置本套答题记录 | ✅ | `storage.js` `resetPaper` |
| 导入 JSON 题库 / 清除已导入题库 | ✅（校验较浅） | `app.js` `loadBank`、`#fileBank` 流程；`storage.js` 导入包读写 |
| 浅色 / 深色主题 | ✅ | `css/style.css` 变量；`app.js` `applyTheme` |
| 四档字号 | ✅ | `css/style.css` `[data-font]`；`app.js` `applyFont/cycleFont` |
| 响应式（≤980px / ≤680px）与打印样式 | ✅ | `css/style.css` 413–443 |
| 键盘快捷键（↑↓←→ A–D Enter Space / Esc） | ✅ | `app.js` `bind` 645–670 |

### 3.2 数据与工程

| 项 | 状态 | 说明 |
| --- | --- | --- |
| 解析 PDF 文字层提取 | ✅ | 40 页，答案与解析 152/152 匹配 |
| 试卷 PDF OCR（42 页）+ 二次补行 | ✅ | RapidOCR + `refine_ocr.py` 补 48 行 + `patch_ocr.py` 定向补 4 行 |
| 结构化题库与 JS 快照生成 | ✅ | `match_answers.py` 输出 `data/*` 与 `js/question-bank.js` |
| 题库校验与报告 | ✅ | `validate_questions.py`：0 类问题，7 待校验 |
| 功能自动化测试 | ✅ | `test_site.py` 28/28 |
| 复制功能自动化测试 | ✅ | `test_copy.py` Chrome 14 + Edge 14 = 28/28 |
| 测试汇总报告 | ⚠ 已生成但时间较早 | `reports/项目测试报告.md` 为 2026-12-13 16:03，未包含 12-15 复制测试汇总 |
| 两套 AI 上下文文档 | ✅ | `docs/context/` 四份深度文档 + `docs/context/memory-bank/` 六份 Memory Bank（统一归档） |
| Git 版本管理 | ✅ | 仓库 `main` 分支，远程 `origin` → GitHub 私有仓库；`.gitignore` 排除敏感信息、私人数据、缓存与 408OS 资料 |
| 原始 PDF 只读保护 | ✅ | 两份 PDF 未被修改 |

---

## 4. 当前测试与数据基线（2026-12-15）

| 检查 | 结果 | 报告 |
| --- | --- | --- |
| 题库校验 | 152 题、0 类问题、7 待校验 | `reports/题库校验报告.md`、`reports/提取报告.md`、`reports/待校验题目.json` |
| 功能测试（Chrome） | 28/28，JS 报错 0（`testedAt 2026-12-15 12:19`） | `reports/功能测试结果.json`、`reports/网页截图.png` |
| 复制测试（Chrome+Edge） | 28/28（Chrome 14 + Edge 14，`time 2026-12-15 12:18:33`） | `reports/复制功能测试报告.md`、`reports/复制功能测试结果.json` |
| 汇总报告 | 存在但为 2026-12-13 16:03 版本 | `reports/项目测试报告.md` |

数据基线：`meta.generated = "2026-12-13 16:01"`；4 套各 38 题；单选 64 / 多选 68 / 材料分析 20；选项 528；解析合计约 44,211 字符；待校验 7。

---

## 5. 待办与未实现项

### 5.1 明确未做 / 范围外（不是缺陷）

- 主观题自动判分（设计上仅自评）。
- 账号、云同步、多端进度、在线题库、防作弊、社交、排行榜、AI 问答/批改。
- 按学科/章节/年份的真实分类数据（当前全部「待分类」/2027）。
- 题库内容的在线编辑与修正界面。
- 自动化部署 / CI 持续集成（Git 版本管理与 GitHub 私有仓库已于 2026-12-15 接入）。

### 5.2 待用户确认的候选事项

| 优先级 | 事项 | 说明 |
| --- | --- | --- |
| 低 | 重跑 `final_report.py` 刷新 `reports/项目测试报告.md` | 当前汇总 MD 时间早于 12-15 测试结果；重跑会覆盖该 MD |
| 中 | 核对并修正 7 道待校验题 | 需对照原卷页确认漏行；可降低 `verified:false` 数量 |
| 中 | 补 `subject`/`chapter` 标注 | 使学科/章节筛选可用；需明确分类依据，不臆造 |
| 低 | 修复已知小问题（见第 6 节） | 如统计口径、图例、复制按钮联动、死代码等 |
| 低 | 清理 `temp/` 中间产物或归档 408OS 资料 | `temp/` 约 155MB；408OS 资料与刷题站无关但占空间，删改前必须征得用户同意 |

> 已完成（2026-12-15）：Git 仓库初始化与 GitHub 私有仓库 `origin` 配置、`README.md` 目录结构更新（登记 `docs/context/`、`memory-bank/`、`.clinerules/`、`AGENTS.md`）、上下文文档统一归档到 `docs/context/`。

---

## 6. 已知问题与限制

| # | 问题 | 影响 | 位置 | 建议/备注 |
| --- | --- | --- | --- | --- |
| 1 | 7 道题 `verified:false`，原因均为「检测到 1 处疑似漏行（行距异常）」：`p1-q34`、`p2-q35`、`p2-q38`、`p3-q2`、`p3-q36`、`p3-q38`、`p4-q38` | 这些题带「待校验」标签；其中 `p3-q2`（单选）不自动判分，其余 6 道为主观题 | `reports/待校验题目.json`、`data/questions.json` | 对照原卷页核实内容后修正数据并重建三份题库产物；不要凭空补字 |
| 2 | 待校验统计口径不一致：`stats().pending` 只统计待校验客观题，`cardStatus()` 对所有 `verified:false` 题返回 `pending` | 第 1 套 `p1-q34`（主观待校验）答题卡标待校验，但卷头/估分待校验数为 0 | `js/quiz.js` `stats` 217–238、`cardStatus` 203–215 | 如要统一需明确「待校验」计数是否包含主观题，并改测试与文档 |
| 3 | `subject`/`chapter` 全部「待分类」、`year` 全 2027 | 学科/年份/章节筛选无实际区分度 | `data/questions.json`、`scripts/match_answers.py` | 需先补标注数据；不臆造 |
| 4 | 套卷下拉语义是切卷而非卷内过滤；顶栏切卷不回写下拉值 | 用户可能误解筛选行为；刷新筛选下拉时显示值可能与当前卷不一致 | `js/app.js` `refreshOrder` 56–69、`renderFilters` 138–142、筛选绑定 550–557 | 可考虑统一为卷内筛选或切卷并同步 UI，属交互决策 |
| 5 | 答题卡图例缺少「已自评（self）」说明 | 自评主观题着色无图例解释 | `index.html` 48–54、`css/style.css` 159–180 | 可补图例项 |
| 6 | 整卷模式点击非当前题复制按钮会同步 `ui.index` 并刷新答题卡/页码 | 当前题高亮/页码意外跳转（不修改 `RECORD`，不改变卡片 `.focused`） | `js/app.js` 430–433（`stopPropagation`）与 518–524 第二监听 | 可在复制分支阻止同节点后续监听或调整聚焦逻辑；改动需回归 `test_copy.py` |
| 7 | `reports/项目测试报告.md` 为 2026-12-13 16:03 版本 | 不含 12-15 复制测试与最新功能测试统计 | `reports/项目测试报告.md` | 重跑 `scripts/final_report.py` |
| 8 | 题库/记录导入校验浅；部分字段直接拼接进 `innerHTML`（`q.no`、`q.id`、`source.question_page`） | 导入恶意或字段缺失的题库可能报错或注入；`paper_pNN.jpg` 链接不检查图片存在 | `js/app.js` `cardHtml`、`qSourceHtml`、`loadBank`；`js/storage.js` `importRecord` | 接收外部题库前补字段白名单校验与转义 |
| 9 | `localStorage` 写入失败只 `console.warn` 并返回 `false`，调用方多数未处理 | 配额满/隐私模式时可能界面提示成功但实际未保存；数据仅本机不同步 | `js/storage.js` `write` 22–25；`js/quiz.js` `persist` | 可增加用户可见失败提示/容量提醒；引导导出备份 |
| 10 | 全量渲染与全量保存 | 当前 152 题/38 卡无压力；大题库/大量导入可能卡顿或超配额 | `js/app.js` `renderQuestions`；`js/quiz.js` `persist` | 规模变化前评估分页/虚拟列表/存储方案 |
| 11 | 构建/测试脚本硬编码 `BASE`、浏览器路径、4 套×38 题、特定题 id | 迁移目录或改题量需同步修改多个脚本，否则校验/测试失败 | `scripts/*.py` 顶部常量与 `test_*.py` 断言 | 参见 `techContext.md` 7.2 清单 |
| 12 | `reports/` 中 3 张复制按钮截图不由脚本生成 | 改样式后截图可能过期 | `scripts/test_copy.py`、`reports/复制按钮_*.png` | 需要时人工更新截图 |
| 13 | 无 CI / 无 lint（Git 已于 2026-12-15 初始化并接入 GitHub 私有仓库） | 回归仍靠手动跑脚本；新改动需手动 commit/push | 项目根目录 | 已使用 `backups/YYYY-MM-DD_<主题>/` 作本地备份且不入库；是否引入 CI 由用户决定 |
| 14 | 死代码与未完全使用的字段：`Quiz.filterQuestions` 未被 `app.js` 调用；`RECORD.current` 会保存但启动不恢复当前题 | 维护者可能误以为筛选/续位已生效 | `js/quiz.js` 129–138；`js/app.js` `init` 680–683 | 可清理或接入；改动前确认需求 |
| 15 | OCR 题干/选项可能有极个别识别误差 | 内容准确性 | `temp/ocr_lines.json` → 题库 | 每题可「查看原卷页」核对；以官方出版物为准 |
| 16 | 项目根目录并存约 155MB `temp/` 与 408OS 研究资料（`01_*`～`06_*`、`README_408OS.md`） | 与刷题站无关但占空间，易让新 AI 误改 | 根目录 | 修改刷题站时不要动 408OS 资料；清理需用户确认 |

---

## 7. 决策与方案演进

| 议题 | 早期/备选 | 当前决定 | 原因 |
| --- | --- | --- | --- |
| 网页读取题库 | `fetch` 本地 JSON | 生成 `js/question-bank.js` 挂 `window.QUESTION_BANK` | `file://` 下浏览器限制 `fetch`/ES Module；继续保留 `data/*.json` 作真源与导入模板 |
| 试卷 OCR 引擎 | Tesseract 5.5 + `chi_sim` | RapidOCR（onnxruntime） | 样张对比中对 ①②③④ 等符号识别明显更好；Tesseract 仅留作可选核对 |
| 解析 OCR 漏行 | 推测/直接规则补齐 | 裁剪缺口二次识别，只接收真实识别行；仍存疑则标 `verified:false` 并列入待校验 | 不编造内容；保守标记避免误导 |
| 主观题判分 | 自动判分/关键词匹配 | 不做自动判分，用户自评满分/一半/零分 | 避免不可靠判分；估分仅供参考 |
| 分类字段 | 自行推断学科/章节 | 全部标「待分类」、年份 2027 | PDF 未标注，不臆造 |
| 随机模式 | 每次真正随机 | 固定种子洗牌（`paperNo * 9301 + 49297`） | 刷新/切回顺序稳定，方便续做 |
| 复制功能 | 从 DOM 读取/依赖解析展开 | `Quiz.formatCopy(q, title)` 直接读结构化字段；三级剪贴板降级；手动弹窗复用 `#modal` | 折叠时也能复制完整解析；兼容离线环境与无剪贴板权限场景 |
| 文档体系 | 仅 `README.md` | `docs/context/` 统一归档：四份深度文档 + `memory-bank/` 六份 Memory Bank + `.clinerules/memory-bank.md`、`AGENTS.md`（12-15 建立并归档） | 既提供函数级/行号级细节，又提供跨会话快速恢复与强制维护机制；文档路径已统一 |
| 版本管理 | 未使用 Git | Git 仓库（`main`）+ GitHub 私有仓库 `origin`；`.gitignore` 排除原始 PDF、`temp/`、`backups/`、`.workbuddy/`、408OS 资料与敏感/缓存文件；`backups/` 仍作本地备份（不入库） | 便于历史追踪与备份；版权/大体积原始资料与本机私有数据不入库；禁止强推覆盖远程历史 |

---

## 8. 修改完成后的维护清单（Checklist）

- [ ] 改动前已将受影响业务文件备份到 `backups/YYYY-MM-DD_<主题>/`（保留相对路径）。
- [ ] 涉及题库：`data/questions.json`、`data/paper-01..04.json`、`js/question-bank.js` 三份已同步重建。
- [ ] 已运行 `validate_questions.py`（如涉及题库）与 `test_site.py`、`test_copy.py`；报告已刷新。
- [ ] 用户可见变化已同步 `README.md`。
- [ ] `docs/context/` 四份文档已按影响更新（基准日期、章节、行号、数据统计）。
- [ ] `docs/context/memory-bank/` 六份中受影响文档已更新（至少 `activeContext.md`、`progress.md`；架构/技术/产品/范围变化更新对应文档）。
- [ ] `.workbuddy/memory/YYYY-MM-DD.md` 已追加当天完成记录；长期约定变化已更新 `.workbuddy/memory/MEMORY.md`。
- [ ] 未修改原始 PDF、408OS 资料目录；未写入任何敏感信息。
- [ ] 需要提交时：`git status --short` 仅含预期文件（无 `.workbuddy/`、`temp/`、`backups/`、PDF、408OS 资料、密钥/凭据），再 `commit` 并按需 `push origin main`（禁止强推覆盖远程历史）。
