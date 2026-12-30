# INIT.md — Project Initialization Protocol (For the Initializing Agent)

Execute the following 4 steps in strict order. **NEVER skip Step 2 to create directories or delete template files prematurely.**

## Step 1: Read Requirements & Propose Selection (`<= 10` lines)

Read the user's project context, consult the two-axis table in `README.md`, and output a concise proposal covering:

1. **Axis 1 (Code Structure)**: Pick one of `code_flat` / `code_stage` / `code_dip` / `code_upstream` with a one-sentence rationale.
   - **Anti-Overengineering Rule**: When module boundaries are still unclear or the project is in early exploration, **always default to `code_flat`** and evolve later during a `GC` pass.
2. **Axis 2 (Computational Experiment Artifacts)**: `Off` or `On` (`exp_artifacts`).
   - Turn `On` whenever the project requires systematic multi-run experiment comparisons or produces run directories / checkpoints that must be preserved as immutable artifacts rather than overwritten in place (whether local or on a remote cluster).
3. **Minimal Initial Directories & Tracking Files**:
   - Copy `STATUS.md` + `MANIFEST.csv` by default.
   - Also copy `LOG.md` and `INDEX.md` if `Axis 2 = On`, the project spans a long horizon, or scattered external assets/notes need indexing.

## Step 2: Wait for Human Sign-Off

**Stop immediately** after presenting the proposal. Do not modify any files until the user confirms or adjusts the selection.

## Step 3: Compose Project Rules & Minimal Skeleton

Once confirmed by the user:

1. **Compose `AGENTS.md`** (replacing the router version) by concatenating in order and filling in project-specific details:
   - `base/AGENTS.base.md`
   - The selected `presets/code_*.md`
   - `presets/exp_artifacts.md` (if `Axis 2 = On`)
   - A final `"Project Environment & Verification"` section (language/runtime/venv, primary entrypoints & fast verification commands, and project-specific redlines)
2. **Generate `.gitignore`**: Copy `base/gitignore.base` to `.gitignore` and tailor entries to the project's stack.
3. **Copy Tracking Files**: Copy only the confirmed templates from `templates/` to the repository root (if legacy notes already exist, register their paths in `INDEX.md` rather than moving files around).
4. **Create Minimal Empty Directories**:
   - For `code_flat` / `code_stage` / `code_dip`: create the minimal directories defined by the chosen preset (`src/`, `tests/`, `lab/`, `work/`—subdirectories inside `work/` are created on demand). **Do NOT populate dummy boilerplate or placeholder business code.**
   - For `code_upstream`: **do not alter the upstream directory layout**; only ensure `scratch/` and `work/` are ignored in `.gitignore`.
5. **Rewrite `README.md`**: Replace the template documentation with a concise overview of the project goal, directory layout, environment setup, and key commands.

## Step 4: Self-Clean Scaffolding

After verifying the composed `AGENTS.md`, `.gitignore`, tracking files, and `README.md`, remove the template scaffolding:

- Delete `INIT.md`, `base/`, `presets/`, and `templates/`.

Report the final directory tree and key conventions to the user, and **ask whether to create the initial `git commit` (never commit or push without explicit approval)**.
