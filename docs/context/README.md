# 项目上下文文档索引

> 本目录统一存放「考研政治刷题网站」的项目上下文文档，供开发者、AI 助手与新会话快速理解项目。
> 最后更新：2026-12-15

## 1. 目录结构

```text
docs/context/
├── README.md              本索引（先读）
├── 项目说明.md             项目定位、用途、现有功能、界面布局、体验原则与验收基线
├── 技术架构.md             双链路架构（离线运行时 + Python 数据构建链）、技术栈、数据流
├── 代码结构.md             目录结构、模块关系、DOM / 函数级代码定位与关键路径
├── 数据与开发规范.md        题库数据结构、存储契约、接口、脚本硬编码、开发与测试规范
└── memory-bank/           Cline 风格 Memory Bank（跨会话快速记忆，六份核心文档）
    ├── projectbrief.md    范围、核心需求、目标、硬性约束
    ├── productContext.md  用途、使用方式、现有功能、用户体验
    ├── systemPatterns.md  架构、关键决策、模块关系、数据结构、关键代码路径
    ├── techContext.md     技术栈、环境、依赖、运行/测试/构建命令
    ├── activeContext.md   当前焦点、近期修改、决策、下一步
    └── progress.md        进度、已完成功能、待办、已知问题
```

## 2. 阅读顺序

1. **任何任务开始前**：先读 `memory-bank/` 全部六份（建议顺序：`projectbrief.md` → `activeContext.md` → `progress.md` → `productContext.md` → `systemPatterns.md` → `techContext.md`），再读本目录四份深度文档中与任务相关的部分，最后**核实将要修改的源码**。
2. **只想快速了解项目**：读 `项目说明.md`（是什么/能做什么）+ `memory-bank/projectbrief.md`（红线与约束）。
3. **要改代码/数据/脚本**：读 `技术架构.md`、`代码结构.md`、`数据与开发规范.md` 与 `memory-bank/systemPatterns.md`、`techContext.md`。
4. **要接手当前工作**：读 `memory-bank/activeContext.md` 与 `progress.md`。

## 3. 文档分工与维护

- `memory-bank/` 六份：跨会话快速恢复、需求定位与导航，**更新最频繁**；文件名保持英文。
- 本目录四份中文文档：函数级 / 行号级 / 契约级深度细节，与 Memory Bank 保持一致。
- 两套文档冲突时以实际源码为准，并立即修正文档。
- 完整读取/更新机制、改动类型→需更新文档映射表、项目硬性约束见项目根目录 `.clinerules/memory-bank.md` 与 `AGENTS.md`。
- 每次完成项目修改后：同步更新受影响文档（至少 `memory-bank/activeContext.md`、`progress.md`）、刷新文档头部日期/基准快照，并按需更新 `README.md`。
- 本目录文档不记录密钥、密码、Token、个人账号等敏感信息。
- `.workbuddy/memory/` 是 WorkBuddy 本机工作日志与长期记忆，仅本地保留，不纳入 Git 仓库。
