"""Adapter translating BaselineConfig into an EvalArmConfig."""

from __future__ import annotations

from dataclasses import dataclass

from src.core.adapter import ConfigAdapter
from src.core.method import MethodSpec
from src.core.types import EvalArmConfig
from src.methods.baseline.solver import BaselineConfig


@dataclass(frozen=True)
class BaselineEvalInput:
    """Input bundle pairing an arm label with a concrete BaselineConfig."""

    name: str = "baseline_default"
    config: BaselineConfig = BaselineConfig()


class BaselineEvalAdapter(ConfigAdapter[BaselineEvalInput, EvalArmConfig]):
    """Translates ``BaselineEvalInput`` into a framework-agnostic ``EvalArmConfig``."""

    def translate(self, cfg: BaselineEvalInput) -> EvalArmConfig:
        spec = MethodSpec(
            name=cfg.name,
            module="src.methods.baseline.solver",
            cls="BaselineSolver",
            init_kwargs=(
                ("bias", cfg.config.bias),
                ("scale", cfg.config.scale),
            ),
            code_packages=("src.methods",),
        )
        return EvalArmConfig(name=cfg.name, method=spec)
