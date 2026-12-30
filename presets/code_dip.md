## 代码结构（轴 1-C：`code_dip` 依赖倒置 / 端口适配器型）

适用：需要频繁切换多后端/多运行时、仿真与实机解耦、长期维护的工程平台或 Agent 系统。

```text
src/
├── core/       # 纯协议、不可变 dataclass 配置、ConfigAdapter 接口（仅标准库）
├── methods/    # 自包含算法/模型/策略（零外部层依赖）
├── engines/    # 与具体方法、运行时无关的评测/执行引擎
├── runtimes/   # 可插拔计算后端（如本地、集群、模拟器）
└── adapters/   # 唯一同时桥接 core 与 methods 的薄翻译层
experiments/    # 唯一装配根（Wiring Root），在此指定具体 method + adapter + engine + runtime
tests/          # 契约测试、单元测试与可选的 AST 依赖方向检查
lab/            # Explore 模式一次性探针隔离区（不进 Git）
work/           # 只读原始数据、产物与日志（不进 Git）
```

### 单向依赖 DAG

| 层 | 允许依赖的内部层 | 额外约束 |
| :--- | :--- | :--- |
| `src.core` | *(无)* | 仅标准库 |
| `src.methods` | `src.methods` | 自包含，可单独拎出复用 |
| `src.engines` | `src.core`, `src.engines` | 禁依赖 methods / runtimes / adapters |
| `src.runtimes` | `src.core`, `src.runtimes` | 禁依赖 methods / engines / adapters |
| `src.adapters` | `src.core`, `src.methods`, `src.adapters` | 仅做配置/格式翻译 |
| `experiments` | 以上全部 | 唯一允许硬编码具体组合的地方 |

### 关键约束
- 入口脚本默认支持 `--dry-run`，在不启动重算力/提交远程任务前先校验配置与装配契约。
- `src/` 严禁 `import lab/`；如需机械护栏，可在 `tests/` 中加一份**只查 import 方向**（不卡死行数）的轻量 AST 检查。
