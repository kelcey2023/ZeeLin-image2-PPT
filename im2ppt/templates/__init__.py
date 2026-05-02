"""Template registry. New templates self-register via decorator."""
from __future__ import annotations

from typing import Dict, Type

from im2ppt.templates._base import BaseTemplate

_REGISTRY: Dict[str, Type[BaseTemplate]] = {}


def register(name: str):
    def deco(cls: Type[BaseTemplate]) -> Type[BaseTemplate]:
        _REGISTRY[name] = cls
        cls.template_name = name
        return cls
    return deco


def get_template(name: str) -> Type[BaseTemplate]:
    if name not in _REGISTRY:
        # Lazy-import known templates so the registry populates
        from im2ppt.templates import deep_research_report  # noqa: F401
        from im2ppt.templates import tsinghua_academic  # noqa: F401
    if name not in _REGISTRY:
        available = list(_REGISTRY.keys())
        raise KeyError(f"Unknown template '{name}'. Available: {available}")
    return _REGISTRY[name]


def list_templates() -> list[str]:
    # Trigger lazy load
    from im2ppt.templates import deep_research_report  # noqa: F401
    from im2ppt.templates import tsinghua_academic  # noqa: F401
    return list(_REGISTRY.keys())


__all__ = ["register", "get_template", "list_templates", "BaseTemplate"]
