"""Pluggable execution runtime protocol and immutable job dataclasses (stdlib only)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True)
class RuntimeBundleSpec:
    """Code packages and optional artifacts a remote runtime must stage."""

    code_packages: tuple[str, ...] = ("src.core", "src.engines")
    extra_files: tuple[tuple[str, str], ...] = ()
    data_dirs: tuple[str, ...] = ()


@dataclass(frozen=True)
class RuntimeJobConfig:
    """Backend-agnostic job payload handed to any RuntimeProtocol implementation."""

    job_name: str
    suite: str
    arms: tuple[dict[str, Any], ...]
    tasks: tuple[dict[str, Any], ...]
    out_path: str
    bundle: RuntimeBundleSpec
    resume: bool = False
    dry_run: bool = False
    extra_spec: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RuntimeResult:
    """Normalized result returned by any execution runtime."""

    backend: str
    rows: tuple[dict[str, Any], ...]
    errors: int
    out_path: str | None = None
    dry_run: bool = False
    submitted_job_ids: tuple[str, ...] = ()


class RuntimeProtocol(Protocol):
    """Execution backend contract (e.g., LocalRuntime, SlurmRuntime)."""

    def run(self, job: RuntimeJobConfig) -> RuntimeResult:
        """Execute ``job`` (or validate and print the plan if ``job.dry_run``)."""

    def status(self) -> int:
        """Print backend status and return an exit code."""

    def cleanup(self, delete_all: bool = False) -> int:
        """Clean up resources created by this runtime instance and return exit code."""
