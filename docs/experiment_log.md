# Experiment Log

> Every verified evaluation, ablation, or external submission MUST be recorded here using **persisted measurements** (never estimates).
> Machine-readable entries are automatically appended to `work/runs/ledger.jsonl` by `src/engines/eval_engine.py`.

## Reporting Rules

1. Always record `git_commit` (plus `-dirty` if uncommitted changes existed) and `config_hash`.
2. Never compare scores across different suites, simulator versions, or preprocessing definitions without explicitly flagging the boundary.
3. Failed or regressed experiments stay in the log so future agents do not repeat dead ends.

## Ledger

| Date (UTC) | Suite | Arm / Method | Mean Score ↓ | Errors | Git Commit | Config Hash | Artifact | Notes |
| :--- | :--- | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| *(example)* | `smoke` | `baseline_default` | `0.000000` | `0` | `initial` | `000000000000` | `work/runs/smoke.json` | Replace after first real run |
