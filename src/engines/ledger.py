"""Run provenance metadata, same-directory atomic JSON writes, and JSONL ledger."""

from __future__ import annotations

import hashlib
import json
import os
import socket
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.core.types import RunMetadata


def _git_output(args: list[str], cwd: Path | None = None) -> str:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(cwd) if cwd is not None else None,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except Exception:
        pass
    return ""


def collect_run_metadata(
    suite: str,
    resolved_config: dict[str, Any],
    repo_root: Path | None = None,
) -> RunMetadata:
    """Capture git commit, dirty status, UTC timestamp, host, and config hash."""
    commit = _git_output(["rev-parse", "--short", "HEAD"], cwd=repo_root) or "nogit"
    dirty = bool(_git_output(["status", "--porcelain"], cwd=repo_root))
    canonical = json.dumps(resolved_config, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    cfg_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]
    return RunMetadata(
        timestamp_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        hostname=socket.gethostname(),
        git_commit=commit,
        git_dirty=dirty,
        suite=suite,
        config_hash=cfg_hash,
        resolved_config=resolved_config,
    )


def atomic_write_json(path: Path | str, payload: Any) -> Path:
    """Atomically write JSON via a temporary file in the target directory (never /tmp)."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=f".{target.name}.", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2, sort_keys=True)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, target)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    return target


def append_ledger_jsonl(ledger_path: Path | str, record: dict[str, Any]) -> Path:
    """Append one compact JSONL experiment ledger entry."""
    target = Path(ledger_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n"
    with open(target, "a", encoding="utf-8") as fh:
        fh.write(line)
        fh.flush()
    return target
