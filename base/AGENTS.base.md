# AGENTS.md — Collaboration & Engineering Discipline

> Composed via the initialization protocol. See `README.md` for project overview and commands; see `STATUS.md` for current SOTA, dead ends, and active focus.

## 1. Four Task Modes (Switch per Turn Intent)

Confirm which mode applies before acting. If the user does not specify one, infer from intent—or ask when ambiguous.

### `Explore` (Fast Validation / Falsification)
- **Goal**: Validate or falsify a new idea at minimal cost; **rough code is allowed**.
- **Rules**: Keep throwaway probes in `lab/` (or `scratch/`) and temporary outputs in `work/`. **Do NOT touch working mainline code in `src/`**. Do not extract frameworks prematurely. Record only key metrics and why the idea worked or failed.

### `Optimize / Debug` (Local Tuning / Bug Fixing)
- **Goal**: Push metrics or fix defects in an established module or stage.
- **Rules**: Isolate and reproduce the issue on a minimal input at the module/stage boundary and profile locally before editing in place.
- **Fail Loud (Zero Silent Fallbacks)**: NEVER add silent `try/except` degradation paths, slow fallback workarounds, or relaxed verification thresholds just to "make a run pass." If the intended design fails, let it `raise` immediately so the human can decide whether to pivot.
- Verify net improvement under the exact same evaluation protocol.

### `GC / Refactor` (Consolidation / Garbage Collection)
- **Goal**: Pay down technical debt exclusively; **do NOT test new algorithms or features in this pass**.
- **Rules**: Graduate proven logic into `src/`; split modules that have accumulated mixed responsibilities; delete obsolete scripts and stale outputs (Git preserves history); refresh `STATUS.md` and `MANIFEST.csv`; run regression checks and ask the user before committing.

### `Research / Audit` (Investigation / Forensic Audit)
- **Goal**: Establish ground truth, theoretical bounds, external literature/SOTA, or hidden bugs.
- **Rules**: **Strictly read-only—modify zero existing files.** Explicitly tag conclusions as **`[Measured/Proven]`** vs. **`[Estimated/Hypothesized]`**. Write standalone handoff notes only when requested.

## 2. Behavioral Hygiene (Control Complexity via Habits, Not Hard LOC Caps)

1. **Edit-in-Place**: Evolve existing modules directly in their original files and rely on Git for history. Never accumulate `*_v2`, `*_fast`, `*_new`, `*_old`, or `*.bak` copies. Temporary A/B variants may coexist during a comparison, but the loser must be deleted in the same turn the result lands.
2. **Close-the-Loop Probes & Single Scratchpad**: Reuse and overwrite a single probe script inside `lab/` while investigating one problem instead of spawning `check_1.py`, `check_2.py`, etc. Once answered, close the loop immediately: if effective, fold into `src/` and delete the probe; if falsified, log it in the `STATUS.md` Dead Ends table and delete both probe and artifacts.
3. **Separate by Axis of Change**: Never mix (a) low-level domain-agnostic primitives, (b) core computation/module logic, (c) offline search/training/solver routines, and (d) CLI/IO/reporting glue inside the same file.
4. **Prune Before Grow**: Before adding a new branch to a module, delete falsified branches, dead code, and obsolete flags. Never stack new logic atop dead experiments.
5. **Single-Sentence Responsibility Check**: Before expanding a module, state its responsibility in one sentence. The moment that sentence requires *"...and also handles..."*, split along a genuine semantic boundary—never slice arbitrarily into `part1` / `part2`.

## 3. Experiment Tracking ("One Table + One Screen + One Stream")

- **`MANIFEST.csv` (One Table, Append-Only)**: Append one row per formal run. Always populate `parent` and `diff_from_parent`—if you cannot state what changed relative to `parent`, do not launch the run.
- **`STATUS.md` (One Screen, Overwrite-Only)**: **Always overwrite in place and keep within 1–2 screens; never turn it into an append-only diary.** Maintain only four sections: Current SOTA (with 1-line repro command), Falsified Dead Ends (numbers, root cause, reopen condition), Known Pitfalls (`Symptom → Cause → Fix`), and Active Focus (1–3 items). New agents read this first.
- **`LOG.md` (One Stream, Optional, Reverse-Chronological)**: For multi-week projects. **Before launching**, write what changed and why (hypothesis); **after completion**, add 2 lines of results and attribution. **Never paste raw terminal dumps**—save full logs under `work/logs/` and link the path.

## 4. Safety & Collaboration Redlines

1. **No Non-Temporary Files in `/tmp`**: Write persistent intermediates and checkpoints atomically inside the project target directory (temp file in same directory + `replace`).
2. **Never Leak Secrets or Restricted Assets**: Never commit `.env`, API keys, tokens, credentials, private data, or proprietary weights/binaries.
3. **Ask Before High-Impact Actions**: Never run `git commit`, `git push`, quota-limited external submissions, or destructive actions on shared compute resources without explicit user approval.
4. **Candid Reporting**: Separate measured numbers from estimates; never claim an unverified change is complete.
