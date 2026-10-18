"""Transformation steps of the products pipeline.

Moved verbatim out of ``notebooks/functions.py`` so the logic is importable
and testable. Behaviour is unchanged; the differences are that paths now come
from :mod:`src.config` instead of being hardcoded, that nothing prints to
stdout (callers get the unmapped values back and decide what to do with them),
and that the input frame is never mutated.
"""

import re

import pandas as pd

from src.config import get_mapping

PRODUCT_CATEGORIES = (
    "regulatory_concrete",
    "regulatory_mortar",
    "binder_based_material",
    "granular_material",
    "modified_mixes",
    "cement_dosed_mixes",
    "uncategorized",
)

MELT_ID_COLUMNS = ["CLIENTE", "OBRA", "PLANTA", "TIPO HORM."]


def categorize_product(val: str) -> str:
    """Bucket a product code into one of :data:`PRODUCT_CATEGORIES`.

    Order matters: the regulatory prefixes are checked before the generic
    ``cement_dosed_mixes`` rule, which would otherwise swallow codes like
    ``HA-25-B-20``.

    The ``anhydrite`` and ``arid`` branches compare the raw value rather than
    the uppercased one on purpose: those two names only ever reach this
    function already lowercased by ``concrete_product_mapping``, so matching
    them case-sensitively keeps a raw ``ANHYDRITA`` that skipped the mapping
    from being silently categorised.
    """
    val_upper = val.upper()

    if val_upper.startswith(("HA", "HM")):
        return "regulatory_concrete"
    elif val_upper.startswith("CT"):
        return "regulatory_mortar"
    elif val == "anhydrite":
        return "binder_based_material"
    elif val.startswith("arid"):
        return "granular_material"
    elif val_upper.startswith("HF"):
        return "modified_mixes"
    elif val_upper.startswith(("D", "MD")) or re.match(r"^H[^A-Z]", val_upper):
        return "cement_dosed_mixes"
    else:
        return "uncategorized"


def rename_columns(df, config_path=None):
    """Rename the Spanish source headers to the English output schema."""
    return df.rename(columns=get_mapping("column_mapping", config_path))


def replace_plant_values(df, config_path=None):
    """Normalise the ``plant`` column and map the plant codes.

    Returns ``(series, unmapped)``: the mapped column, plus the normalised
    values that had no entry in ``plant_mapping``. A non-empty ``unmapped``
    means the source file carried a plant code the config does not know about.
    """
    mapping = get_mapping("plant_mapping", config_path)

    def normalize(val):
        if isinstance(val, str):
            return val.strip().upper()
        return val

    normalized_plant = df["plant"].apply(normalize)
    unmapped = normalized_plant[~normalized_plant.isin(mapping.keys())].unique()

    return normalized_plant.apply(lambda val: mapping.get(val, str(val))), unmapped


def replace_concrete_product(df, mapping_name="concrete_product_mapping", config_path=None):
    """Canonicalise typos and variants in ``concrete_product``.

    Values missing from the mapping are passed through unchanged -- the mapping
    only lists the known misspellings, not every valid product. Returns
    ``(series, unmapped)``; ``unmapped`` is informational, not an error.

    ``mapping_name`` selects the year-specific block, since the 2024 source
    file carried its own set of typos (``concrete_product_mapping_024``).
    """
    mapping = get_mapping(mapping_name, config_path)
    unmapped = df["concrete_product"][~df["concrete_product"].isin(mapping.keys())].unique()

    return df["concrete_product"].apply(lambda val: mapping.get(val, val)), unmapped


def process_month(df_month, month_name, year=2024, config_path=None):
    """Reshape one month tab from wide (a column per day) to long (one row per delivery).

    The source workbook has a tab per month with columns 1..31. This drops the
    client-less filler rows, fixes the comma decimal separator, melts the day
    columns into rows, discards days with no activity, and rebuilds a real date.
    """
    month_map = get_mapping("month_mapping", config_path)

    # dropna returns a new frame, but copy() makes the later assignments
    # unambiguously local and keeps pandas from warning about chained writes.
    df_month = df_month.dropna(subset=["CLIENTE"]).copy()

    day_cols = [col for col in df_month.columns if str(col).isdigit()]

    # The source uses the Spanish comma decimal separator.
    df_month[day_cols] = df_month[day_cols].apply(
        lambda col: col.map(lambda x: str(x).replace(",", ".") if isinstance(x, str) else x)
    )
    df_month[day_cols] = df_month[day_cols].apply(pd.to_numeric, errors="coerce")
    df_month[day_cols] = df_month[day_cols].fillna(0.0)

    # TOTAL is a spreadsheet formula, recomputable downstream.
    if "TOTAL" in df_month.columns:
        df_month = df_month.drop(columns=["TOTAL"])

    df_melted = df_month.melt(
        id_vars=MELT_ID_COLUMNS,
        value_vars=day_cols,
        var_name="DIA",
        value_name="CANTIDAD",
    )

    df_melted = df_melted[df_melted["CANTIDAD"] != 0.0]

    # Built from the parts rather than parsed from a string: Excel otherwise
    # renders a spurious time component on the FECHA column.
    df_melted["FECHA"] = pd.to_datetime(
        {
            "year": year,
            "month": month_map[month_name.upper()],
            "day": df_melted["DIA"].astype(int),
        }
    ).dt.date

    return df_melted.drop(columns=["DIA"])
