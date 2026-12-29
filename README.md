# Agent-Friendly Project Template

Forkable Python repository template engineered for reliable human + AI agent collaboration. It enforces **strict Dependency Inversion** (`Config` + `Adapter` + Composition Root), clean directory density (**`<= 10` subdirs and `<= 10` files per folder**), reproducible evaluation ledgers, and automated static governance via `tests/check_repo.py`.

## Architecture (Unidirectional DAG)

```text
src/core/      -> (stdlib only)          Protocols, frozen Config dataclasses, ConfigAdapter[In, Out]
src/methods/   -> src/methods/           Self-contained algorithms/solvers (zero outer imports)
src/engines/   -> src/core/              Method/runtime-agnostic EvalEngine & JSONL ledger
src/runtimes/  -> src/core/              Pluggable backends (local.py, slurm.py)
src/adapters/  -> src/core/, src/methods/ Thin ConfigAdapter translation layer
experiments/   -> (composition root)     Entrypoint CLIs wiring method + adapter + engine + runtime
```

## Quickstart

```bash
# 1. Audit DAG, 10+10 density, line limits, naming, /tmp writes, and --dry-run contracts
python3 tests/check_repo.py

# 2. Run offline unit, contract, governance, and CLI tests
pytest -q

# 3. Validate entrypoints without executing heavy compute or submitting jobs
make dry-run

# 4. Run a real local smoke evaluation against frozen experiments/suites.json
make run-smoke
```

## Forking for a New Project

See [`docs/fork_checklist.md`](docs/fork_checklist.md) for the step-by-step setup guide and [`docs/PROJECT_STANDARD.md`](docs/PROJECT_STANDARD.md) for the full 7-pillar specification. Agent-specific rules live in [`AGENTS.md`](AGENTS.md).

## Current Verified Benchmarks

| Run ID | Method | Suite | Metric (MAE, lower is better) | Git Commit | Artifact |
| :--- | :--- | :--- | ---: | :--- | :--- |
| *(pending)* | `baseline_default` | `smoke` | — | — | `work/runs/smoke.json` |
