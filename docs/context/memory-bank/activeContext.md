# 当前上下文（activeContext.md）

> **Memory Bank 层级**：第四层（当前工作焦点、近期修改、生效决策、项目洞察、下一步；**更新最频繁**）
> **最后更新**：2026-12-15
> **事实基线**：2026-12-15 当前工作区；最近一次自动化测试为 2026-12-15 12:18–12:19 的报告结果（本次 Git 归档与文档整理未改动业务代码，也未重跑测试）
> **何时更新**：每次会话结束、每次功能/数据/文档变更完成后、方向或技术决策变化后；用户说「更新记忆库 / update memory bank」时**必须逐份审阅全部六份**。

---

## 1. 当前工作焦点

| 项 | 状态 |
| --- | --- |
| **本次任务**：Git 仓库初始化、上下文文档统一归档 `docs/context/`、配置 `.gitignore` 并推送 GitHub 私有仓库 | 已完成：本地归档、首次提交并成功推送至 GitHub 私有仓库，上传验证通过（远程 `main` 与本地 HEAD 一致，92 个文件，无被忽略文件）；未修改业务代码、题库、PDF、脚本或测试 |
| 上一项任务：建立 Cline 风格 Memory Bank 与维护机制 | 已完成（2026-12-15）；原 `AI项目上下文/` 与根目录 `memory-bank/` 已合并归档到 `docs/context/` |
| 上一项功能：一键复制题目及解析 | 已交付，测试 Chrome+Edge 28/28 通过（2026-12-15） |
| 题库状态 | 152 题，145 已校验，7 待校验（`p1-q34`、`p2-q35`、`p2-q38`、`p3-q2`、`p3-q36`、`p3-q38`、`p4-q38`），校验 0 类问题（2026-12-13 报告） |
| 当前没有已批准、进行中的业务开发任务 | 等待用户提出下一个需求 |

**本阶段交付物**：

- `docs/context/`：统一归档四份深度文档（`项目说明.md`、`技术架构.md`、`代码结构.md`、`数据与开发规范.md`）+ `README.md` 索引；原 `AI项目上下文/` 已迁入。
- `docs/context/memory-bank/`：六份核心文档（`projectbrief.md`、`productContext.md`、`systemPatterns.md`、`techContext.md`、`activeContext.md`、`progress.md`）；原根目录 `memory-bank/` 已迁入。
- `.gitignore`：排除 `.env*`、密钥/证书/凭据、`.workbuddy/`、`temp/`、`backups/`、原始 PDF、408OS 资料与依赖/缓存。
- Git 仓库：`main` 分支，`origin` → `https://github.com/wanliyao66-cyber/politics-study.git`；首次提交包含源码、数据、脚本、报告与上下文文档。
- 同步更新 `.clinerules/memory-bank.md`、`AGENTS.md`、`README.md`、`docs/context/` 各文档与本地 `.workbuddy/memory/`；整理前备份在 `backups/2026-12-15_Git仓库初始化与文档归档/`（不入库）。

---

## 2. 近期修改时间线

| 日期 | 内容 | 涉及文件 / 产物 |
| --- | --- | --- |
| 2026-12-13 | 建成刷题网站：PDF 解析/OCR → 题库 → 静态网页 → 校验与功能测试 | `index.html`、`css/style.css`、`js/*`、`data/*`、`scripts/*`、`assets/images/*`、`reports/*`、`README.md`、`启动网站.bat` |
| 2026-12-14 | 并存的 408OS PDF 阅读器逆向研究交付（**与刷题站运行时无关**） | `01_安装包与文件结构分析/`～`06_可运行Demo/`、`README_408OS.md` |
| 2026-12-15 上午 | 新增「一键复制题目及解析」：卡片复制按钮、`Quiz.formatCopy`、三级剪贴板降级、复制反馈样式、`test_copy.py`（Chrome+Edge 28/28）、`test_site.py` 回归 28/28 | `index.html`、`js/app.js`、`js/quiz.js`、`css/style.css`、`scripts/test_copy.py`、`README.md`、`reports/复制功能测试报告.md` 等；改前备份 `backups/2026-12-15_新增一键复制功能/` |
| 2026-12-15 中午 | 建立 `docs/context/` 四份深度文档（`项目说明.md`、`技术架构.md`、`代码结构.md`、`数据与开发规范.md`）与 `docs/context/memory-bank/` 六份核心文档，写入读取/更新机制 | 四份深度文档、`memory-bank/*`、`.clinerules/memory-bank.md`、`AGENTS.md`、`.workbuddy/memory/*` |
| 2026-12-15 下午 | Git 初始化（`main`）、上下文文档统一迁移到 `docs/context/`、配置 `.gitignore`、首次提交并推送 GitHub 私有仓库；同步更新规则/文档/README | `.gitignore`、`docs/context/*`、`docs/context/memory-bank/*`、`AGENTS.md`、`.clinerules/memory-bank.md`、`README.md`；备份 `backups/2026-12-15_Git仓库初始化与文档归档/` |

**工作区当前状态**：

