"""Minimal self-contained baseline solver with zero imports outside stdlib."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BaselineConfig:
    """Immutable hyperparameters for the linear baseline solver."""

    scale: float = 1.0
    bias: float = 0.0


class BaselineSolver:
    """Deterministic linear predictor implementing ``solve`` and ``reset``."""

    def __init__(self, scale: float = 1.0, bias: float = 0.0) -> None:
        self.cfg = BaselineConfig(scale=float(scale), bias=float(bias))
        self._steps = 0

    def reset(self) -> None:
        self._steps = 0

    def solve(self, item: dict[str, Any]) -> dict[str, Any]:
        x = float(item["x"])
        target = float(item["target"])
        pred = self.cfg.scale * x + self.cfg.bias
        abs_err = abs(pred - target)
        self._steps += 1
        return {
            "task_id": str(item["id"]),
            "prediction": round(pred, 6),
            "target": target,
            "score": round(abs_err, 6),
        }
