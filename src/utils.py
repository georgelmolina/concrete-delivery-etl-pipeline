# src/utils.py
# ---------------------------------------------------------------------------
# Shared lookup data used across notebooks and scripts.
#
# WHY THIS APPROACH:
#   month_map lives in config.yaml rather than in a notebook cell, so it has a
#   single source of truth, is shared without duplication, and is importable by
#   tests -- a notebook cell is none of those things.
#
#   It is exposed through a module-level __getattr__ (PEP 562) rather than read
#   at import time. The previous version opened a hardcoded absolute path while
#   the module was being imported, so `import src.utils` raised before any
#   caller could react. Now the config is only read when month_map is actually
#   touched, which also keeps `import src` free of filesystem access.
# ---------------------------------------------------------------------------

from src.config import get_mapping

__all__ = ["month_map"]


def __getattr__(name):
    if name == "month_map":
        return get_mapping("month_mapping")
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
