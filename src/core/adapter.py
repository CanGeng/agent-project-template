"""Generic config-translation adapter base class (stdlib only)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

InCfg = TypeVar("InCfg")
OutCfg = TypeVar("OutCfg")


class ConfigAdapter(ABC, Generic[InCfg, OutCfg]):
    """Translates a component-specific input config into a framework output config.

    Concrete subclasses live in ``src/adapters/`` so neither methods nor
    engines/runtimes need to import one another.
    """

    @abstractmethod
    def translate(self, cfg: InCfg) -> OutCfg:
        """Convert ``cfg`` into the target framework configuration."""

    def __call__(self, cfg: InCfg) -> OutCfg:
        return self.translate(cfg)
