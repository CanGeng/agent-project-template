# Fork Checklist — Starting a New Project

Use this checklist whenever you fork/clone `agent-project-template` for a new competition or research project.

## 1. Rename & Reset Identity
- [ ] Update `[project]` metadata (`name`, `description`) in `pyproject.toml`.
- [ ] Replace `README.md` goal, metric direction, and benchmark table.
- [ ] Update `AGENTS.md` with project-specific hard constraints (data splits, leakage boundaries, compute limits, submission quotas, banned libraries).
- [ ] Reset `docs/experiment_log.md` and append project-specific ADRs in `docs/decisions.md`.

## 2. Register Your Data & Suites
- [ ] Place raw/read-only datasets under `work/data/` and document provenance/checksums in `work/README.md`.
- [ ] Freeze deterministic evaluation suites in `experiments/suites.json` (never mutate a published suite name in place).
- [ ] Uncomment `!work/baselines/*.json` in `.gitignore` if you want key baseline JSON snapshots tracked in Git.

## 3. Add a New Method
- [ ] Create a self-contained package under `src/methods/<your_method>/` (zero imports from `src.core`, `src.engines`, `src.runtimes`, `src.adapters`, or `experiments`).
- [ ] Expose an immutable `@dataclass(frozen=True)` config and a class matching `MethodProtocol` (`reset()` and `solve(item)`).
- [ ] Add a thin `ConfigAdapter` subclass under `src/adapters/<your_method>_eval.py`.
- [ ] Wire it inside a composition root script in `experiments/` (ensure `--dry-run` is supported).

## 4. Add a New Runtime (Optional)
- [ ] Implement `RuntimeProtocol` (`run`, `status`, `cleanup`) in `src/runtimes/<backend>.py` importing only `src.core` + stdlib.
- [ ] Guarantee `--dry-run` performs zero network/submission side effects and `cleanup()` only touches resources created by the current run.

## 5. Optional: Publish as a GitHub Template
```bash
gh repo create <owner>/agent-project-template --private --source=. --push
# Then in GitHub Settings -> General, check "Template repository".
```

## 6. Final Sanity Check
```bash
python3 tests/check_repo.py
pytest -q
make dry-run
```
