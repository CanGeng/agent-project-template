"""Shared immutable evaluation and metadata types (stdlib only)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from .method import MethodSpec


@dataclass(frozen=True)
class EvalArmConfig:
    """Single evaluated arm combining a human-readable name with a MethodSpec."""

    name: str
    method: MethodSpec

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "method": self.method.to_dict()}


@dataclass(frozen=True)
class EvalRunConfig:
    """Framework-level evaluation run configuration."""

    suite: str
    arms: tuple[EvalArmConfig, ...]
    out_path: str
    suites_path: str = "experiments/suites.json"
    ledger_path: str | None = None
    resume: bool = False
    dry_run: bool = False
    extra_spec: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RunMetadata:
    """Provenance metadata persisted with every evaluation output."""

    timestamp_utc: str
    hostname: str
    git_commit: str
    git_dirty: bool
    suite: str
    config_hash: str
    resolved_config: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EvalSummary:
    """Aggregated evaluation outcome returned by EvalEngine."""

    suite: str
    backend: str
    arm_metrics: dict[str, dict[str, float | int]]
    total_rows: int
    errors: int
    out_path: str | None = None
    dry_run: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
