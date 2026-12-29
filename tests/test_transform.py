"""Tests for the pipeline transformation steps."""

import pandas as pd
import pytest

from src.transform import (
    PRODUCT_CATEGORIES,
    categorize_product,
    process_month,
    rename_columns,
    replace_concrete_product,
    replace_plant_values,
)


class TestCategorizeProduct:
    """The categorisation rules are prefix-based and order-sensitive."""

    @pytest.mark.parametrize(
        "product, expected",
        [
            # Regulatory concrete: HA (reinforced) and HM (mass) prefixes.
            ("HA-25-B-20-XC1", "regulatory_concrete"),
            ("HM-20-B-20", "regulatory_concrete"),
            # Checked before the generic cement rule, which would otherwise
            # claim anything starting with H.
            ("HA-30-B-20-IV-QB", "regulatory_concrete"),
            ("CT-C12-F3", "regulatory_mortar"),
            ("anhydrite", "binder_based_material"),
            ("arid", "granular_material"),
            ("arid-20", "granular_material"),
            ("HF-3.5-F-20", "modified_mixes"),
            ("D-200-S-15", "cement_dosed_mixes"),
            ("MD-200", "cement_dosed_mixes"),
            # The H[^A-Z] rule: H followed by a non-letter is a dosed mix.
            ("H-200", "cement_dosed_mixes"),
            ("C40-50 XC4", "uncategorized"),
            ("", "uncategorized"),
        ],
    )
    def test_assigns_expected_category(self, product, expected):
        assert categorize_product(product) == expected

    def test_prefix_match_is_case_insensitive(self):
        assert categorize_product("ha-25-b-20") == categorize_product("HA-25-B-20")

    def test_unmapped_anhydrite_spelling_is_not_silently_categorised(self):
        """A value that skipped concrete_product_mapping must not pass as clean.

        ``anhydrite`` is matched case-sensitively because it only ever reaches
        this function already lowercased by the mapping. A raw ``ANHYDRITA``
        therefore falls through, which is the signal that the mapping was not
        applied -- not a bug.
        """
        assert categorize_product("ANHYDRITA") == "uncategorized"

    def test_every_result_is_a_known_category(self):
        samples = ["HA-25", "CT-1", "anhydrite", "arid", "HF-1", "D-1", "ZZZ"]
        assert {categorize_product(s) for s in samples} <= set(PRODUCT_CATEGORIES)


class TestRenameColumns:
    def test_maps_source_headers_to_output_schema(self):
        df = pd.DataFrame(columns=["CLIENTE", "PLANTA", "CANTIDAD", "FECHA"])
        renamed = rename_columns(df)
        assert "customer" in renamed.columns
        assert "plant" in renamed.columns
        assert "CLIENTE" not in renamed.columns

    def test_leaves_unmapped_columns_untouched(self):
        df = pd.DataFrame(columns=["CLIENTE", "SOMETHING_ELSE"])
        assert "SOMETHING_ELSE" in rename_columns(df).columns


class TestReplacePlantValues:
    def test_maps_codes_and_normalises_whitespace_and_case(self):
        df = pd.DataFrame({"plant": ["V", " o ", "S"]})
        series, unmapped = replace_plant_values(df)
        assert list(series) == ["P_A", "P_B1", "P_C1"]
        assert len(unmapped) == 0

    def test_reports_unknown_codes_instead_of_dropping_them(self):
        df = pd.DataFrame({"plant": ["V", "X"]})
        series, unmapped = replace_plant_values(df)
        assert list(unmapped) == ["X"]
        # Unknown codes survive as strings so the row is not lost.
        assert list(series) == ["P_A", "X"]


class TestReplaceConcreteProduct:
    def test_canonicalises_known_typos(self):
        df = pd.DataFrame({"concrete_product": ["ANHYDRITA", "MD200"]})
        series, _ = replace_concrete_product(df)
        assert list(series) == ["anhydrite", "MD-200"]

    def test_passes_through_values_absent_from_the_mapping(self):
        """The mapping lists misspellings only, not every valid product."""
        df = pd.DataFrame({"concrete_product": ["HA-25-B-20-XC1"]})
        series, unmapped = replace_concrete_product(df)
        assert list(series) == ["HA-25-B-20-XC1"]
        assert list(unmapped) == ["HA-25-B-20-XC1"]

    def test_year_specific_mapping_handles_the_2024_typos(self):
        """The 2024 workbook carried its own misspellings, e.g. AIRDO for ARIDO."""
        df = pd.DataFrame({"concrete_product": ["AIRDO 20", "ANHTDRITA"]})
        series, _ = replace_concrete_product(df, mapping_name="concrete_product_mapping_024")
        assert list(series) == ["arid-20", "anhydrite"]


class TestProcessMonth:
    @pytest.fixture
    def wide_month(self):
        """One month tab as the source workbook stores it: a column per day."""
        return pd.DataFrame(
            {
                "CLIENTE": ["ACME", "BETA", None],
                "OBRA": ["SITE_1", "SITE_2", None],
                "PLANTA": ["V", "O", None],
                "TIPO HORM.": ["HA-25", "CT-1", None],
                1: ["10,5", 0.0, 1.0],
                2: [0.0, "7", 2.0],
                "TOTAL": [10.5, 7.0, 3.0],
            }
        )

    def test_melts_wide_days_into_one_row_per_delivery(self, wide_month):
        result = process_month(wide_month, "ENERO", year=2024)
        # 2 clients x 2 days, minus the 2 zero-activity cells.
        assert len(result) == 2
        assert set(result.columns) == {"CLIENTE", "OBRA", "PLANTA", "TIPO HORM.", "CANTIDAD", "FECHA"}

    def test_converts_the_comma_decimal_separator(self, wide_month):
        result = process_month(wide_month, "ENERO", year=2024)
        assert result.loc[result["CLIENTE"] == "ACME", "CANTIDAD"].iloc[0] == 10.5

    def test_drops_rows_without_a_client(self, wide_month):
        result = process_month(wide_month, "ENERO", year=2024)
        assert result["CLIENTE"].notna().all()
        assert "ACME" in set(result["CLIENTE"])

    def test_drops_the_spreadsheet_total_column(self, wide_month):
        assert "TOTAL" not in process_month(wide_month, "ENERO", year=2024).columns

    def test_builds_a_date_from_the_day_column_and_month_name(self, wide_month):
        result = process_month(wide_month, "ENERO", year=2024)
        acme_date = result.loc[result["CLIENTE"] == "ACME", "FECHA"].iloc[0]
        assert (acme_date.year, acme_date.month, acme_date.day) == (2024, 1, 1)

    def test_month_name_is_case_insensitive(self, wide_month):
        lower = process_month(wide_month, "enero", year=2024)
        upper = process_month(wide_month, "ENERO", year=2024)
        assert list(lower["FECHA"]) == list(upper["FECHA"])

    def test_respects_the_year_argument(self, wide_month):
        result = process_month(wide_month, "ENERO", year=2025)
        assert all(d.year == 2025 for d in result["FECHA"])

    def test_does_not_mutate_the_caller_s_frame(self, wide_month):
        before = wide_month.copy()
        process_month(wide_month, "ENERO", year=2024)
        pd.testing.assert_frame_equal(wide_month, before)

    def test_rejects_an_unknown_month_name(self, wide_month):
        with pytest.raises(KeyError):
            process_month(wide_month, "NOT_A_MONTH", year=2024)
