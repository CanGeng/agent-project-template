# `work/` — Runtime Data & Artifacts (Gitignored Contents)

This directory keeps large or generated artifacts out of Git and keeps the repository root within the 10+10 budget.

| Subdirectory | Mutability | Purpose |
| :--- | :--- | :--- |
| `data/` | **Read-only** | Raw datasets, simulators, external pools. Record provenance & checksums below. |
| `runs/` | Writable | Evaluation outputs, incremental checkpoints, Slurm scripts/logs, and `ledger.jsonl`. |
| `baselines/` | Append-only | Verified benchmark JSON snapshots referenced by `README.md` / `docs/experiment_log.md`. |
| `submissions/` | Append-only | Code/config snapshots accompanying each external submission + date + public score. |
| `archive/` | **Read-only** | Retired files moved via `make archive SRC=<path> REASON=<slug>` (`YYYY-MM-DD_<reason>/`). |

## Data Provenance

| Name | Source | Version / Checksum | Notes |
| :--- | :--- | :--- | :--- |
| *(none yet)* | — | — | Add entries when forking |
