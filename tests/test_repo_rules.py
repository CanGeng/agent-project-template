"""Governance tests validating tests/check_repo.py on this repo and synthetic fixtures."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from tests.check_repo import audit_repo

REPO_ROOT = Path(__file__).resolve().parents[1]


def _make_minimal_repo(tmp: Path) -> Path:
    shutil.copy2(REPO_ROOT / "pyproject.toml", tmp / "pyproject.toml")
    for rel in (
        "src/core",
        "src/methods",
        "src/engines",
        "src/runtimes",
        "src/adapters",
        "experiments",
    ):
        d = tmp / rel
        d.mkdir(parents=True, exist_ok=True)
        (d / "__init__.py").write_text("", encoding="utf-8")
    (tmp / "src" / "__init__.py").write_text("", encoding="utf-8")
    return tmp


def test_template_repo_passes_audit() -> None:
    violations = audit_repo(REPO_ROOT)
    assert violations == [], f"Unexpected governance violations: {violations}"


def test_catches_dag_violation() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = _make_minimal_repo(Path(td))
        (root / "src" / "engines" / "bad.py").write_text(
            "from src.methods import something\n",
            encoding="utf-8",
        )
        violations = audit_repo(root)
        assert any("[DAG]" in v and "src.engines" in v and "src.methods" in v for v in violations), violations


def test_catches_non_stdlib_in_core() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = _make_minimal_repo(Path(td))
        (root / "src" / "core" / "bad.py").write_text(
            "import thirdparty_pkg\n",
            encoding="utf-8",
        )
        violations = audit_repo(root)
        assert any("[STDLIB]" in v and "thirdparty_pkg" in v for v in violations), violations


def test_catches_density_violation() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = _make_minimal_repo(Path(td))
        extra_dir = root / "src" / "methods" / "crowded"
        extra_dir.mkdir(parents=True)
        for i in range(11):
            (extra_dir / f"m{i}.py").write_text(f"VAL = {i}\n", encoding="utf-8")
        violations = audit_repo(root)
        assert any("[DENSITY]" in v and "crowded" in v for v in violations), violations


def test_catches_forbidden_filename() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = _make_minimal_repo(Path(td))
        (root / "src" / "methods" / "train_v2_final.py").write_text("X = 1\n", encoding="utf-8")
        violations = audit_repo(root)
        assert any("[NAMING]" in v and "train_v2_final.py" in v for v in violations), violations


def test_catches_hardcoded_tmp_path() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = _make_minimal_repo(Path(td))
        (root / "src" / "engines" / "bad_tmp.py").write_text(
            'OUT = "/tmp/foo.json"\n',
            encoding="utf-8",
        )
        violations = audit_repo(root)
        assert any("[TMP]" in v and "/tmp/foo.json" in v for v in violations), violations


def test_catches_missing_dry_run_in_experiments() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = _make_minimal_repo(Path(td))
        (root / "experiments" / "run_bad.py").write_text(
            "def main():\n    print('hi')\n",
            encoding="utf-8",
        )
        violations = audit_repo(root)
        assert any("[DRY-RUN]" in v and "run_bad.py" in v for v in violations), violations
