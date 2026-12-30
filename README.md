# Agent Project Template（两轴可拼装初始化套件）

面向「人类定方向 + AI Agent 分块执行」的极轻项目模板。它不预塞假代码，也不靠硬行数限制制造形式主义，而是用 **通用任务模式 + 行为卫生纪律 + 轻实验台账 + 正交两轴拼装** 覆盖代码工程、算法竞赛、LLM 微调与科学计算项目。

## 设计核心

1. **按任务模式切换纪律**（不再用一套规则同时约束探索与维护）：
   - `Explore`（快速验证/证伪，允许脏，关进 `lab/` / `work/`）
   - `Optimize / Debug`（局部孤立复现，禁静默兜底/放宽验收）
   - `GC / Refactor`（专门做清理、拆分与删废脚本，本轮禁试新想法）
   - `Research / Audit`（严格只读，区分实测/已证与预估/假设）
2. **用行为纪律与定期 GC 控体量**（不设硬行数上限，防止压单行和无意义碎拆）。
3. **「一表 + 一屏 + 一流水」实验跟踪**：`MANIFEST.csv`（血缘总账）+ `STATUS.md`（永远覆写的 1–2 屏快照）+ 可选 `LOG.md`（跑前写假设、时间倒序）。

## 两轴选型表

| 轴 | 选项 | 适用场景 |
| :--- | :--- | :--- |
| **轴 1：代码结构（四选一）** | `code_flat`（**默认起点**） | 工具/CLI、单模块脚本、前期尚未摸清边界的探索项目 |
| | `code_stage` | 算法竞赛、数值编译、数据处理、ML 流水线（`primitives ← stages ← pipeline`） |
| | `code_dip` | 多后端/多运行时切换、仿真与实机解耦、长期工程平台 |
| | `code_upstream` | 外部开源 fork、Lean/CMake 等强约定工具链、多子项目合集或纯笔记库 |
| **轴 2：重算力文物开关** | `Off`（默认） | 秒级/分钟级可复现的本地计算与工程项目 |
| | `On`（`compute_hpc`） | 单次耗时长、烧集群核时/GPU、产出需长期封存复用的任务（如 DFT/MD/MC 计算、LLM 大模型微调） |

## 4 步开新项目

1. 点击 GitHub **Use this template**（或 fork）新建项目仓库。
2. 把项目背景、输入输出、算力环境发给初始化 Agent，让它按 [`INIT.md`](INIT.md) 执行。
3. Agent 返回 `<= 10` 行的选型提案，你确认或改选（拿不准默认 `code_flat`）。
4. Agent 合成专属 `AGENTS.md`、复制所需跟踪文件、创建最小目录，并自动删掉模板脚手架。

## 仓库内容

| 路径 | 用途 |
| :--- | :--- |
| `AGENTS.md` | 未初始化路由，把 Agent 引导到 `INIT.md` |
| `INIT.md` | 初始化 Agent 的 4 步标准执行协议 |
| `base/` | 通用底座规则（`AGENTS.base.md`）与通用忽略规则（`gitignore.base`） |
| `presets/` | 4 套代码结构片段（`code_*.md`）+ 1 套重算力文物片段（`compute_hpc.md`） |
| `templates/` | 可按需复制的空白台账（`STATUS.md`、`MANIFEST.csv`、`LOG.md`、`INDEX.md`） |
