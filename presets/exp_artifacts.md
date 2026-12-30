## Computational Experiment & Artifact Rules (Axis 2: `exp_artifacts = On`)

Best for: Computational experiment projects requiring systematic multi-run comparisons, reusable run outputs, or costly executions (on local workstations/GPUs or remote clusters alike: numerical simulation, parameter sweeps, DFT/MD/MC calculations, model training).

> **Key Inversion vs. Code Editing**: Code under `src/` or `scripts/` still evolves **in place** (tracked by Git), whereas **completed experiment/run directories are immutable artifacts**—never overwrite their configs or outputs in place to re-run.

### 1. Immutable Run Directories & Archival (Overrides Default `GC` Slimming)
- Assign every formal run a unique, immutable `run_id` (encoding system/config semantics or sequence number) under `work/runs/<run_id>/` (or record `<host>:<path>` in `MANIFEST.csv` when outputs reside on a remote compute host). To resume or re-run with modified parameters, **always allocate a new `runN/` or `run_id`** and leave prior run inputs/configs intact.
- Once recorded in `MANIFEST.csv`, a `run_id` never changes (its directory may be moved for archival, but its ID is permanent).
- Unlike standard software projects, historical run outputs are scientific artifacts that may require re-analysis: do **not** `rm -rf` or strip superseded/invalid formal run directories; move them intact into `work/archive/` (or remote cold storage) and mark `superseded-by:<new_id>` or `invalid` in `MANIFEST.csv`.

### 2. Single Launch & Configuration Template
- Maintain **one canonical launch/config template** parameterized via config files or environment variables. **Never** clone a new `run_exp_xxx.sh` script per parameter tweak.
- On shared machines or remote clusters, explicitly verify resource limits, thread counts, and queue/lease quotas before launching; never hardcode forbidden raw device IDs or spawn unmanaged background daemons.

### 3. Pre-Run Gate & Ledger Closure
- **Mandatory Pre-Run Question**: Before launching, record in `LOG.md` (top entry) and `MANIFEST.csv`: **"Relative to `parent`, which exact parameters or code changed, and why?"** If you cannot answer this clearly, do NOT launch the run.
- **Controlled `MANIFEST.csv` Status Vocabulary**: `queued` / `running` / `done` / `failed` / `invalid` / `superseded-by:<id>` / `input-only`.
- **Clean Exit ≠ True Convergence**: Verify convergence and acceptance criteria inside authoritative output logs before marking a run `done`.
- **Capture Pitfalls Immediately**: Log solver, numerical, environment, or scripting pitfalls as `Symptom → Cause → Fix` in `STATUS.md` (or the project section of `AGENTS.md`) as soon as they occur.
- **Protect Master Ledgers During Remote Sync**: If syncing with remote machines, keep all root tracking documents (`AGENTS.md`, `STATUS.md`, `MANIFEST.csv`, `LOG.md`, `INDEX.md`) in rsync/sync exclude lists so stale remote copies never overwrite them silently.
