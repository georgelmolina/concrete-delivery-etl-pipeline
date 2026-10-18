<h1 align="center">🧱 Concrete Delivery ETL Pipeline</h1>

<p align="center">
  <b>Two wide-format Excel workbooks in, one anonymised delivery dataset out.</b><br>
  A notebook-based ETL pipeline for concrete delivery records from three plants (2024-2025).
</p>

<p align="center">
  <a href="https://github.com/georgelmolina/concrete-delivery-etl-pipeline/actions/workflows/ci.yml">
    <img alt="CI" src="https://github.com/georgelmolina/concrete-delivery-etl-pipeline/actions/workflows/ci.yml/badge.svg">
  </a>
  <img alt="Tests" src="https://img.shields.io/badge/tests-65%20passing-success">
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="pandas" src="https://img.shields.io/badge/pandas-3.0-150458?logo=pandas&logoColor=white">
  <img alt="NumPy" src="https://img.shields.io/badge/NumPy-2.4-013243?logo=numpy&logoColor=white">
  <img alt="PyYAML" src="https://img.shields.io/badge/PyYAML-config--driven-CB171E">
  <img alt="Excel" src="https://img.shields.io/badge/Excel-data%20source-217346">
  <img alt="VS Code" src="https://img.shields.io/badge/VS%20Code-editor-007ACC">
</p>

<p align="center">
  <a href="#-overview">Overview</a> ·
  <a href="#-pipeline">Pipeline</a> ·
  <a href="#-results">Results</a> ·
  <a href="#-output-schema">Output Schema</a> ·
  <a href="#-key-decisions">Key Decisions</a> ·
  <a href="#-setup--run">Setup & Run</a> ·
  <a href="#-next-steps--limitations">Next Steps & Limitations</a> ·
  <a href="#-repo-contents">Repo Contents</a>
</p>

---

## 📌 Overview

Each year of deliveries arrives as one `.xls` workbook with **one sheet per month**, written to be read by a person rather than by a machine:

- **wide layout** — four identity columns (customer, worksite, plant, product) followed by one column per calendar day, plus a `TOTAL` column;
- volumes stored as **text with comma decimals**, and blank cells meaning "no delivery that day";
- **no date column at all** — the date exists only as the sheet name (`ENERO`) plus the day column header;
- plants written as single letters (`V`, `O`, `S`);
- customer and worksite names typed by hand, so the same company appears under several spellings (**1,281 raw customer spellings** across the two years);
- product codes with misspellings, comma decimals, missing parameters and redundant suffixes;
- real customer and worksite names, so nothing can be shared as-is.

This project reshapes both workbooks from wide to long with **one shared function**, standardises the text columns against **mappings held in `config.yaml`**, reconciles the hand-typed names, merges the two years, and **anonymises** customers and worksites deterministically to produce one table that can be shared or loaded into a BI tool.

**Stack:** Python 3.11+, pandas, NumPy, openpyxl, xlrd, PyYAML, Jupyter.

## 🔄 Pipeline

```mermaid
flowchart LR
    R1["📄 ...HORMIGON-24.xls<br/>12 monthly sheets"] --> B["🔄 process_month()<br/>notebooks/functions.py"]
    R2["📄 ...HORMIGON-25.xls<br/>12 monthly sheets"] --> B
    CFG["⚙️ config/config.yaml<br/>months · columns · plants · products"] --> B
    B --> Y24["🧹 2024 branch<br/>11 → 14"]
    B --> Y25["🧹 2025 branch<br/>01 → 05"]
    CFG --> Y24
    CFG --> Y25
    Y24 --> M["🔗 21_merging_years<br/>+ billing_company"]
    Y25 --> M
    M --> A["🎭 22 / 23<br/>anonymise customers & worksites"]
    A --> OUT["✅ products_years.csv<br/>9,012 x 8"]
```

`process_month()` applies the same steps to every monthly sheet of every year:

1. drops rows with no customer (spacer and subtotal rows);
2. converts the day columns to numeric — comma to dot, blanks to `0.0` — and drops the `TOTAL` column;
3. **melts** the day columns into one row per delivery, then drops the zero-volume rows that the wide layout forced into existence;
4. builds a real `date` from the sheet's month name (via `month_mapping`) and the day column header.

Each year then continues in its own branch for the steps specific to that workbook: column renaming, product-code correction, categorisation, and the customer and worksite reconciliation.

## 📊 Results

