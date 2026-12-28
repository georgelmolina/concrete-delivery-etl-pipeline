"""Tests for configuration loading and the integrity of config.yaml."""

import re

import pytest

from src.config import (
    DEFAULT_CONFIG_PATH,
    REPO_ROOT,
    get_mapping,
    load_config,
    resolve_path,
)

# Matches a Windows drive letter (C:\...) or a POSIX absolute path.
ABSOLUTE_PATH = re.compile(r"^(?:[A-Za-z]:[\\/]|/)")

REQUIRED_SECTIONS = [
    "paths",
    "month_mapping",
    "column_mapping",
    "plant_mapping",
    "concrete_product_mapping",
]


"""Config loads from any working directory and fails loudly, never silently."""
class TestConfigResolution:
    def test_repo_root_is_the_directory_holding_the_config(self):
        assert (REPO_ROOT / "config" / "config.yaml").is_file()

    def test_config_is_found_regardless_of_the_working_directory(self, tmp_path, monkeypatch):
        """The bug this guards: config loading used to depend on the cwd.

        Notebooks run from notebooks/, scripts from the root, pytest from
        wherever CI puts it. All three must resolve the same file.
        """
        monkeypatch.chdir(tmp_path)
        assert load_config()["month_mapping"]["ENERO"] == 1

    def test_missing_config_raises_a_message_that_names_the_expected_location(self, tmp_path):
        with pytest.raises(FileNotFoundError, match="config"):
            load_config(tmp_path / "nope.yaml")

    def test_resolve_path_anchors_notebook_relative_entries_to_the_repo_root(self):
        resolved = resolve_path("products_years_csv_path")
        assert resolved.is_absolute()
        assert resolved == REPO_ROOT / "data" / "export" / "years" / "products_years.csv"

    def test_unknown_keys_raise_rather_than_returning_none(self):
        with pytest.raises(KeyError):
            resolve_path("not_a_real_path_key")
        with pytest.raises(KeyError):
            get_mapping("not_a_real_section")

    def test_a_mutated_result_does_not_leak_into_the_cache(self):
        load_config()["month_mapping"] = "corrupted"
        assert load_config()["month_mapping"]["ENERO"] == 1

"""config.yaml holds every required section and no machine-specific path."""
class TestConfigContents:
    @pytest.mark.parametrize("section", REQUIRED_SECTIONS)
    def test_required_section_is_present_and_non_empty(self, section):
        assert get_mapping(section)

    def test_month_mapping_covers_all_twelve_months(self):
        month_map = get_mapping("month_mapping")
        assert len(month_map) == 12
        assert sorted(month_map.values()) == list(range(1, 13))

    def test_month_mapping_keys_are_uppercase(self):
        """process_month uppercases the month name before the lookup."""
        assert all(k == k.upper() for k in get_mapping("month_mapping"))

    def test_plant_mapping_targets_are_anonymised_codes(self):
        """Plant names must never reach the published output."""
        assert all(
            re.fullmatch(r"P_[A-Z]\d?", target)
            for target in get_mapping("plant_mapping").values()
        )

    def test_column_mapping_produces_the_documented_output_schema(self):
        targets = set(get_mapping("column_mapping").values())
        assert {"customer", "plant", "volume", "date"} <= targets

    def test_no_section_contains_an_absolute_path(self):
        """Regression guard for the bug that broke the project.

        Paths used to be hardcoded to one machine's Desktop, so every import
        failed on any other checkout -- and locally too, once the folder was
        renamed. Every path must stay relative.
        """
        offenders = [
            f"{key}: {value}"
            for key, value in get_mapping("paths").items()
            if ABSOLUTE_PATH.match(str(value))
        ]
        assert not offenders, f"Absolute paths in config.yaml: {offenders}"

    def test_the_config_file_itself_holds_no_hardcoded_user_directory(self):
        text = DEFAULT_CONFIG_PATH.read_text(encoding="utf-8")
        assert "Users" not in text, "config.yaml references a user home directory"
