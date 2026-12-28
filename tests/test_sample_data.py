"""Tests for the published sample dataset.

These run against the anonymised export that ships with the repository, which
is what makes the suite reproducible for anyone who clones it: no raw
workbooks, no credentials, no database.

Two jobs:
  1. Guard the privacy promise -- nothing identifiable may reach a tracked file.
  2. Guard that the committed data and the code still agree, so a change to the
     categorisation rules cannot silently diverge from the published output.
"""

import re

import pandas as pd
import pytest

from src.config import REPO_ROOT
from src.transform import PRODUCT_CATEGORIES, categorize_product

SAMPLE_CSV = REPO_ROOT / "data" / "export" / "years" / "df_cu_ws_years_anony.csv"
PRODUCTS_CSV = REPO_ROOT / "data" / "export" / "years" / "products_years.csv"

EXPECTED_COLUMNS = [
    "customer",
    "worksite",
    "plant",
    "product",
    "product_category",
    "volume",
    "billing_company",
    "date",
]

# Anonymised identifiers are uppercase tokens joined by underscores. Any
# lowercase letter, accent, space or punctuation suggests a real name.
ANONYMISED_TOKEN = re.compile(r"^[A-Z0-9_]+$")


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(SAMPLE_CSV)


"""The published sample must stay tracked, or the suite tests nothing."""
class TestSampleDataIsPresent:
    def test_the_sample_file_is_tracked_in_the_repository(self):
        """If this fails, .gitignore excluded the data the suite depends on."""
        assert SAMPLE_CSV.is_file(), f"Missing sample data at {SAMPLE_CSV}"

    def test_the_dataset_is_not_empty(self, df):
        assert len(df) > 0

  
    """The export keeps its documented shape: columns, types and ranges."""
class TestSchema:
    def test_columns_match_the_documented_output_schema(self, df):
        assert list(df.columns) == EXPECTED_COLUMNS

    def test_no_missing_values(self, df):
        assert df.isna().sum().sum() == 0

    def test_volume_is_numeric_and_positive(self, df):
        assert pd.api.types.is_numeric_dtype(df["volume"])
        assert (df["volume"] > 0).all(), "A delivery with zero or negative volume"

    def test_dates_parse_and_fall_in_the_covered_period(self, df):
        dates = pd.to_datetime(df["date"], format="%Y-%m-%d")
        assert dates.min().year == 2024
        assert dates.max().year == 2025

    def test_there_are_no_duplicate_rows(self, df):
        assert df.duplicated().sum() == 0


"""Identifiers must match the anonymised token form, not a blocklist."""
class TestPrivacy:
    @pytest.mark.parametrize("column", ["customer", "worksite"])
    def test_identifiers_are_anonymised(self, df, column):
        offenders = df.loc[~df[column].astype(str).str.match(ANONYMISED_TOKEN), column].unique()
        assert len(offenders) == 0, f"Non-anonymised {column} values: {offenders[:5]}"

    def test_plant_column_holds_only_anonymised_codes(self, df):
        assert set(df["plant"]) <= {"P_A", "P_B1", "P_C1"}

    def test_billing_company_is_a_single_letter_code(self, df):
        assert all(len(str(v)) == 1 for v in df["billing_company"].unique())


"""The committed export must be reproducible from the current rules."""
class TestConsistencyWithTheCode:
    def test_every_category_is_one_the_code_can_produce(self, df):
        assert set(df["product_category"]) <= set(PRODUCT_CATEGORIES)

    def test_categories_in_the_data_match_what_the_code_assigns(self, df):
        """End-to-end check: the committed output is reproducible from the code.

        Catches both a stale export and a change to the categorisation rules
        that was never applied to the published data.
        """
        recomputed = df["product"].map(categorize_product)
        mismatches = df.loc[recomputed != df["product_category"], ["product", "product_category"]]
        assert mismatches.empty, (
            f"{len(mismatches)} row(s) disagree with categorize_product, e.g.\n"
            f"{mismatches.drop_duplicates().head()}"
        )

    def test_the_uncategorized_bucket_holds_only_the_known_exceptions(self, df):
        """Pins the three products the rules deliberately do not cover.

        The two gunite mixes use the European strength-class notation
        (``C40-50``) instead of the Spanish ``HA``/``HM`` prefixes the rules
        key on, and ``no_registered`` is the placeholder for a delivery whose
        product was missing from the source workbook. Three rows out of ~9,000.

        Written as an equality rather than a count so a *new* uncategorised
        product shows up as a failure instead of hiding in a tolerance.
        """
        leftovers = set(df.loc[df["product_category"] == "uncategorized", "product"])
        assert leftovers == {"C40-50 XC4", "C45-55 XC4", "no_registered"}

    def test_uncategorized_stays_a_negligible_share_of_the_data(self, df):
        share = (df["product_category"] == "uncategorized").mean()
        assert share < 0.01, f"{share:.1%} of rows are uncategorised"

    def test_the_two_exports_are_the_same_dataset(self, df):
        """products_years.csv and the anonymised export are kept identical.

        They are byte-for-byte duplicates today. If they ever diverge, the
        README and the path config need to say which one is canonical.
        """
        pd.testing.assert_frame_equal(df, pd.read_csv(PRODUCTS_CSV))
