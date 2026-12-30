## Code Structure (Axis 1-C: `code_dip` — Dependency Inversion / Ports & Adapters)

Best for: Projects requiring frequent switching across multiple backends or runtimes, sim-to-real decoupling, or long-lived engineering platforms and agent systems.

```text
src/
├── core/       # Pure protocols, immutable dataclass configs, ConfigAdapter ABCs (stdlib only)
├── methods/    # Self-contained algorithms / models / policies (zero outer-layer dependencies)
├── engines/    # Method- and runtime-agnostic evaluation or execution engines
├── runtimes/   # Pluggable compute/execution backends (local, cluster, simulator)
└── adapters/   # Thin translation layer bridging core contracts and concrete methods
experiments/    # Sole Wiring Root binding concrete method + adapter + engine + runtime
tests/          # Contract tests, unit tests, and optional AST import-direction checks
lab/            # Isolated throwaway probes for Explore mode (gitignored)
work/           # Unified output root: scratch/, runs/<run_id>/, shared/, deliverables/ (gitignored)
```

### One-Way Dependency DAG

| Layer | Allowed Internal Imports | Additional Constraints |
| :--- | :--- | :--- |
| `src.core` | *(none)* | Standard library only |
| `src.methods` | `src.methods` | Self-contained and independently reusable |
| `src.engines` | `src.core`, `src.engines` | Must NOT import methods, runtimes, or adapters |
| `src.runtimes` | `src.core`, `src.runtimes` | Must NOT import methods, engines, or adapters |
| `src.adapters` | `src.core`, `src.methods`, `src.adapters` | Config / format translation only |
| `experiments` | All of the above | Sole place permitted to hardcode concrete wiring |

### Key Constraints
- Entrypoint scripts should support `--dry-run` by default to validate configuration and wiring contracts before launching heavy compute or remote jobs.
- `src/` must NEVER import from `lab/`. If mechanical guardrails are desired, add a lightweight AST test in `tests/` checking **import directions only** (never hard line-count limits).
