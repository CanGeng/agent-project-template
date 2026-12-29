"""CLI smoke tests for composition root entrypoints."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ENTRYPOINT = str(REPO_ROOT / "experiments" / "run_eval.py")


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, ENTRYPOINT, *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_local_dry_run() -> None:
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "dry.json"
        proc = _run_cli("run", "--suite", "smoke", "--runtime", "local", "--out", str(out), "--dry-run")
        assert proc.returncode == 0, proc.stderr
        assert "[DRY-RUN]" in proc.stdout
        assert not out.exists()


def test_cli_slurm_dry_run() -> None:
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "dry_slurm.json"
        proc = _run_cli(
            "run",
            "--suite",
            "smoke",
            "--runtime",
            "slurm",
            "--partition",
            "cpu",
            "--out",
            str(out),
            "--dry-run",
        )
        assert proc.returncode == 0, proc.stderr
        assert "#SBATCH --partition=cpu" in proc.stdout
        assert not out.exists()


def test_cli_local_real_smoke_run() -> None:
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "smoke.json"
        proc = _run_cli(
            "run",
            "--suite",
            "smoke",
            "--runtime",
            "local",
            "--scale",
            "1.0",
            "--bias",
            "0.5",
            "--out",
            str(out),
        )
        assert proc.returncode == 0, proc.stderr
        data = json.loads(out.read_text(encoding="utf-8"))
        assert "git_commit" in data["metadata"]
        assert "config_hash" in data["metadata"]
        assert len(data["rows"]) == 3
        assert data["summary"]["arm_metrics"]["baseline_default"]["mean_score"] == 0.0
