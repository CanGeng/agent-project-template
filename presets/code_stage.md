## Code Structure (Axis 1-B: `code_stage` — Stage-Seam Pipeline)

Best for: Algorithm competitions, numerical compilation, data processing, and ML training/evaluation pipelines.

```text
src/
├── primitives/   # Layer 1: Domain-agnostic math / operator primitives
├── stages/       # Layer 2: Vertically sliced, independent computation stages
└── pipeline.py   # Layer 3: Thin orchestrator wiring stage execution order
tests/            # Fast, isolated per-stage unit tests (printing local stage metrics)
lab/              # Isolated throwaway probes for Explore mode (gitignored)
work/             # Unified output root: scratch/, runs/<run_id>/, shared/, deliverables/ (gitignored)
```
*(If the project includes compiled native kernels, place `cpp/` or `cu/` alongside `src/` at the root under the same single-ownership discipline.)*

### Dependency & Seam Rules
1. **Flat 3-Layer One-Way Dependency**: `primitives/` ← `stages/` ← `pipeline.py`. `src/` must NEVER import from `lab/`.
2. **No Lateral Stage Imports**: Files inside `stages/` must NEVER import one another; shared logic moves down into `primitives/`.
3. **Pure-Data Seams**: Stages exchange only lightweight plain data (`dataclass`, `NamedTuple`, arrays/tensors) inside `pipeline.py`—no complex mutable state or hidden globals.
4. **Isolate Before Optimizing**: When running `Optimize / Debug` on a stage, feed fixed upstream fixtures into `tests/` to verify correctness and measure local stage cost in seconds before running the full pipeline.
5. **Atomic Seam Updates**: When changing stage input/output fields, update upstream/downstream call sites and remove deprecated fields in the same edit—never keep dual compatibility fields around.
