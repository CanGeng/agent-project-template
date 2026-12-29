# AGENTS.md — AI Agent Operational Conventions

> Human overview lives in `README.md`; full engineering rules live in `docs/PROJECT_STANDARD.md`.
> Keep this file concise and in sync whenever layout, DAG rules, or entrypoints change.

## Architecture & Directory Layout

Every directory obeys the **10+10 budget** (`<= 10` subdirectories, `<= 10` files; `work/` contents are gitignored).

- `src/core/` — Pure protocols, immutable `@dataclass(frozen=True)` configs, `ConfigAdapter[InCfg, OutCfg]` (**stdlib only**).
- `src/methods/` — Self-contained algorithms/models (e.g., `baseline/`). **Zero imports outside `src.methods` and stdlib/deps.**
- `src/engines/` — Method/runtime-agnostic evaluation & ledger engines (`eval_engine.py`, `ledger.py`).
- `src/runtimes/` — Pluggable compute backends (`local.py`, `slurm.py`).
- `src/adapters/` — Thin glue layer translating method configs into framework configs (ONLY layer bridging both).
- `experiments/` — Composition roots (`run_eval.py`, frozen `suites.json`). **ONLY layer wiring method + adapter + engine + runtime.**
- `tests/` — Automated repo auditor (`check_repo.py`) and offline unit/contract/CLI tests.
- `docs/` — Standard spec, experiment ledger (`experiment_log.md`), ADRs (`decisions.md`), fork checklist.
- `work/` — `data/` (read-only), `runs/`, `baselines/`, `submissions/`, `archive/` (read-only).

## Unidirectional Dependency DAG (Hard Constraint)

| Layer | Allowed Internal Imports | Extra Rule |
| :--- | :--- | :--- |
| `src.core` | *(none)* | stdlib only |
| `src.methods` | `src.methods` | self-contained |
| `src.engines` | `src.core`, `src.engines` | no methods/runtimes/adapters |
| `src.runtimes` | `src.core`, `src.runtimes` | no methods/engines/adapters |
| `src.adapters` | `src.core`, `src.methods`, `src.adapters` | thin translation only |
| `experiments` | all above + `experiments` | composition root |

## Hard Constraints

1. **No version-pileup scripts**: never create `*_v2_final.py`, `*_tmp*.py`, `*.bak`, etc. Put parameter changes in config; use Git for history.
2. **Single Source of Truth**: never hand-edit generated artifacts; modify source and rebuild via generator.
3. **No `/tmp` persistence**: write checkpoints atomically in the target directory (same-dir temp + `os.replace`).
4. **No `rm -rf` or wildcard deletes**: retire obsolete files via `make archive SRC=<path> REASON=<slug>` (moves to `work/archive/YYYY-MM-DD_<reason>/`).
5. **Read-only zones**: never mutate or reorder `work/data/` or `work/archive/`. Never commit `.env` or credentials.
6. **Single eval entrypoint & mandatory `--dry-run`**: always use `experiments/run_eval.py` against frozen `experiments/suites.json`. Run `--dry-run` before any real/remote execution; no ad-hoc inline eval scripts.
7. **Scoped cleanup & resumability**: clean up only resources created by the current run (never `down --all` / `killall`); long jobs must support `--resume`.
8. **Human confirmation required**: never run quota-limited external submissions, force-pushes, or `--force` cluster preemption without explicit human approval.
9. **Honest ledger & file size**: append every verified run (real numbers, commit, config hash, path) to `docs/experiment_log.md`. Keep Python files `<= 800` lines.

## Verification Commands

```bash
python3 tests/check_repo.py
pytest -q
make dry-run
```
