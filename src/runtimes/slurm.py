"""Slurm runtime template supporting dry-run script rendering and scoped cancellation."""

from __future__ import annotations

import os
import shlex
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from src.core.runtime import RuntimeJobConfig, RuntimeResult


@dataclass(frozen=True)
class SlurmRuntimeConfig:
    """Slurm submission parameters (override in composition root only)."""

    partition: str = "cpu"
    account: str = ""
    gres: str = ""
    time_limit: str = "01:00:00"
    cpus_per_task: int = 4
    mem: str = "16G"
    job_dir: str = "work/runs/slurm"


class SlurmRuntime:
    """Renders and optionally submits Slurm batch jobs with instance-scoped cleanup."""

    def __init__(self, cfg: SlurmRuntimeConfig | None = None) -> None:
        self.cfg = cfg or SlurmRuntimeConfig()
        self._created_job_ids: list[str] = []

    def render_script(self, job: RuntimeJobConfig) -> str:
        log_dir = Path(self.cfg.job_dir)
        lines = [
            "#!/bin/bash -l",
            f"#SBATCH --job-name={job.job_name}",
            f"#SBATCH --partition={self.cfg.partition}",
            f"#SBATCH --time={self.cfg.time_limit}",
            f"#SBATCH --cpus-per-task={self.cfg.cpus_per_task}",
            f"#SBATCH --mem={self.cfg.mem}",
            f"#SBATCH --output={log_dir}/{job.job_name}-%j.out",
            f"#SBATCH --error={log_dir}/{job.job_name}-%j.err",
        ]
        if self.cfg.account:
            lines.append(f"#SBATCH --account={self.cfg.account}")
        if self.cfg.gres:
            lines.append(f"#SBATCH --gres={self.cfg.gres}")

        resume_flag = " --resume" if job.resume else ""
        cmd = (
            f"python3 experiments/run_eval.py run "
            f"--suite {shlex.quote(job.suite)} "
            f"--runtime local "
            f"--out {shlex.quote(job.out_path)}"
            f"{resume_flag}"
        )
        lines.extend([
            "",
            "set -euo pipefail",
            f"mkdir -p {shlex.quote(str(log_dir))}",
            f"srun {cmd}",
            "",
        ])
        return "\n".join(lines)

    def run(self, job: RuntimeJobConfig) -> RuntimeResult:
        script = self.render_script(job)
        if job.dry_run:
            print(f"[DRY-RUN] backend=slurm job={job.job_name} (not submitted)")
            print(script, end="")
            return RuntimeResult(
                backend="slurm",
                rows=(),
                errors=0,
                out_path=job.out_path,
                dry_run=True,
            )

        job_dir = Path(self.cfg.job_dir)
        job_dir.mkdir(parents=True, exist_ok=True)
        fd, script_tmp = tempfile.mkstemp(dir=str(job_dir), prefix=f"{job.job_name}.", suffix=".sbatch")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(script)
            script_path = job_dir / f"{job.job_name}.sbatch"
            os.replace(script_tmp, script_path)
        except Exception:
            if os.path.exists(script_tmp):
                os.unlink(script_tmp)
            raise

        proc = subprocess.run(["sbatch", "--parsable", str(script_path)], capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            print(f"sbatch failed: {(proc.stderr or proc.stdout).strip()}")
            return RuntimeResult(backend="slurm", rows=(), errors=1, out_path=job.out_path, dry_run=False)

        job_id = proc.stdout.strip().split(";")[0]
        if job_id:
            self._created_job_ids.append(job_id)
        return RuntimeResult(
            backend="slurm",
            rows=(),
            errors=0,
            out_path=job.out_path,
            dry_run=False,
            submitted_job_ids=(job_id,) if job_id else (),
        )

    def status(self) -> int:
        print(f"SlurmRuntime: tracked_jobs={self._created_job_ids}")
        if not self._created_job_ids:
            return 0
        proc = subprocess.run(["squeue", "-j", ",".join(self._created_job_ids)], check=False)
        return proc.returncode

    def cleanup(self, delete_all: bool = False) -> int:
        # Never blanket-cancel other jobs unless explicitly requested via scoped list.
        if delete_all:
            print("SlurmRuntime cleanup: refusing blanket scancel; cancel only tracked job IDs.")
            return 1
        if not self._created_job_ids:
            print("SlurmRuntime cleanup: no tracked jobs created by this instance.")
            return 0
        ids = list(self._created_job_ids)
        proc = subprocess.run(["scancel", *ids], check=False)
        if proc.returncode == 0:
            self._created_job_ids.clear()
        return proc.returncode
