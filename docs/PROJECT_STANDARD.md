# 项目工程与 AI Agent 协作规范（7 大支柱）

本规范沉淀自科研与算法竞赛工程实践，配合 `tests/check_repo.py` 将核心条款转化为可自动校验的门禁。

---

## 1. 架构与边界规范（DIP + 单向 DAG）

- **依赖倒置与单向 DAG**：
  - `src/core/`：只放 `Protocol`、不可变 `@dataclass(frozen=True)` Config 与泛型 `ConfigAdapter[InCfg, OutCfg]`，**仅依赖 Python 标准库**。
  - `src/methods/`：算法/模型实现完全自包含，**禁止反向 import 框架、运行时或评测代码**。
  - `src/engines/`、`src/runtimes/`：框架层仅依赖 `src.core` 与自身，**横向隔离**，不写死具体模型名或算力后端。
  - `src/adapters/`：**唯一**允许同时认识具体方法与框架 Config 的薄胶水层（继承 `ConfigAdapter`）。
  - `experiments/`（组合根）：**唯一**允许指定具体方法、Adapter 与 Runtime 的工作脚本入口。
- **不可变配置与显式契约**：跨层传参一律使用 typed frozen dataclass 或 JSON schema，禁止隐式全局状态、无类型 `dict` 四处透传，或用 `os.environ` 偷偷传业务参数（环境变量仅用于路径、设备号与密钥）。
- **单文件复杂度红线**：非自动生成的 `.py` 文件默认 `<= 800` 行，防止 Agent 不断往单文件里堆逻辑。

---

## 2. 目录治理与防脚本堆砌规范

- **10+10 目录密度预算**：除 `work/` 与忽略的缓存目录外，每个目录最多包含 **10 个子目录**和 **10 个文件**；超限说明需要抽象模块或归档清理。
- **单一事实来源（SSOT）**：明确区分手写源码与自动生成产物（如 `.ipynb`、打包单文件提交脚本）。**禁止手改生成产物**，改源码后重跑生成器。
- **禁止版本后缀复制粘贴**：严禁产生 `train_v2_final.py`、`eval_fixed.py`、`*_tmp*`、`*.bak` 等平铺变体。参数变更进 Config，多分支进注册表/模块，历史版本交给 Git。
- **只读区与安全退场区分离**：
  - `work/data/` 与 `work/archive/` 为**只读区**，Agent 禁止修改或重排。
  - **严禁 `rm -rf` 或通配删除**；退场文件统一运行 `make archive SRC=<path> REASON=<slug>` 移入 `work/archive/YYYY-MM-DD_<reason>/`。
- **Git 边界与密钥隔离**：仅源码、轻配置与文档进 Git；大数据、权重、日志与 `.env` 严禁提交。

---

## 3. 运行时、算力与防故障规范

- **本地与远端算力红线**：明确本地开发机/登录节点只做编辑、静态检查、离线单测与 `--dry-run`；重计算一律经由对应 Runtime 后端提交。
- **先 `--dry-run` 后真跑**：`experiments/` 下所有入口脚本必须支持 `--dry-run`，做到零副作用打印执行计划与 `#SBATCH`/资源参数。
- **断点续跑与原子落盘**：
  - **严禁使用 `/tmp` 持久化文件**；checkpoint 与结果 JSON 一律在目标目录内写临时文件并 `os.replace()` 原子替换。
  - 长任务必须周期性落盘并支持 `--resume` 幂等续跑。
- **超时余量与 OOM 防护**：并发 worker 上限、内存上限与安全时间预算须低于平台硬上限，避免被强杀导致全盘归零。
- **作用域清理（Scoped Cleanup）**：Runtime 在 `finally` 或 `cleanup()` 中只清理**本次实例创建的资源**，严禁 `down --all` / `killall` / 无差别 `scancel`。
- **共享集群礼仪**：显式申报 GPU/CPU/时限，遵守队列配额与集群资源租约规范，禁止擅自抢卡。

---

## 4. 实验可复现与诚实评测规范

- **唯一评测入口 + 冻结评测集**：对比必须走 `experiments/run_eval.py` 与冻结的 `experiments/suites.json`（若要变更评测口径，新增 suite 名而不要原地覆盖）。禁止现写一次性内联评测脚本。
- **结果自带完整元信息**：每次正式运行自动记录 `timestamp_utc`、`hostname`、`git_commit`、`git_dirty`、`suite`、`config_hash` 与完整 `resolved_config`。
- **强制实验台账**：每次正式评测、A/B 消融或线上提交出分后，必须把落盘实测数字、commit、config_hash 与产物路径追加到 `docs/experiment_log.md`（程序同时自动追加 `work/runs/ledger.jsonl`）。禁止估算或隐瞒失败实验。
- **领域诚实性边界**：在项目级 `AGENTS.md` 写明不可违背的红线（如防数据泄漏、严格因果性、禁用库与断网约束、不同版本口径不可混比）。

---

## 5. 提交与不可逆操作门禁

- **人工确认**：消耗每日配额的外部提交、`git push --force`、删除远端资源、`--force` 强占共享卡等不可逆动作，必须获得人类用户明确确认。
- **提交前回归与快照**：提交前通过离线检查与沙盒冒烟；每次提交在 `work/submissions/` 留存当时源码/配置快照、提交版本与线上分数。

---

## 6. 文档分工与防腐烂规范

- `README.md`：**给人类看**——项目目标、DAG 总览、常用命令、当前最优基准表。
- `AGENTS.md`：**给 Agent 看**——硬约束、DAG 表、环境红线、验证命令（严格控制在 60–90 行内）。
- `docs/`：**设计沉淀**——本规范、实验台账、架构决策记录（ADR）、Fork 清单。
- **同提交同步**：改动目录结构、DAG 规则、入口参数或硬约束时，必须在同一次修改中同步更新 `AGENTS.md`。

---

## 7. 自动化门禁（`tests/check_repo.py`）

将上述规范固化在 `pyproject.toml` 的 `[tool.repo_audit]` 中，由 `tests/check_repo.py` 每次改动后强制校验：

1. **AST `import` DAG 审计**（含相对导入解析）与 `src.core` 纯标准库审计；
2. **目录密度审计**（每目录 `<= 10` 子目录、`<= 10` 文件）；
3. **单文件行数审计**（`<= 800` 行，支持显式 `generated_files` 白名单）；
4. **命名规范审计**（拦截 `*_v2_final*`、`*_tmp*`、`*.bak`）；
5. **`/tmp` 路径硬编码审计**（忽略 docstring，显式例外需加 `# allow-tmp`）；
6. **密钥文件防误放审计**（拦截根目录 `.env`）；
7. **组合根 `--dry-run` 契约审计**（`experiments/*.py` 必须提供 `--dry-run`）。
