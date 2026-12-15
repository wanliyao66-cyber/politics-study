# 项目 AI 开发规则：Memory Bank 读取与维护机制

> 本文件是本项目的 AI 开发规则（Cline Rules）。参考 Cline 官方 Memory Bank 方法：
> https://github.com/cline/cline/blob/main/docs/best-practices/memory-bank.mdx
> 适用于 Cline 及任何能读取项目文档的 AI 助手；根目录 `AGENTS.md` 是跨工具入口。
> 上下文文档统一归档在 `docs/context/`（索引：`docs/context/README.md`）；Memory Bank 位于 `docs/context/memory-bank/`。
> 最后更新：2026-12-15

---

## 0. 核心前提

AI 的会话记忆在每次新会话/上下文重置后会清空。`docs/context/memory-bank/` 是项目跨会话记忆的**唯一可靠来源**；AI 必须依赖它（以及 `docs/context/`、`.workbuddy/memory/`）理解项目并继续工作。

**强制要求：开始任何任务前，必须先完整读取 `docs/context/memory-bank/` 下全部六份核心文档，这不是可选项。** 在了解当前状态前，不要修改任何文件、运行破坏性命令或假设需求背景。

项目根目录：`E:\工作台\考研刷题网站`。所有文档使用简体中文，Memory Bank 文件名保留英文。项目上下文文档（四份深度文档 + Memory Bank 六份）统一存放在 `docs/context/`；旧的 `AI项目上下文/` 与根目录 `memory-bank/` 已归档合并到该目录。

---

## 1. Memory Bank 结构与层级

```text
docs/context/
├── README.md                # 上下文文档索引、阅读顺序与维护说明
├── 项目说明.md               # 深度文档：定位、用途、功能、界面、体验与验收基线
├── 技术架构.md               # 深度文档：双链路架构、技术栈、数据流
├── 代码结构.md               # 深度文档：目录结构、模块关系、DOM/函数级代码定位
├── 数据与开发规范.md          # 深度文档：数据结构、存储契约、接口、脚本硬编码、开发/测试规范
└── memory-bank/            # Cline 风格 Memory Bank（六份核心文档，跨会话快速记忆）
    ├── projectbrief.md      # 基础：定位、核心需求、范围、目标、硬性约束（最高层，约束其它文档）
    ├── productContext.md    # 为什么存在、目标用户、使用方式、现有功能、UX 目标与取舍
    ├── systemPatterns.md    # 架构、关键决策、目录/模块关系、数据结构、关键代码路径、耦合矩阵、扩展点
    ├── techContext.md       # 技术栈、开发环境、依赖、运行/测试/构建命令、约束、排障
    ├── activeContext.md     # 当前焦点、近期修改、生效决策、协作偏好、洞察、下一步（更新最频繁）
    └── progress.md          # 总体状态、已完成功能、基线、待办、已知问题、决策演进、维护清单
```

- 层级关系：`projectbrief.md` 是基础，约束全部；`productContext.md`、`systemPatterns.md`、`techContext.md` 共同支撑 `activeContext.md` 与 `progress.md`。
- **六份核心文档必须始终存在且保持以上英文文件名**。需要时可在 `docs/context/memory-bank/` 内新增补充文档（如专项功能、接口、测试策略），但不得替代或删除六份核心文档。
- 分工：`docs/context/memory-bank/` 负责跨会话快速恢复、需求定位与导航；`docs/context/` 四份文档（`项目说明.md`、`技术架构.md`、`代码结构.md`、`数据与开发规范.md`）负责函数级/行号级/契约级深度细节。两者必须一致，冲突时以实际源码为准并立即修正文档。

---

## 2. 读取机制（Read）

### 2.1 何时读取

