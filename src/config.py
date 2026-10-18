"""Configuration loading, anchored to the repository root.

WHY THIS APPROACH:
    Paths used to be hardcoded absolute strings pointing at one developer's
    Desktop. That breaks for every other machine, breaks in CI, and broke
    locally as soon as the project folder was renamed.

    REPO_ROOT is derived from this file's own location, so the config is
    found no matter the working directory the caller runs from -- a notebook
    in notebooks/, a script at the root, or pytest in CI.
"""

from functools import lru_cache
from pathlib import Path

import yaml

# src/config.py -> src/ -> repository root
REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_CONFIG_PATH = REPO_ROOT / "config" / "config.yaml"


@lru_cache(maxsize=None)
def _load_cached(config_path: str) -> dict:
    with open(config_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def load_config(config_path=None) -> dict:
    """Return the parsed config file.

    Results are cached per path, so repeated calls in a notebook do not
    re-read the file. Callers get a fresh shallow copy to keep an accidental
    mutation from leaking into the cache.
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    if not path.is_file():
        raise FileNotFoundError(
            f"Config file not found at {path}. Expected it at "
            f"{DEFAULT_CONFIG_PATH.relative_to(REPO_ROOT)} relative to the repo root."
        )
    return dict(_load_cached(str(path.resolve())))


def get_mapping(name: str, config_path=None) -> dict:
    """Return one mapping block from the config, e.g. ``column_mapping``."""
    mapping = load_config(config_path).get(name)
    if mapping is None:
        raise KeyError(f"No '{name}' section in the config file.")
    return mapping


def resolve_path(key: str, config_path=None) -> Path:
    """Resolve a ``paths:`` entry into an absolute path under the repo root.

    Entries are written relative to notebooks/ (``../data/...``) for historical
    reasons, so the leading ``../`` is stripped before anchoring to the root.
    """
    raw = get_mapping("paths", config_path).get(key)
    if raw is None:
        raise KeyError(f"No path registered under '{key}'.")
    relative = str(raw).replace("\\", "/")
    while relative.startswith("../"):
        relative = relative[3:]
    return REPO_ROOT / relative
