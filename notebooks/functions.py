"""Backwards-compatible wrappers for the notebooks.

The pipeline logic now lives in :mod:`src.transform` so it can be imported and
tested. This module stays so the existing notebooks keep running unchanged: it
re-exports the functions and restores the notebook-friendly behaviour of
printing unmapped values and returning only the Series.

New code should import from ``src.transform`` directly.
"""

import sys
from pathlib import Path

# Put the repository root on sys.path before importing from src/.
#
# WHY THIS IS HERE AND NOT IN THE NOTEBOOKS:
#   Jupyter sets the working directory to the notebook's own folder, so
#   `import src.config` fails from notebooks/ unless the root is added first.
#   Some notebooks did that themselves with sys.path.append("..") and some
#   never did, which is why only a couple of them ever ran. Doing it here
#   means every notebook that imports this module gets it for free, with no
#   per-notebook boilerplate and nothing to keep in sync.
_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from IPython.display import display  # noqa: E402

from src.config import get_mapping, load_config  # noqa: E402
from src.transform import (
    categorize_product,
    process_month,
    rename_columns,
)
from src.transform import replace_concrete_product as _replace_concrete_product
from src.transform import replace_plant_values as _replace_plant_values

__all__ = [
    "categorize_product",
    "load_config",
    "process_month",
    "rename_columns",
    "replace_concrete_product",
    "replace_plant_values",
    "sanity_check_monthly",
]


def replace_plant_values(df, config_path=None):
    """As :func:`src.transform.replace_plant_values`, but prints and returns only the Series."""
    series, unmapped = _replace_plant_values(df, config_path)
    if len(unmapped) > 0:
        # Plain ASCII: the Windows console uses cp1252, where printing an
        # emoji raises UnicodeEncodeError outside a notebook.
        print(f"WARNING: {len(unmapped)} unexpected value(s) in 'plant' column after normalization:")
        print(unmapped)
    return series


def replace_concrete_product(df, mapping_name="concrete_product_mapping", config_path=None):
    """As :func:`src.transform.replace_concrete_product`, but prints and returns only the Series."""
    series, unmapped = _replace_concrete_product(df, mapping_name, config_path)
    if len(unmapped) > 0:
        print(f"INFO: {len(unmapped)} value(s) not in mapping (will remain unchanged)")
    return series


def sanity_check_monthly(df, name):
    """Print the usual shape/nulls/head/tail/sample block for one month tab."""
    print(f"=== {name} ===")
    print(f"Shape: {df.shape}")
    print(f"\nNull values:\n{df.isnull().sum()}")
    print("\nInfo:")
    df.info()
    print("\nHead:")
    display(df.head(4))
    print("\nTail:")
    display(df.tail(4))
    print("\nSample:")
    display(df.sample(4))
    print("\n" + "=" * 50 + "\n")