| 触发 | 动作 |
| --- | --- |
| 每次新任务/新会话开始 | **完整读取 `docs/context/memory-bank/` 全部六份** |
| 用户说「遵循项目规则」「按项目约定」「继续上次工作」 | 读全部六份 + 定位当前焦点与下一步 |
| 涉及具体模块/数据结构/接口/行号 | 再读 `docs/context/` 对应文档与将要修改的源码 |
| 涉及最近约定与历史决策 | 读本文件 + `.workbuddy/memory/MEMORY.md` + 最近 `.workbuddy/memory/YYYY-MM-DD.md` |
| 修改业务代码前 | 必须读实际源码相关片段，不能只凭文档记忆；文档行号可能已变化 |
| 用户要求「更新记忆库 / update memory bank」 | 在更新前后都要通读全部六份 |

### 2.2 推荐读取顺序

1. `docs/context/memory-bank/projectbrief.md`（范围与红线）
2. `docs/context/memory-bank/activeContext.md`（现在在做什么、下一步）
3. `docs/context/memory-bank/progress.md`（完成度与已知问题）
4. `docs/context/memory-bank/productContext.md`（用户可见行为）
5. `docs/context/memory-bank/systemPatterns.md`（架构、数据结构、代码路径）
6. `docs/context/memory-bank/techContext.md`（环境、命令、约束）
7. `.clinerules/memory-bank.md`（本规则，确保维护义务）
8. 按需：`docs/context/` 四份、`.workbuddy/memory/MEMORY.md` 与近期日志、目标源码。

### 2.3 读取后的工作方式

- 先根据文档确定需求属于哪类改动：界面/交互、判分/状态/统计、复制文本/按钮、持久化/导入导出、题库内容/生成链、脚本/测试/文档。
- 用「影响面」判断联动文件（见 `systemPatterns.md` 第 9 节），再读对应源码核实。
- 向用户说明你理解了哪些约束；有歧义或与文档冲突时先询问，不要猜。
- 用户要求「生成针对性的修改提示词」时：基于六份记忆库与四份上下文文档，输出能直接交给下一个 AI 的提示词，包含目标、涉及文件/函数/行号、数据结构与规则约束、不可破坏的不变量、测试与文档更新要求，不编造不存在的实现。

---

## 3. 更新机制（Update）

### 3.1 何时更新

满足任一条件即更新：

1. 发现项目新的模式、约定、约束或风险；
2. 完成任何实质性修改（业务代码、题库数据、脚本、测试、配置、目录结构、文档机制）之后；
3. 用户明确要求「更新记忆库 / update memory bank」——**必须逐一审阅全部六份文档**，不能只看最近改的；
4. 上下文需要澄清，或文档与源码不一致时；
5. 会话即将结束、上下文快满、或方向/决策发生变化时。

### 3.2 更新什么（按改动类型映射）

| 改动类型 | 必须更新的文档 |
| --- | --- |
| 新增/修改用户可见功能或交互 | `productContext.md`、`progress.md`、`activeContext.md`、`systemPatterns.md`（若涉及路径/模板）、`docs/context/项目说明.md` 等 |
| 改判分/状态/统计/估分 | `systemPatterns.md`、`techContext.md`（测试基线）、`progress.md`、`activeContext.md`、`docs/context/技术架构.md`、`数据与开发规范.md`、`代码结构.md` |
| 改复制文本/按钮/剪贴板策略 | `systemPatterns.md`（`formatCopy`/降级）、`productContext.md`、`progress.md`、`docs/context/` 对应章节与 `scripts/test_copy.py` 预期 |
| 改界面/样式/主题/布局 | `productContext.md`、`systemPatterns.md`（结构与行号）、`techContext.md`（兼容约束）、`progress.md`、`docs/context/项目说明.md`、`代码结构.md` |
| 改存储 key/记录结构/导入导出 | `systemPatterns.md`、`techContext.md`、`progress.md`、`docs/context/数据与开发规范.md` |
| 改题库内容/新增套卷/改题型 | `projectbrief.md`（范围/需求若变）、`systemPatterns.md`（数据与构建链）、`techContext.md`（硬编码假设）、`progress.md`（数据统计/待校验）、`activeContext.md`、`docs/context/` 四份；同步重建 `data/questions.json`、`data/paper-*.json`、`js/question-bank.js` |
| 改脚本/测试/报告/目录结构 | `techContext.md`、`systemPatterns.md`、`progress.md`、`activeContext.md`、`docs/context/代码结构.md` |
| 改技术栈/架构决策/环境 | `projectbrief.md`（若影响约束）、`systemPatterns.md`、`techContext.md`、`activeContext.md`、`progress.md`（决策演进） |
| 只新增文档/规则 | `activeContext.md`、`progress.md`（里程碑/状态）、本规则入口说明保持不变 |

