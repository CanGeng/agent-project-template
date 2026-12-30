# Agent Project Template

[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1-red.svg)](LICENSE)

A lightweight, composable initialization kit designed for **human-directed, AI-agent-executed** workflows. Instead of pre-populating dummy boilerplate or enforcing arbitrary line-count caps, it combines **explicit task modes, behavioral hygiene rules, lightweight experiment tracking, and two orthogonal configuration axes** across software engineering, algorithm competitions, LLM fine-tuning, and scientific computing.

## Core Design

1. **Switch Discipline by Task Mode** (rather than applying one rigid rule set to both exploration and maintenance):
   - `Explore` — fast validation or falsification; rough code allowed inside `lab/` and `work/`.
   - `Optimize / Debug` — isolated local reproduction first; zero silent fallbacks or relaxed thresholds.
   - `GC / Refactor` — dedicated debt cleanup, module splitting, and dead-script pruning; no new ideas in the same pass.
   - `Research / Audit` — strictly read-only investigation; explicitly separate `[Measured/Proven]` facts from `[Estimated/Hypothesized]` claims.
2. **Control Complexity via Behavioral Habits & Periodic GC** — no arbitrary hard LOC caps that incentivize unreadable one-liners or premature fragmentation.
3. **"One Table + One Screen + One Stream" Experiment Tracking** — `MANIFEST.csv` (append-only lineage ledger) + `STATUS.md` (always-overwritten 1–2 screen snapshot) + optional `LOG.md` (reverse-chronological narrative with pre-run hypotheses).
4. **Lifecycle-Partitioned Artifact Management** — a single unified output root (`work/`: `scratch/`, `runs/<run_id>/`, `shared/`, `deliverables/`) prevents synonymous directory sprawl (`outputs/`, `artifacts/`, `cache/`, `work_v2/`) and orphan "afraid-to-delete" files via deterministic tiered `GC`.

## Two-Axis Selection Guide

| Axis | Option | When to Use |
| :--- | :--- | :--- |
| **Axis 1: Code Structure (pick one)** | `code_flat` (**default**) | CLI tools, single-module utilities, or early-stage projects whose boundaries are not yet clear |
| | `code_stage` | Algorithm competitions, numerical compilation, data processing, ML pipelines (`primitives ← stages ← pipeline`) |
| | `code_dip` | Multi-backend / multi-runtime switching, sim-to-real decoupling, long-lived platforms |
| | `code_upstream` | External open-source forks, rigid toolchain repos (e.g., Lean/CMake), multi-project workspaces, or research note vaults |
| **Axis 2: Experiment Artifacts** | `Off` (**default**) | Standard software engineering, utilities, or lightweight projects without persistent per-run artifact directories |
| | `On` (`exp_artifacts`) | Computational experiments requiring systematic multi-run comparison and immutable run artifacts (local or remote: numerical simulation, parameter sweeps, DFT/MD/MC, model training) |

## Quick Start (4 Steps)

1. Click **Use this template** on GitHub (or clone/fork) to create a new repository.
2. Give your initializing AI agent the project background, inputs/outputs, and compute setup, and instruct it to follow [`INIT.md`](INIT.md).
3. Review the agent's `<= 10`-line configuration proposal and approve or adjust (when in doubt, start with `code_flat`).
4. The agent composes a tailored `AGENTS.md`, copies the chosen tracking files, scaffolds minimal directories, and removes the template scaffolding automatically.

## Repository Contents

| Path | Purpose |
| :--- | :--- |
| `AGENTS.md` | Uninitialized router directing any agent to `INIT.md` |
| `INIT.md` | 4-step initialization protocol for the bootstrapping agent |
| `base/` | Core engineering rules (`AGENTS.base.md`) and base ignore rules (`gitignore.base`) |
| `presets/` | 4 code-structure presets (`code_*.md`) + 1 computational-experiment preset (`exp_artifacts.md`) |
| `templates/` | Blank tracking templates copied on demand (`STATUS.md`, `MANIFEST.csv`, `LOG.md`, `INDEX.md`) |

## License

Licensed under the [MIT + No Capture License (`MITNC-1.1`)](LICENSE) (`SPDX-License-Identifier: LicenseRef-MITNC-1.1`).