| Metric | Value |
|:--|:--|
| **Input** | 2 raw `.xls` workbooks, 12 monthly sheets each (2024, 2025) |
| **Output** | 9,012 rows x 8 columns |
| **Period** | 2024-01-02 to 2025-12-30 (4,423 rows in 2024 · 4,589 in 2025) |
| **Rows per plant** | P_A 7,847 · P_B1 1,130 · P_C1 35 |
| **Customers** | 1,281 raw spellings → 1,048 after per-year cleanup → **815 distinct across both years** → 762 anonymous names |
| **Worksites** | 1,303 raw spellings → 1,087 after per-year cleanup → **877 distinct across both years** → 846 anonymous names |
| **Products** | 111 standard codes grouped into 7 categories, via 42 correction rules in `config.yaml` |
| **Quantity** | 154,731 m³ of poured mixes · 292 t of aggregates (mixed units — see [Known limitations](#-next-steps--limitations)) |

> [!NOTE]
> Checks on the exported dataset: **no nulls** in any of the 8 columns, **no fully duplicated rows**, and **no anonymous name equal to a real one** in either dictionary. The published `data/export/years/products_years.csv` is identical to the pipeline's final output `df_cu_ws_years_anony.csv`.

## 🧾 Output Schema

One row per delivery (customer × worksite × plant × product × day).

| Column | Type | Description |
|:--|:--|:--|
| `customer` | string | Anonymised customer name, underscore-separated |
| `worksite` | string | Anonymised construction site name, underscore-separated |
| `plant` | string | Producing plant: `P_A`, `P_B1`, `P_C1` |
| `product` | string | Standardised product code (e.g. `HA-25-B-20-XC1`) |
| `product_category` | string | `regulatory_concrete`, `regulatory_mortar`, `cement_dosed_mixes`, `granular_material`, `binder_based_material`, `modified_mixes`, `uncategorized` |
| `volume` | float64 | Delivered quantity, **in the unit of the product**: m³ for the poured mixes (concrete, mortar, cement-dosed, modified, anhydrite), tonnes for the aggregate rows (`arid*`) |
| `billing_company` | string | Billing entity (`H`, `S`), derived from `product` and `plant` |
| `date` | date | Delivery date (`YYYY-MM-DD`) |

## 🧠 Key Decisions

| Decision | Why / how |
|:--|:--|
| **Wide to long at the first stage** | The day columns are melted in step 1, so every later step works on one grain: one row per delivery. Zero-volume rows are dropped at the melt, not later, which keeps the intermediate files small. |
| **One shared reshaping function** | `process_month()` lives in `notebooks/functions.py` and is imported by both year branches, so a rule about the raw layout is fixed in one place. |
| **Mappings outside the code** | Month names, column names, plant codes and product corrections all live in `config/config.yaml` (37 paths, 12 months, 6 columns, 3 plants, 42 product rules). Corrections stay auditable and no literal is buried in a notebook cell. |
| **Normalise before mapping** | Strings are stripped and uppercased *before* any dictionary lookup, so a trailing space cannot cause a silent miss. Values matching no key are printed as a warning instead of being dropped. |
| **One product map per year** | 2024 and 2025 carried different typos, so each year keeps its own mapping (`concrete_product_mapping`, `concrete_product_mapping_024`) rather than one merged map where it is unclear which year a rule was written for. |
| **Categories from code prefixes** | `categorize_product()` reads the code prefix (`HA`/`HM`, `CT`, `HF`, `D`/`MD`, `arid`, `anhydrite`). Anything unrecognised becomes `uncategorized`, so a new code surfaces instead of being silently bucketed. |
| **Names reconciled by hand** | Unique customer and worksite names are exported to Excel, corrected manually, then mapped back to the full dataset. No fuzzy match is safe on legal entity names — merging two companies that only look alike is an invoicing error — so the matching rules are documented in `docs/Considerations.md` and applied by review. |
| **Deterministic anonymisation** | Built from the *sorted* unique list, word by word, against a per-letter lookup of Latin/Italian names and monuments. Each real word always maps to the same token, the word count and each initial letter are preserved, `DE`/`Y`/`E` are kept in place, and a guard prevents an anonymous name from matching a real one. The same input always produces the same output. |
| **Dictionaries kept out of the export** | The real-to-anonymous lookups stay in `data/export/years/*_dictionary.csv`, outside the shared table, so the published dataset cannot be reversed. |
| **`billing_company` derived, not typed** | The billing entity follows from the product and the plant that dispatched it, so the column is computed once at the merge step instead of being entered by hand. The rule lives in one cell and is applied identically to both years. |

## 🚀 Setup & Run

### Run the tests from a fresh clone

The test suite runs against the anonymised dataset committed to this repo, so it needs no raw workbooks, no database and no credentials — clone and run:

```bash
git clone https://github.com/georgelmolina/concrete-delivery-etl-pipeline.git
cd concrete-delivery-etl-pipeline
pip install -r requirements-ci.txt
pytest
```

```text
65 passed
```

`requirements-ci.txt` is the four packages the library code and tests actually need. `requirements.txt` is the full development environment, Jupyter included, and is what you want to run the notebooks.

### Run the full pipeline

This part needs the two source workbooks in `data/raw/`, which are not published.

```bash
conda create -n products_env python=3.11
conda activate products_env
pip install -r requirements.txt
jupyter notebook
```

Run the notebooks in numerical order. The two year branches are independent and can be run in either order; the merge needs both.

```text
2025 branch:   01 → 02 → 03 → 04 → 05 ┐
                                      ├→ 21 (merge) → 22 (anon. customers) → 23 (anon. worksites)
2024 branch:   11 → 12 → 13 → 14 ─────┘
```

| Notebook | Reads from | Writes to |
|:--|:--|:--|
| `01` – `05` | `data/raw/m_RIESGO HORMIGON-25.xls` | `data/processed/2025/` → `data/export/2025/` |
| `11` – `14` | `data/raw/m_RIESGO HORMIGON-24.xls` | `data/processed/2024/` → `data/export/2024/` |
| `21` | `data/export/2024/`, `data/export/2025/` | `data/export/years/df_years_merged.csv` |
| `22` | `df_years_merged.csv` | `cu_dictionary.csv`, `df_cu_years_anony.csv` |
| `23` | `df_cu_years_anony.csv` | `ws_dictionary.csv`, `df_cu_ws_years_anony.csv` |

> [!IMPORTANT]
> The raw workbooks, the intermediate files and the two name dictionaries are **not published** — they contain real customer and worksite names. The shareable artefacts are the anonymised `data/export/years/products_years.csv`, its identical twin `df_cu_ws_years_anony.csv`, and `data/processed/2024/distinct_products_024.csv`.
>
> `config/config.yaml` **is** published: it holds only path templates and the four lookup mappings (months, columns, plant codes, product corrections), with no credentials and no real names. Publishing it is what lets the pipeline code run from a clone.
>
> A [`privacy-guard` CI job](.github/workflows/ci.yml) enforces this: the build fails if any data file outside that allow-list, any spreadsheet, any notebook, or any hardcoded home-directory path is ever committed.

## 🚧 Next Steps & Limitations

**Known limitations**

- **One absolute path is still live in the notebooks.** `src/`, `config/config.yaml` and `notebooks/functions.py` now resolve everything from the repository root, and `functions.py` puts that root on `sys.path` itself, so every notebook can import the shared code regardless of the working directory Jupyter starts in. What remains is a single `to_excel()` call in `21_merging_years.ipynb` writing to a directory that no longer exists. Four other notebooks reference the same old path, but only inside commented-out lines.
- **Anonymisation is not one-to-one at full-name level.** Because the mapping works word by word, 815 real customers collapse into 762 anonymous names (37 shared tokens) and 877 worksites into 846 (28 shared). Volume totals are unaffected; per-customer distinct counts on the anonymised table are not reliable.
- **`volume` mixes units and the source never states them.** Concrete and the other poured mixes are m³, the 37 aggregate rows are tonnes, so a plain `SUM(volume)` over the whole table adds quantities that are not comparable. The unit is not a column in the raw workbook — it is known from the product family — which is why the figure above is split rather than totalled.
- **Test coverage stops at the transformation layer.** 65 tests cover `process_month()`, `categorize_product()`, the mappings, the config resolution and the published dataset's schema, privacy and internal consistency. The merge and the anonymisation steps still live in notebooks and are checked only by `sanity_check_monthly()` printing shape, nulls and samples.
- **The two year branches are not symmetric.** The 2025 branch has a dedicated cleaning notebook (`03_data_cleaning`); the 2024 branch does the equivalent work inline across `11`–`14`.
- **The merge and the anonymisation still live in notebooks.** The reshaping, renaming, product correction and categorisation steps now sit in `src/transform.py`; `src/connection.py` is still an empty placeholder for a future database source.
- Two notebook names need fixing before publication: `12_rename_columns_and products.ipynb` contains a space, and `22_anomyzing_cu` / `23_anomyzing_ws` are misspelled.

**Next steps**

- [x] Resolve paths from the project root instead of hardcoding them, so the code runs on any machine.
- [x] Publish `config/config.yaml` — it holds no credentials and no real names, and the pipeline cannot run without it.
- [x] Fix the `.gitignore` re-include rule, which whitelisted a `df_cuws_years_anony.xlsx` that does not exist.
- [x] Add tests for `process_month()` and `categorize_product()` (column contract, comma decimals, date construction, unknown prefix → `uncategorized`).
- [x] Run the tests in CI on every push, across Python 3.11–3.13.
- [ ] Clear the notebook outputs with `nbstripout` and publish the notebooks, so the exploratory work can be read (they are gitignored in full today, because saved outputs render real names).
- [ ] Replace the live `to_excel()` absolute path in `21_merging_years.ipynb` with `src.config.resolve_path()`, and clear the four commented-out ones.
- [ ] Add an explicit `unit` column derived from `product_category`, so the mixed units are visible to anything consuming the dataset instead of implied.
- [ ] Make the anonymisation injective, or document it as aggregate-only.
- [ ] Move the remaining merge and anonymisation logic from the notebooks into `src/`, and test it.

## 📁 Repo Contents

```text
concrete-delivery-etl-pipeline/
├── .github/
│   ├── workflows/ci.yml            # tests on Python 3.11–3.13 + the privacy-guard job
│   └── copilot-instructions.md     # working agreement for AI assistance on this repo
├── .claude/skills/portfolio-audit/
│   └── SKILL.md                    # the audit checklist used to prepare this repo
├── config/
│   └── config.yaml                 # months, columns, plants, product corrections, I/O paths
├── data/
│   ├── raw/                        # the two source .xls workbooks — never modified
│   ├── processed/                  # intermediates, one folder per stage (2024/, 2025/, years/)
│   └── export/
│       ├── 2024/ 2025/             # per-year cleaned outputs
│       └── years/                  # merged + anonymised dataset, and the two name dictionaries
├── docs/
│   ├── Anonymize Prompt.md         # specification of the anonymisation rules
│   ├── Considerations.md           # text-standardisation and product-code normalisation rules
│   └── Discoveries.md              # unique-value counts before/after each cleanup, and data findings
├── notebooks/
│   ├── functions.py                # thin wrapper over src/ that keeps the notebooks' print behaviour
│   ├── 01_table_transform.ipynb              # 2025: load monthly sheets, numeric cleanup, wide → long
│   ├── 02_structure_transform.ipynb          # 2025: rename columns, plant codes, product fixes, categories
│   ├── 03_data_cleaning.ipynb                # 2025: second quality pass on remaining variants
│   ├── 04_fixing_customers.ipynb             # 2025: reconcile 583 → 472 customer names
│   ├── 05_fixing_worksites.ipynb             # 2025: reconcile 631 → 519 worksite names
│   ├── 11_df_transform.ipynb                 # 2024: same reshape via the shared function
│   ├── 12_rename_columns_and products.ipynb  # 2024: columns, plants, 2024 product map, categories
│   ├── 13_fixing_customers.ipynb             # 2024: reconcile 698 → 576 customer names
│   ├── 14_fixing_worksites_summary.ipynb     # 2024: reconcile 672 → 568 worksite names
│   ├── 21_merging_years.ipynb                # align schemas, concatenate, cross-year names, billing_company
│   ├── 22_anomyzing_cu.ipynb                 # deterministic customer anonymisation + dictionary
│   ├── 23_anomyzing_ws.ipynb                 # same for worksites; writes the final dataset
│   └── products_calculation.ipynb            # draft volume aggregation, not part of the chain
├── outputs/
│   ├── figures/                    # placeholder, empty for now
│   └── reports/                    # placeholder, empty for now
├── scripts/                        # placeholder, empty for now
├── src/
│   ├── config.py                   # config loading anchored to the repo root; no absolute paths
│   ├── transform.py                # process_month, rename_columns, plant/product fixes, categorize_product
│   ├── utils.py                    # month_map, read lazily from config.yaml
│   └── connection.py               # placeholder for a future database source
├── tests/
│   ├── test_transform.py           # the transformation rules, including the wide → long reshape
│   ├── test_config.py              # config integrity; guards against absolute paths returning
│   └── test_sample_data.py         # schema, privacy and code/data consistency of the published export
├── pyproject.toml                  # pytest configuration
├── requirements.txt                # full dev environment, Jupyter included (Python 3.11+)
├── requirements-ci.txt             # the four packages the library code and tests need
└── README.md
```
