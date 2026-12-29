"""Method specification dataclass and runtime protocol (stdlib only)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class MethodSpec:
    """Serializable specification for dynamically constructing a method."""

    name: str
    module: str
    cls: str
    init_kwargs: tuple[tuple[str, Any], ...] = ()
    code_packages: tuple[str, ...] = ("src.methods",)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "module": self.module,
            "cls": self.cls,
            "init_kwargs": {k: v for k, v in self.init_kwargs},
            "code_packages": list(self.code_packages),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MethodSpec":
        raw_kwargs = data.get("init_kwargs") or {}
        if not isinstance(raw_kwargs, dict):
            raise ValueError("MethodSpec.init_kwargs must be a mapping")
        return cls(
            name=str(data["name"]),
            module=str(data["module"]),
            cls=str(data["cls"]),
            init_kwargs=tuple(sorted(raw_kwargs.items())),
            code_packages=tuple(str(p) for p in (data.get("code_packages") or ("src.methods",))),
        )


class MethodProtocol(Protocol):
    """Minimal contract implemented by any self-contained solver or model."""

    def reset(self) -> None:
        """Clear any episode/task state before processing a new item."""

    def solve(self, item: dict[str, Any]) -> dict[str, Any]:
        """Run inference/solving on one item and return a JSON-serializable result."""
