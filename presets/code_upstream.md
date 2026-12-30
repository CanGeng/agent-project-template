## Code Structure (Axis 1-D: `code_upstream` — Upstream-Native Layout)

Best for: Toolchain-dictated repositories (e.g., Lean / `lake`, C++ / `CMake`), external open-source forks, multi-subproject collections, or pure theory / research note vaults.

### Constraints (Zero Directory Intrusion)
1. **Respect Upstream Layout & Build Conventions**: Do NOT force `src/`, `tests/`, or `lab/` directories onto the repo if doing so breaks native tooling or creates upstream merge friction.
2. **Minimal Collaboration Anchors**: Add only root `AGENTS.md` (plus `INDEX.md` and/or `STATUS.md` as needed).
3. **Isolate Throwaway Probes in `scratch/`** (gitignored): Follow close-the-loop cleanup after verification; never scatter scratch scripts across upstream source directories.
4. For pure theory or reference vaults, maintain a lightweight `path → one-line description` map in `INDEX.md` instead of duplicating long notes.