- 运行时源码与 2026-12-15 测试基线一致，无业务改动；Git 仓库已初始化，分支 `main`，远程 `origin` 指向 GitHub 私有仓库（上传结果见 `progress.md` 里程碑）。
- 存在未改动但需注意的历史备份：`backups/2026-12-15_新增一键复制功能/`（旧版 `index.html`、`js/`、`css/`、`README.md`）与 `backups/2026-12-15_Git仓库初始化与文档归档/`（文档与规则归档前副本）。
- `reports/项目测试报告.md` 仍是 2026-12-13 16:03 的汇总版本（`final_report.py` 在复制功能新增后未重跑）；功能测试与复制测试的 JSON/MD 结果已是 2026-12-15 最新。如用户需要最新汇总报告，可重跑 `final_report.py`（会覆盖该 MD）。
- `temp/` 约 155MB / 172 个文件，是 OCR 中间产物与缓存，非运行时依赖，未清理，不入库。
- 仅本地保留、不入库（未删除）：`.workbuddy/`、`temp/`、`backups/`、两份原始 PDF、`01_*`～`06_*`、`README_408OS.md`。

---

## 3. 生效中的技术决策与考虑

| 决策 | 当前口径 | 备注 |
| --- | --- | --- |
| 运行架构 | 纯静态 `file://`，无后端/网络；经典脚本按 `question-bank.js → storage.js → quiz.js → app.js` 加载 | 新需求不得破坏离线可用性；重大联网需求需作为独立方案评估 |
| 代码风格 | ES5 风格 `var` + IIFE + 字符串模板；不加框架/打包器 | 沿用现有 `window` 全局模块模式 |
| 题库真源 | `data/questions.json` 真源；`data/paper-*.json` 分卷副本；`js/question-bank.js` 运行时快照 | 改题库必须同步三者，优先改生成链并重跑 |
| 持久化 | 三个 `localStorage` key；每次状态变化全量保存 | key 与 id 稳定优先；改结构须兼容旧记录 |
| 判分与待校验 | 客观题精确匹配；多选少选标 `partial` 但估分 0 分；无倒扣；主观题仅 10/5/0 自评；`verified:false` 客观题不判分 | 不允许在未同步测试和文档的情况下改变口径 |
| 复制功能 | `Quiz.formatCopy` 结构化拼装，与解析展开无关，不含个人作答/自评；三级降级 | 改格式必须同步 `test_copy.py` 的 `expected_copy` |
| 分类字段 | `subject`/`chapter` 暂全为「待分类」、`year` 全为 2027 | 不臆造分类；要按学科/章节做功能需先补数据标注 |
| 文档体系 | `docs/context/` 统一归档：`memory-bank/` 六份（跨会话快速上下文） + 四份深度文档（深度细节/行号/接口） + `.workbuddy/memory/`（本机日志与长期记忆，不入库） | **三者每次业务修改后都要同步**；执行入口为 `.clinerules/memory-bank.md` 与 `AGENTS.md`；索引见 `docs/context/README.md` |
| 变更管理 | Git 仓库（`main`，`origin` → GitHub 私有仓库）+ 修改业务文件前仍备份到 `backups/YYYY-MM-DD_<主题>/` | 备份保留相对路径且不入库；`.gitignore` 排除原始 PDF、`temp/`、`backups/`、`.workbuddy/`、408OS 资料与敏感/凭据/缓存文件；只提交预期文件，禁止 `push --force` |
| 测试门禁 | 改动后至少回归 `test_site.py` 与 `test_copy.py`；涉及数据先 `validate_questions.py` | 结果写入 `reports/`；不手改结果文件 |

---

## 4. 重要模式与偏好（与用户协作时）

- **语言**：用户使用中文；文档、规则、汇报均用简体中文，Memory Bank 保留英文文件名。
- **依据事实**：所有文档与结论必须基于实际源码/数据/测试结果；不虚构功能、不编造分类、不推测 OCR 文字。
- **最小改动**：未要求时不改业务代码、题库、原始 PDF、脚本或 408OS 目录；本次 Git 归档只整理文档/规则/`.gitignore`，未动业务代码。
- **修改前备份**：改业务文件前按约定备份。
- **测试先于结论**：声称「通过/正常」前要有对应脚本结果或明确说明未运行。
- **长文档分层**：`docs/context/` 统一存放上下文文档：`memory-bank/` 负责快速恢复与导航，四份深度文档负责细节定位；避免两套文档口径冲突，如有冲突以源码为准并立即修正。
- **路径**：工作目录 `E:\工作台\考研刷题网站`；调用工具优先绝对路径；上下文文档统一在 `docs/context/`。
- **不记录敏感信息**：任何文档/规则不写密钥、密码、Token、账号。
- **Git 提交边界**：只提交源码、数据、脚本、报告与上下文文档；`.workbuddy/`、`temp/`、`backups/`、原始 PDF、408OS 资料与 `.env`/密钥/凭据/依赖缓存由 `.gitignore` 排除；提交前检查 `git status --short`，不覆盖/强推远程历史。

---

## 5. 经验与项目洞察

