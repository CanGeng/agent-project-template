"""Method- and runtime-agnostic evaluation engine."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from src.core.runtime import RuntimeBundleSpec, RuntimeJobConfig, RuntimeProtocol
from src.core.types import EvalRunConfig, EvalSummary

from .ledger import append_ledger_jsonl, atomic_write_json, collect_run_metadata


def load_suite_tasks(suites_path: str | Path, suite_name: str) -> tuple[dict[str, Any], ...]:
    """Load a frozen evaluation suite from JSON."""
    raw = json.loads(Path(suites_path).read_text(encoding="utf-8"))
    suites = raw.get("suites", raw)
    if suite_name not in suites:
        available = ", ".join(sorted(suites))
        raise KeyError(f"Unknown suite {suite_name!r}; available: {available}")
    items = suites[suite_name]
    if not isinstance(items, list) or not items:
        raise ValueError(f"Suite {suite_name!r} must be a non-empty list of task dicts")
    return tuple(dict(item) for item in items)


def aggregate_arm_metrics(rows: tuple[dict[str, Any], ...]) -> dict[str, dict[str, float | int]]:
    """Compute per-arm count, error count, and mean score."""
    scores_by_arm: dict[str, list[float]] = defaultdict(list)
    errors_by_arm: dict[str, int] = defaultdict(int)
    counts_by_arm: dict[str, int] = defaultdict(int)
    for row in rows:
        arm = str(row.get("arm", "unknown"))
        counts_by_arm[arm] += 1
        if row.get("status") != "ok" or row.get("score") is None:
            errors_by_arm[arm] += 1
        else:
            scores_by_arm[arm].append(float(row["score"]))

    metrics: dict[str, dict[str, float | int]] = {}
    for arm in sorted(counts_by_arm):
        scores = scores_by_arm[arm]
        metrics[arm] = {
            "count": counts_by_arm[arm],
            "errors": errors_by_arm[arm],
            "mean_score": round(sum(scores) / len(scores), 6) if scores else 0.0,
        }
    return metrics


class EvalEngine:
    """Orchestrates suite loading, runtime execution, metadata persistence, and ledger updates."""

    def run(self, cfg: EvalRunConfig, runtime: RuntimeProtocol) -> EvalSummary:
        tasks = load_suite_tasks(cfg.suites_path, cfg.suite)
        arm_dicts = tuple(arm.to_dict() for arm in cfg.arms)
        code_pkgs = sorted(
            {"src.core", "src.engines"}
            | {pkg for arm in cfg.arms for pkg in arm.method.code_packages}
        )
        bundle = RuntimeBundleSpec(
            code_packages=tuple(code_pkgs),
            extra_files=((cfg.suites_path, cfg.suites_path),),
        )
        job = RuntimeJobConfig(
            job_name=f"eval_{cfg.suite}",
            suite=cfg.suite,
            arms=arm_dicts,
            tasks=tasks,
            out_path=cfg.out_path,
            bundle=bundle,
            resume=cfg.resume,
            dry_run=cfg.dry_run,
            extra_spec=dict(cfg.extra_spec),
        )

        result = runtime.run(job)
        arm_metrics = aggregate_arm_metrics(result.rows)
        summary = EvalSummary(
            suite=cfg.suite,
            backend=result.backend,
            arm_metrics=arm_metrics,
            total_rows=len(result.rows),
            errors=result.errors,
            out_path=None if cfg.dry_run else cfg.out_path,
            dry_run=result.dry_run,
        )

        if not cfg.dry_run:
            resolved_cfg = {
                "suite": cfg.suite,
                "suites_path": cfg.suites_path,
                "backend": result.backend,
                "arms": list(arm_dicts),
                "resume": cfg.resume,
                "extra_spec": dict(cfg.extra_spec),
            }
            meta = collect_run_metadata(suite=cfg.suite, resolved_config=resolved_cfg)
            payload = {
                "metadata": meta.to_dict(),
                "summary": summary.to_dict(),
                "rows": list(result.rows),
            }
            atomic_write_json(cfg.out_path, payload)
            ledger_path = Path(cfg.ledger_path) if cfg.ledger_path else Path(cfg.out_path).parent / "ledger.jsonl"
            append_ledger_jsonl(
                ledger_path,
                {
                    "timestamp_utc": meta.timestamp_utc,
                    "git_commit": meta.git_commit,
                    "git_dirty": meta.git_dirty,
                    "suite": cfg.suite,
                    "backend": result.backend,
                    "config_hash": meta.config_hash,
                    "arm_metrics": arm_metrics,
                    "errors": result.errors,
                    "out_path": cfg.out_path,
                },
            )
        return summary
