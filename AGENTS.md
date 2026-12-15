# AGENTS.md · 项目 AI 开发入口

本文件适用于所有 AI 编程助手（Cline、WorkBuddy、Cursor、Codex 等）。完整规则见 `.clinerules/memory-bank.md`（Cline Rules，Memory Bank 读取与维护机制全文）。项目上下文文档统一归档在 `docs/context/`（索引见 `docs/context/README.md`）。

## 开始任何任务前（强制）

1. **完整读取 `docs/context/memory-bank/` 全部六份文档**（顺序建议）：
   - `docs/context/memory-bank/projectbrief.md` — 定位、核心需求、范围、硬性约束
   - `docs/context/memory-bank/activeContext.md` — 当前焦点、近期修改、决策、下一步
   - `docs/context/memory-bank/progress.md` — 完成度、测试基线、待办、已知问题
   - `docs/context/memory-bank/productContext.md` — 用途、功能、用户体验
   - `docs/context/memory-bank/systemPatterns.md` — 架构、模块、数据结构、关键代码路径
   - `docs/context/memory-bank/techContext.md` — 技术栈、环境、依赖、运行/测试命令
2. 读取 `.clinerules/memory-bank.md` 了解维护义务。
3. 按任务需要深入 `docs/context/` 四份文档（`项目说明.md`、`技术架构.md`、`代码结构.md`、`数据与开发规范.md`）与 `.workbuddy/memory/MEMORY.md`，并**核实将要修改的源码**后再动手。

## 项目速览

- **考研政治刷题网站**：2027 肖秀荣四套卷（4 套 × 38 题 = 152 题），纯静态、`file://` 离线可用、无后端/网络/框架/打包器。
- **运行时**：`index.html` + `css/style.css` + `js/{question-bank,storage,quiz,app}.js`（按此顺序经典脚本加载）+ `assets/images/paper_pNN.jpg`。
- **题库三源**：`data/questions.json`（真源）→ `data/paper-01..04.json`（分卷）→ `js/question-bank.js`（运行时快照，自动生成，勿手改），改题库必须同步三者。
- **环境**：Windows，工作目录 `E:\工作台\考研刷题网站`，Python 用 `D:\python\python.exe`；已初始化 Git 仓库（`main` 分支，远程 `origin` 为 GitHub 私有仓库 `wanliyao66-cyber/politics-study`）；改业务文件前仍先备份到 `backups/YYYY-MM-DD_<主题>/`（不纳入版本库）。
- **测试基线（2026-12-15）**：`validate_questions.py` 0 类问题、待校验 7 题；`test_site.py` 28/28；`test_copy.py` Chrome+Edge 28/28。

## 不可破坏的约定

- 保持离线：不引入网络请求、CDN、外部字体、`fetch` 本地 JSON、ES Module、框架或打包器。
- 不改变业务规则：客观题精确匹配；多选仅少选标 `partial` 且估分 0 分；无倒扣；主观题仅自评；`verified:false` 不自动判分。
- 复制文本由 `Quiz.formatCopy` 读取结构化字段生成，与解析展开无关，不含个人作答/自评；改格式必须同步 `scripts/test_copy.py` 的 `expected_copy`。
- 题目 id `p{paper}-q{no}`、`localStorage` key 与状态字段语义保持稳定。
- 不改两份原始 PDF；不改 `01_*`～`06_*`、`README_408OS.md`（408OS 独立研究资料）；不记录密钥/密码/Token 等敏感信息。
- 只提交源码、数据、脚本、测试报告与上下文文档；`.workbuddy/`、`temp/`、`backups/`、原始 PDF、408OS 资料及 `.env`/密钥/凭据文件由 `.gitignore` 排除，禁止强制添加到版本库。
- 新 UI 用 CSS 变量，兼容深浅色、四档字号、390px 移动端与打印。

## 完成任务后（强制）

1. 运行相关校验/测试并如实汇报：`D:\python\python.exe scripts\validate_questions.py`、`scripts\test_site.py`、`scripts\test_copy.py`、`scripts\final_report.py`。
2. 同步更新 `docs/context/` 四份文档中受影响部分（含基准日期、行号、统计）。
3. 同步更新 `docs/context/memory-bank/` 中受影响的文档（至少 `activeContext.md`、`progress.md`）；用户说「更新记忆库」时必须审阅全部六份。
4. 追加当天记录到 `.workbuddy/memory/YYYY-MM-DD.md`；长期约定变化写入 `.workbuddy/memory/MEMORY.md`。
5. 需要版本管理时：检查 `git status` 与 `git diff`，确认只包含预期文件且无敏感信息 → `git add` 指定文件 → `git commit` → `git push origin main`（禁止 `push --force` 覆盖远程历史）。

**规则全文与改动类型→文档映射表**：`.clinerules/memory-bank.md`。

## 版本管理

- 远程：`origin` → `https://github.com/wanliyao66-cyber/politics-study.git`（私有仓库），主分支 `main`。
- 不入库（见 `.gitignore`）：`/.workbuddy/`、`/temp/`、`/backups/`、`*.pdf`、`01_*`～`06_*`、`README_408OS.md`、`.env*`、密钥/凭据/依赖缓存等。
- 提交前确认 `git status --short`，避免误提交本机环境文件；不要重写或强推已有远程历史。