1. **`file://` 约束塑造了整个架构**：不能用 ES Module 或 `fetch` 本地 JSON，所以题库必须内联成 `js/question-bank.js`；剪贴板 API 在离线/无权限时也不可靠，必须保留 `execCommand` 与手动弹窗兜底。
2. **不能以 `answers` 是否存在 key 判断已作答**：`Quiz.state(id)` 会被 `cardHtml` 渲染每张卡片时调用并懒创建空状态（不立即保存），应检查 `submitted`、`selected.length`、`selfScore`。
3. **OCR 漏行宁标待校验不猜测**：当前 7 道待校验题全部因「疑似漏行（行距异常）」保守标记；其中只有 `p3-q2` 是客观题，其余 6 道为主观题。
4. **可判分条件统一走 `isGradable(q)`**：`isObjective(q) && q.verified !== false`；`verified` 缺省视为可判分，但新数据应显式给布尔值。
5. **复制按钮与卡片聚焦联动是既有行为**：`handleAction('copy')` 的 `stopPropagation()` 阻止不了同一 `#questionList` 上后注册的聚焦同步监听，点非当前题复制按钮会把 `ui.index` 同步过去（不改记录）。如果未来要修，属于交互改动，需补测试并更新文档。
6. **`stats().pending` 与答题卡 `pending` 口径不同**：`stats` 只统计待校验客观题；`cardStatus` 对所有 `verified:false` 的题（含主观题）返回 `pending`。所以第 1 套 `p1-q34` 在答题卡标待校验，但卷头「待校验」数量为 0。
7. **构建脚本高度绑定当前 4 套卷**：路径、页段、题型区间、裁剪区间、38 题假设写死在 Python 和测试里；任何规模变化都要全链路同步，不是只改 JSON。
8. **上下文机制的重要性**：项目此前已靠四份深度文档与 `.workbuddy/memory/` 保持连续性；加入 Cline 风格 Memory Bank 后形成「六份快速记忆 + 四份深度文档」双层结构，2026-12-15 统一归档到 `docs/context/`（`memory-bank/` 子目录），规则与引用已同步更新。
9. **Git 上传范围与边界**：入库存放源码、题库 JSON、脚本、报告/截图与上下文文档；原始 PDF（约 80MB，含版权资料）、`temp/`（约 155MB OCR 中间产物）、`backups/`、`.workbuddy/`、408OS 研究资料（含第三方 EXE）不入库；`.gitignore` 同时覆盖 `.env*`、密钥/证书/凭据、依赖与缓存。首次提交前扫描未发现令牌、私钥、密码、邮箱或本机用户路径等敏感信息。

---

## 6. 下一步计划与待确认事项

> 以下均为**待用户确认的候选事项**，不是已承诺排期；没有用户指令时不要擅自修改业务代码。

1. **维护本次机制**：后续每次业务改动后按 `.clinerules/memory-bank.md` 同步 `docs/context/memory-bank/` 六份相关文档与 `docs/context/` 四份文档，并追加 `.workbuddy/memory/YYYY-MM-DD.md`；按需 `git commit` / `git push origin main`。
2. **（可选）刷新汇总报告**：重跑 `D:\python\python.exe scripts\final_report.py` 让 `reports/项目测试报告.md` 反映 2026-12-15 的最新功能测试与复制测试结果（当前该 MD 仍为 2026-12-13 时间戳）。
3. **（候选）核对 7 道待校验题**：对照原卷页确认漏行内容后修正题库并重建三份数据；涉及 OCR 补识或人工核对流程，需用户确认口径。
4. **（候选）补学科/章节标注**：让学科/章节筛选和统计具备实际意义；需先确定标注来源与体系，不得臆造。
5. **（候选）修复已知小问题**：图例缺少「已自评」状态、套卷筛选语义/回写不一致、非当前题点击复制按钮导致当前题索引联动、`reports/项目测试报告.md` 过期、`Quiz.filterQuestions` 未被调用等（详见 `progress.md` 已知问题表）。
6. **（候选）新功能方向**：错题本/收藏、专项练习、定时模考、统计图表、导入题库校验增强等，均需先与用户确认需求并评估离线架构与 `localStorage` 配额影响。

**新会话接手清单（任何 AI / 新开发者）**：

1. 读 `docs/context/memory-bank/` 全部六份（先 `projectbrief.md` 与 `activeContext.md`）。
2. 读 `.clinerules/memory-bank.md`（或根目录 `AGENTS.md`）了解强制维护规则。
3. 按任务需要深入 `docs/context/` 四份文档（索引 `docs/context/README.md`）与 `.workbuddy/memory/MEMORY.md`。
4. 动代码前读对应源码（`index.html`、`js/*.js`、`css/style.css` 或 `scripts/*.py`），确认行号与当前状态；先备份再改。
5. 改完跑相关校验/测试，更新两套文档与工作日志，最后汇报实际运行了什么、结果如何。
6. 提交前运行 `git status --short`，确认不包含 `.workbuddy/`、`temp/`、`backups/`、PDF、408OS 资料或任何敏感信息；按需 `git push origin main`，禁止强推覆盖远程历史。