每次更新统一要求：

- 刷新文档头部「最后更新 / 基准快照」日期（当前日期以环境时间为准，可通过系统命令获取，不手算）。
- 更新受影响章节、代码行号、数据统计、测试结果、已知问题状态。
- 未受影响的文档不改动，但用户明确要求「update memory bank」时六份都要审阅并确认状态。
- 追加完成记录到 `.workbuddy/memory/YYYY-MM-DD.md`（当天文件不存在则创建）；长期约定变化同步写入 `.workbuddy/memory/MEMORY.md`。
- 修改 `README.md` 当且仅当用户可见行为/使用方式/目录重大变化；`docs` 与规则不记录敏感信息。

### 3.3 更新原则

- **基于事实**：先读源码、数据和报告再写；不虚构功能、参数、路径、测试结果或行号。
- **精确且精炼**：写结论、契约、位置与边界；不粘贴大段源码；临时搜索结果、调试日志、一次性路径不写入长期记忆。
- **突出不变量**：判分规则、复制格式、ID/存储契约、离线约束、数据三源同步必须明确。
- **如实记录未完成/失败**：测试失败、未验证改动、已知限制要写清楚，不能写成已完成。
- **禁止敏感信息**：不写密钥、密码、Token、个人账号或隐私数据。
- **保持六份核心文件与英文文件名**；不要删除 `docs/context/`（含 `memory-bank/`）、`.workbuddy/`、`backups/`。

---

## 4. 项目硬性约束（修改时必须遵守）

1. **离线 `file://` 优先**：不引入网络请求、CDN、外部字体/图片、登录/后端、运行时 `fetch` 本地 JSON、ES Module、框架或打包器；脚本按 `question-bank.js → storage.js → quiz.js → app.js` 经典加载并挂 `window`。
2. **风格一致**：ES5 风格 `var` + IIFE + 字符串模板；CSS 变量驱动主题/字号；新 UI 兼容深浅色、四档字号、390px 移动端、打印。
3. **题库三源同步**：`data/questions.json` 真源、`data/paper-01..04.json`、`js/question-bank.js` 必须一致；不手改 `js/question-bank.js`；按构建链重建。
4. **ID 与存储稳定**：题目 id `p{paper}-q{no}`、`localStorage` key（`ky_politics_record_v1`、`ky_politics_imported_bank_v1`、`ky_politics_prefs_v1`）和状态字段语义不可随意改；改结构须兼容旧记录。
5. **业务规则不变量**：客观题精确匹配；多选仅少选标 `partial` 且估分 0 分；无倒扣；主观题仅 10/5/0 自评；`verified:false` 客观题不自动判分；复制文本由 `Quiz.formatCopy` 从结构化字段生成，与解析展开状态无关，不含个人作答/自评，改格式必须同步 `scripts/test_copy.py` 的 `expected_copy`；复制不修改学习记录。
6. **只读与保护**：两份原始 PDF 不改；`01_*`～`06_*` 与 `README_408OS.md` 是 408OS 独立研究资料，刷题站需求不改动；`temp/`、`reports/`、`backups/` 不作运行时资源。
7. **数据诚实**：不编造 OCR 文本或分类；`subject`/`chapter` 当前全「待分类」、`year` 全 2027；待校验题不判分。
8. **变更安全与版本管理**：已启用 Git（`main` 分支，`origin` → GitHub 私有仓库 `wanliyao66-cyber/politics-study`）；改业务文件前仍先备份到 `backups/YYYY-MM-DD_<主题>/`（保留相对路径，不纳入 Git）；不修改与需求无关的文件；不记录敏感信息；只提交预期文件，`.workbuddy/`、`temp/`、`backups/`、原始 PDF、408OS 资料与密钥/凭据文件不入库；禁止 `push --force` 覆盖远程历史。
9. **测试与文档**：改动后至少回归 `scripts/test_site.py` 与 `scripts/test_copy.py`；涉及题库先跑 `scripts/validate_questions.py`；结果写入 `reports/`，不伪造通过；同步更新 `docs/context/` 四份、`docs/context/memory-bank/` 相关文档与 `.workbuddy/memory/`。

