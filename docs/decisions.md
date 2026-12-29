# Architecture Decision Records (ADR)

Record key structural, metric, or tooling decisions here so future sessions understand *why* rules exist.

## ADR-001: Dependency Inversion + 10+10 Directory Budget + `work/` Isolation

- **Date**: 2026-12-29
- **Status**: Accepted
- **Context**: AI-assisted research and competition repositories tend to drift into giant monolithic scripts, copy-pasted `*_v2_final.py` variants, hidden global configs, unverified inline eval scripts, and cluttered root folders.
- **Decision**:
  1. Adopt a strict unidirectional DAG (`src/core` -> `src/engines`, `src/runtimes`; `src/methods` self-contained; `src/adapters` as the sole Config translation layer; `experiments/` as the composition root).
  2. Enforce `<= 10` subdirectories and `<= 10` files per directory (matching global workspace conventions), while placing gitignored datasets, run outputs, baselines, submissions, and read-only archives under `work/`.
  3. Enforce rules mechanically via `tests/check_repo.py` configured declaratively in `pyproject.toml`.
- **Consequences**: Adding a new method or runtime requires one extra thin adapter/config file, but prevents cross-layer coupling and keeps automated verification fast and deterministic.
