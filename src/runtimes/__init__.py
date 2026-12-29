"""Pluggable execution runtime backends (only depend on src.core)."""

from .local import LocalRuntime, LocalRuntimeConfig
from .slurm import SlurmRuntime, SlurmRuntimeConfig

__all__ = ["LocalRuntime", "LocalRuntimeConfig", "SlurmRuntime", "SlurmRuntimeConfig"]
