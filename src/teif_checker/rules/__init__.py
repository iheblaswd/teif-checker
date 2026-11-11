"""Business rules.

Every module in this package that exposes ``RULES`` (code -> RuleInfo) and
``check(doc)`` is discovered automatically: adding a rule family is adding a
file.
"""

from __future__ import annotations

import importlib
import pkgutil
from types import ModuleType


def discover() -> list[ModuleType]:
    modules = []
    for found in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
        module = importlib.import_module(f"{__name__}.{found.name}")
        if hasattr(module, "RULES") and hasattr(module, "check"):
            modules.append(module)
    return modules
