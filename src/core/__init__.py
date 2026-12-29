"""Core protocols, immutable configs, and adapter base class (stdlib only)."""

from .adapter import ConfigAdapter
from .method import MethodProtocol, MethodSpec
from .runtime import RuntimeBundleSpec, RuntimeJobConfig, RuntimeProtocol, RuntimeResult
from .types import EvalArmConfig, EvalRunConfig, EvalSummary, RunMetadata

__all__ = [
    "ConfigAdapter",
    "EvalArmConfig",
    "EvalRunConfig",
    "EvalSummary",
    "MethodProtocol",
    "MethodSpec",
    "RunMetadata",
    "RuntimeBundleSpec",
    "RuntimeJobConfig",
    "RuntimeProtocol",
    "RuntimeResult",
]
