## Code Structure (Axis 1-A: `code_flat` — Minimal Flat Layout)

Best for: CLI tools, single-module utilities, and early-stage exploratory projects whose module boundaries are not yet clear (default starting point to prevent premature abstraction).

```text
src/     # A small set of focused modules + 1 primary entrypoint
tests/   # Fast verification / unit tests matching each module
lab/     # Isolated throwaway probes for Explore mode (gitignored)
work/    # Unified output root: scratch/, runs/<run_id>/, shared/, deliverables/ (gitignored)
```

### Constraints & Evolution Rules
- `src/` must NEVER import from `lab/`. Do not create empty `utils/`, `helpers/`, or `interfaces/` directories just to look formal.
- **Rule of Three**: Do NOT introduce abstract base classes or configuration frameworks until at least 3 stable variants share a proven boundary. When boundaries stabilize, upgrade to `Stage-Seam` or `DIP` during a dedicated `GC` pass.
- Keep the entrypoint thin: argument parsing, module invocation, and output/persistence only—no core algorithmic logic.
