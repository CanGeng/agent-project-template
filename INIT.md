# INIT.md — 新项目初始化协议（给初始化 Agent）

按以下 4 步顺序执行，**严禁跳过第 2 步直接建目录或删模板文件**。

## 第 1 步：读需求并输出选型提案（`<= 10` 行）

阅读用户的项目背景后，对照 `README.md` 的两轴选型表，仅输出一份极简提案，包含：

1. **轴 1（代码结构）**：在 `code_flat` / `code_stage` / `code_dip` / `code_upstream` 中选一个并写一句理由。
   - **防过度设计原则**：拿不准边界或处于早期探索期时，**一律默认选 `code_flat`**，等后续 `GC` 再演进。
2. **轴 2（计算实验记录开关）**：`Off` 或 `On`（`exp_artifacts`）。
   - 凡需要系统记录多轮计算实验对比、或产出运行目录/checkpoint 需要长期封存复用、不能原地覆盖的（无论本地还是远端集群），选 `On`。
3. **最小初始目录树**与**需要复制的台账文件**：
   - 默认复制 `STATUS.md` + `MANIFEST.csv`；
   - 若 `Axis 2 = On` 或项目周期长、散落外部资料多，追加 `LOG.md` 和 `INDEX.md`。

## 第 2 步：等待人类拍板

输出提案后**立即停手**，等用户确认或改选，不得提前改动任何文件。

## 第 3 步：合成项目并建最小骨架

用户确认后执行：

1. **合成 `AGENTS.md`**（替换当前路由版），按顺序拼接并按本项目信息补齐环境/校验命令段：
   - `base/AGENTS.base.md`
   - 选中的 `presets/code_*.md`
   - 若 `Axis 2 = On`：追加 `presets/exp_artifacts.md`
   - 文末追加「本项目环境与校验命令」（语言/venv、核心运行与验证入口、本项目特有红线）
2. **生成 `.gitignore`**：将 `base/gitignore.base` 复制为 `.gitignore`，按项目技术栈补充/调整忽略项。
3. **复制台账文件**：仅把确认需要的模板从 `templates/` 复制到项目根目录（若项目已有旧笔记，在 `INDEX.md` 登记路径即可，不要乱搬）。
4. **创建最小空目录**：
   - `code_flat` / `code_stage` / `code_dip`：按所选 preset 创建最小目录（均包含 `src/`、`tests/`、`lab/`、`work/`；若 `Axis 2 = On`，补充 `archive/`）。**不要预塞假业务代码或无用示例文件。**
   - `code_upstream`：**不破坏原生目录结构**，仅创建 `.gitignore` 中的 `scratch/`。
5. **重写 `README.md`**：精简填写项目目标、目录结构、环境配置、常用命令，移除模板说明内容。

## 第 4 步：过河拆桥（自清理）

确认合成后的 `AGENTS.md`、`.gitignore`、台账和 `README.md` 无误后，删除模板脚手架：

- 删除 `INIT.md`、`base/`、`presets/`、`templates/`。

完成后向用户汇报最终目录树与关键约定，**询问是否执行首次 `git commit`（未经明确同意禁止提交或推送）**。
