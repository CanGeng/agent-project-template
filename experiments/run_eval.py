#!/usr/bin/env python3
"""Composition root: wire Baseline method + ConfigAdapter + EvalEngine + Runtime.

Usage:
  python3 experiments/run_eval.py run --suite smoke --runtime local --out work/runs/dry.json --dry-run
  python3 experiments/run_eval.py run --suite smoke --runtime slurm --out work/runs/s.json --dry-run
  python3 experiments/run_eval.py run --suite smoke --runtime local --out work/runs/smoke.json
  python3 experiments/run_eval.py status --runtime local
  python3 experiments/run_eval.py down --runtime local
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.adapters.baseline_eval import BaselineEvalAdapter, BaselineEvalInput  # noqa: E402
from src.core.runtime import RuntimeProtocol  # noqa: E402
from src.core.types import EvalRunConfig  # noqa: E402
from src.engines.eval_engine import EvalEngine  # noqa: E402
from src.methods.baseline.solver import BaselineConfig  # noqa: E402
from src.runtimes.local import LocalRuntime, LocalRuntimeConfig  # noqa: E402
from src.runtimes.slurm import SlurmRuntime, SlurmRuntimeConfig  # noqa: E402


def _make_runtime(args: argparse.Namespace) -> RuntimeProtocol:
    if args.runtime == "local":
        return LocalRuntime(LocalRuntimeConfig(workers=getattr(args, "workers", 1)))
    if args.runtime == "slurm":
        return SlurmRuntime(
            SlurmRuntimeConfig(
                partition=getattr(args, "partition", "cpu"),
                account=getattr(args, "account", ""),
                gres=getattr(args, "gres", ""),
                time_limit=getattr(args, "time_limit", "01:00:00"),
            )
        )
    raise SystemExit(f"Unknown runtime: {args.runtime!r}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_status = sub.add_parser("status", help="Show backend status.")
    p_status.add_argument("--runtime", choices=("local", "slurm"), default="local")

    p_down = sub.add_parser("down", help="Clean up resources owned by this runtime.")
    p_down.add_argument("--runtime", choices=("local", "slurm"), default="local")
    p_down.add_argument("--all", action="store_true")

    p_run = sub.add_parser("run", help="Run evaluation suite.")
    p_run.add_argument("--suite", default="smoke")
    p_run.add_argument("--suites-path", default="experiments/suites.json")
    p_run.add_argument("--runtime", choices=("local", "slurm"), default="local")
    p_run.add_argument("--out", required=True)
    p_run.add_argument("--name", default="baseline_default")
    p_run.add_argument("--scale", type=float, default=1.0)
    p_run.add_argument("--bias", type=float, default=0.0)
    p_run.add_argument("--workers", type=int, default=1)
    p_run.add_argument("--partition", default="cpu")
    p_run.add_argument("--account", default="")
    p_run.add_argument("--gres", default="")
    p_run.add_argument("--time-limit", default="01:00:00")
    p_run.add_argument("--resume", action="store_true")
    p_run.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()
    runtime = _make_runtime(args)

    if args.cmd == "status":
        return runtime.status()
    if args.cmd == "down":
        return runtime.cleanup(delete_all=bool(args.all))

    arm = BaselineEvalAdapter().translate(
        BaselineEvalInput(
            name=args.name,
            config=BaselineConfig(scale=args.scale, bias=args.bias),
        )
    )
    cfg = EvalRunConfig(
        suite=args.suite,
        suites_path=args.suites_path,
        arms=(arm,),
        out_path=args.out,
        resume=bool(args.resume),
        dry_run=bool(args.dry_run),
    )
    summary = EvalEngine().run(cfg, runtime)
    if not args.dry_run:
        print(f"Summary ({summary.suite}/{summary.backend}): {summary.arm_metrics}")
    return 0 if summary.errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
