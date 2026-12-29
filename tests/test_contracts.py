"""Contract tests for ConfigAdapter, EvalEngine, ledger, LocalRuntime, and SlurmRuntime."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from src.adapters.baseline_eval import BaselineEvalAdapter, BaselineEvalInput
from src.core.runtime import RuntimeBundleSpec, RuntimeJobConfig
from src.core.types import EvalRunConfig
from src.engines.eval_engine import EvalEngine
from src.engines.ledger import atomic_write_json
from src.methods.baseline.solver import BaselineConfig
from src.runtimes.local import LocalRuntime, LocalRuntimeConfig
from src.runtimes.slurm import SlurmRuntime, SlurmRuntimeConfig

REPO_ROOT = Path(__file__).resolve().parents[1]
SUITES_PATH = str(REPO_ROOT / "experiments" / "suites.json")


def test_adapter_translates_baseline_config() -> None:
    arm = BaselineEvalAdapter().translate(
        BaselineEvalInput(name="b_custom", config=BaselineConfig(scale=2.0, bias=-0.5))
    )
    assert arm.name == "b_custom"
    assert arm.method.module == "src.methods.baseline.solver"
    assert arm.method.cls == "BaselineSolver"
    assert dict(arm.method.init_kwargs) == {"bias": -0.5, "scale": 2.0}


def test_eval_engine_local_dry_run_and_real_run_and_resume() -> None:
    arm = BaselineEvalAdapter().translate(BaselineEvalInput())
    with tempfile.TemporaryDirectory() as td:
        out_path = Path(td) / "smoke.json"
        ledger_path = Path(td) / "ledger.jsonl"

        # 1. Dry-run writes nothing
        dry_cfg = EvalRunConfig(
            suite="smoke",
            suites_path=SUITES_PATH,
            arms=(arm,),
            out_path=str(out_path),
            ledger_path=str(ledger_path),
            dry_run=True,
        )
        dry_summary = EvalEngine().run(dry_cfg, LocalRuntime(LocalRuntimeConfig(workers=1)))
        assert dry_summary.dry_run is True
        assert dry_summary.errors == 0
        assert not out_path.exists()
        assert not ledger_path.exists()

        # 2. Seed partial checkpoint for resume test
        atomic_write_json(
            out_path,
            {
                "rows": [
                    {
                        "arm": "baseline_default",
                        "task_id": "s1",
                        "status": "ok",
                        "prediction": 999.0,
                        "target": 1.5,
                        "score": 0.123456,
                    }
                ]
            },
        )

        # 3. Real run with resume keeps s1 and executes s2, s3
        cfg = EvalRunConfig(
            suite="smoke",
            suites_path=SUITES_PATH,
            arms=(arm,),
            out_path=str(out_path),
            ledger_path=str(ledger_path),
            resume=True,
            dry_run=False,
        )
        summary = EvalEngine().run(cfg, LocalRuntime())
        assert summary.errors == 0
        assert summary.total_rows == 3

        saved = json.loads(out_path.read_text(encoding="utf-8"))
        assert saved["metadata"]["suite"] == "smoke"
        assert len(saved["metadata"]["config_hash"]) == 12
        by_id = {r["task_id"]: r for r in saved["rows"]}
        assert by_id["s1"]["prediction"] == 999.0  # skipped via resume
        assert by_id["s2"]["score"] == 0.5
        assert by_id["s3"]["score"] == 0.5

        ledger_lines = ledger_path.read_text(encoding="utf-8").strip().splitlines()
        assert len(ledger_lines) == 1
        entry = json.loads(ledger_lines[0])
        assert entry["suite"] == "smoke"
        assert entry["config_hash"] == saved["metadata"]["config_hash"]


def test_slurm_runtime_dry_run_renders_sbatch(capsys) -> None:
    runtime = SlurmRuntime(
        SlurmRuntimeConfig(partition="critical", account="demo", gres="gpu:1", time_limit="02:00:00")
    )
    job = RuntimeJobConfig(
        job_name="eval_smoke",
        suite="smoke",
        arms=({"name": "baseline_default", "method": {}},),
        tasks=({"id": "s1", "x": 1.0, "target": 1.5},),
        out_path="work/runs/slurm_out.json",
        bundle=RuntimeBundleSpec(),
        dry_run=True,
    )
    res = runtime.run(job)
    captured = capsys.readouterr().out
    assert res.dry_run is True
    assert res.errors == 0
    assert "#SBATCH --partition=critical" in captured
    assert "#SBATCH --account=demo" in captured
    assert "#SBATCH --gres=gpu:1" in captured
    assert "#SBATCH --time=02:00:00" in captured
    assert runtime.cleanup(delete_all=True) == 1
    assert runtime.cleanup(delete_all=False) == 0