### 常用命令（项目根目录）

```bat
D:\python\python.exe scripts\validate_questions.py
D:\python\python.exe scripts\test_site.py
D:\python\python.exe scripts\test_copy.py
D:\python\python.exe scripts\final_report.py

git status --short
git add <预期文件>
git commit -m "<说明>"
git push origin main
```

重建题库按 `extract_pdf → refine_ocr → patch_ocr → match_answers → validate_questions → test_site → test_copy → final_report` 顺序执行。脚本硬编码 `BASE = r"E:\工作台\考研刷题网站"` 与 4 套 × 38 题假设，迁移或改题量需同步脚本。

---

## 5. 命令约定（用户话术）

| 用户/触发说法 | AI 应执行 |
| --- | --- |
| 「遵循项目规则」「follow your custom instructions」「按项目约定继续」 | 完整读取 `docs/context/memory-bank/` 六份 → 读本规则 → 按需读上下文文档与源码 → 结合当前状态继续工作 |
| 「初始化记忆库」「initialize memory bank」 | 仅在缺失时创建/补齐 `docs/context/memory-bank/` 六份核心文档（本项目已初始化，通常无需执行） |
| 「更新记忆库」「update memory bank」 | **通读全部六份**并逐份审阅更新；同步 `docs/context/`（若业务有变化）、`.workbuddy/memory/` 日志；汇报更新了哪些文件 |
| 新功能/修改需求 | 先读记忆库 → 明确影响面 → 备份 → 实现 → 校验/测试 → 同步文档 → 汇报实际测试结果与未决事项 |
| 生成「给其他 AI 的修改提示词」 | 基于六份记忆库 + 四份上下文 + 当前源码，输出含目标、文件/函数定位、约束、验收与文档要求的自包含提示词 |

---

## 6. 每次修改完成后的检查清单

- [ ] 已读取全部六份 `docs/context/memory-bank/` 文档并核实相关源码。
- [ ] 已备份将被修改的业务文件到 `backups/YYYY-MM-DD_<主题>/`。
- [ ] 只改了必要文件，未触碰原始 PDF、408OS 目录、敏感信息。
- [ ] 涉及题库时，`data/questions.json`、`data/paper-*.json`、`js/question-bank.js` 三份已同步。
- [ ] 已运行相关校验与测试并如实记录结果。
- [ ] 已同步 `README.md`（如有用户可见变化）与 `docs/context/` 四份文档。
- [ ] 已更新 `docs/context/memory-bank/` 受影响的文档（至少 `activeContext.md`、`progress.md`）。
- [ ] 已追加 `.workbuddy/memory/YYYY-MM-DD.md`；长期约定变化写入 `.workbuddy/memory/MEMORY.md`。
- [ ] 需要提交时：`git status --short` 仅含预期文件（无 `.workbuddy/`、`temp/`、`backups/`、PDF、408OS 资料、密钥/凭据），再 `commit` 并按需 `push origin main`。

> 记住：每次会话重置后，Memory Bank 是连接过去工作的唯一纽带。它的准确性直接决定后续 AI 修改的正确性，必须持续、精确、如实地维护。
