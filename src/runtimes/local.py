"""Local in-process execution runtime supporting dry-run, resume, and atomic checkpoints."""

from __future__ import annotations

import importlib
import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.core.method import MethodProtocol, MethodSpec
from src.core.runtime import RuntimeJobConfig, RuntimeResult


@dataclass(frozen=True)
class LocalRuntimeConfig:
    """Configuration for LocalRuntime."""

    workers: int = 1


def _atomic_checkpoint(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".ckpt")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"rows": rows}, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def _instantiate_method(spec_dict: dict[str, Any]) -> MethodProtocol:
    spec = MethodSpec.from_dict(spec_dict)
    mod = importlib.import_module(spec.module)
    cls = getattr(mod, spec.cls)
    return cls(**dict(spec.init_kwargs))


class LocalRuntime:
    """Runs evaluation jobs locally while preserving the RuntimeProtocol contract."""

    def __init__(self, cfg: LocalRuntimeConfig | None = None) -> None:
        self.cfg = cfg or LocalRuntimeConfig()
        self._active_resources: list[str] = []

    def run(self, job: RuntimeJobConfig) -> RuntimeResult:
        if job.dry_run:
            arm_names = [str(a["name"]) for a in job.arms]
            print(
                f"[DRY-RUN] backend=local job={job.job_name} suite={job.suite} "
                f"arms={arm_names} tasks={len(job.tasks)} workers={self.cfg.workers} "
                f"resume={job.resume} out={job.out_path} packages={list(job.bundle.code_packages)}"
            )
            return RuntimeResult(
                backend="local",
                rows=(),
                errors=0,
                out_path=job.out_path,
                dry_run=True,
            )

        out_path = Path(job.out_path)
        rows: list[dict[str, Any]] = []
        done_keys: set[tuple[str, str]] = set()

        if job.resume and out_path.exists():
            existing = json.loads(out_path.read_text(encoding="utf-8"))
            for row in existing.get("rows", []):
                if row.get("status") == "ok":
                    rows.append(row)
                    done_keys.add((str(row["arm"]), str(row["task_id"])))

        token = f"local:{job.job_name}"
        self._active_resources.append(token)
        errors = 0
        try:
            for arm_entry in job.arms:
                arm_name = str(arm_entry["name"])
                method = _instantiate_method(arm_entry["method"])
                for task in job.tasks:
                    task_id = str(task["id"])
                    if (arm_name, task_id) in done_keys:
                        continue
                    try:
                        method.reset()
                        output = method.solve(task)
                        row = {"arm": arm_name, "status": "ok", **output}
                    except Exception as exc:
                        errors += 1
                        row = {
                            "arm": arm_name,
                            "task_id": task_id,
                            "status": "error",
                            "error": repr(exc),
                            "score": None,
                        }
                    rows.append(row)
                    _atomic_checkpoint(out_path, rows)
        finally:
            if token in self._active_resources:
                self._active_resources.remove(token)

        return RuntimeResult(
            backend="local",
            rows=tuple(rows),
            errors=errors,
            out_path=job.out_path,
            dry_run=False,
        )

    def status(self) -> int:
        print(f"LocalRuntime: active={len(self._active_resources)} workers={self.cfg.workers}")
        return 0

    def cleanup(self, delete_all: bool = False) -> int:
        count = len(self._active_resources)
        self._active_resources.clear()
        print(f"LocalRuntime cleanup: cleared={count} delete_all={delete_all}")
        return 0
