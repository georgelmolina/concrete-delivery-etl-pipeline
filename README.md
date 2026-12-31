<h1 align="center">🧱 Concrete Delivery</h1>

<p align="center">
  <b>Two hand typed Excel workbooks in, one anonymised dataset and a four page Power BI model out.</b><br>
  ETL pipeline and analytical model for ready mix concrete deliveries, 2024 to 2025.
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
  <img alt="Power BI" src="https://img.shields.io/badge/Power_BI-DAX-F2C811">
  <img alt="VS Code" src="https://img.shields.io/badge/VS_Code-editor-007ACC?logo=visualstudiocode&logoColor=white">
  <img alt="Copilot" src="https://img.shields.io/badge/Copilot-code_assist-000000?logo=githubcopilot&logoColor=white">
  <img alt="Claude" src="https://img.shields.io/badge/Claude-assistant-D97757?logo=anthropic&logoColor=white">
</p>

<p align="center">
  <a href="#-overview">Overview</a> ·
  <a href="#-dashboard-video-preview">Dashboard Video Preview</a> ·
  <a href="#-pipeline">Pipeline</a> ·
  <a href="#-results">Results</a> ·
  <a href="#-output-schema">Output Schema</a> ·
  <a href="#-billing-company-an-inferred-field">Billing company</a> ·
  <a href="#-key-decisions">Key Decisions</a> ·
  <a href="#-the-power-bi-model">Power BI model</a> ·
  <a href="#-tests-ci-and-the-privacy-guard">Tests & CI</a> ·
  <a href="#-setup--run">Setup & Run</a> ·
  <a href="#-limitations--next-steps">Limitations</a> ·
  <a href="#-repo-contents">Repo Contents</a>
</p>

## 📌 Overview

The company's only digital record of what it has delivered is one Excel file, typed by hand in the administration office from the paper delivery notes that come back from the plants. It runs two to three days behind, lives on one computer.

Each year arrives as one `.xls` workbook with **one sheet per month**, written to be read by a person rather than by a machine:

- **Wide layout**: four identity columns (customer, worksite, plant, product) followed by one column per calendar day, plus a `TOTAL` column (monthly total).
- Volumes stored as **text with comma decimals**, and blank cells meaning "no delivery that day".
- **no datetype column**: sheet per month (`ENERO`) plus the day ('17') column header.
- Plants written as single letters (`V`, `O`) and mix with billing company (`S`).
- Customer and worksite names typed by hand, so the same company and worksites appears under several spellings (**1,281 raw customer spellings** across the two years).
- Product codes with misspellings, comma decimals, missing parameters and redundant suffixes. Non unique string for a unique product either.

This repository reshapes both workbooks from wide to long with **one shared function**, standardises the text columns against **mappings held in `config.yaml`**, reconciles the hand typed names, merges the two years, **anonymises** customers and worksites deterministically, and loads the result into a Power BI star schema.

**Plants:** 4 physical plants across 3 zones. The dashboard splits the codes further to separate deliveries produced outside the plants the consumption dataset covers, which is explained under [Billing company](#-billing-company-an-inferred-field).

**Stack:** Python 3.11+, pandas, NumPy, openpyxl, xlrd, PyYAML, Jupyter, Power BI (DAX, Power Query).

## 🎬 Dashboard Video Preview

https://github.com/user-attachments/assets/0c547ca9-ea24-449e-86b5-8821e80f0032

https://github.com/user-attachments/assets/3fabbe00-253e-4576-b8af-0c9b3a5e70fe

https://github.com/user-attachments/assets/bd12a9af-c0ab-4472-87fc-6b48776f4ae0

## 🔄 Pipeline

```mermaid
flowchart LR
    R1["📄 HORMIGON-24.xls<br/>12 monthly sheets"] --> B["🔄 process_month()<br/>src/transform.py"]
    R2["📄 HORMIGON-25.xls<br/>12 monthly sheets"] --> B
    CFG["⚙️ config/config.yaml<br/>months · columns · plants · products"] --> B
    B --> Y24["🧹 2024 branch<br/>11 → 14"]
    B --> Y25["🧹 2025 branch<br/>01 → 05"]
    CFG --> Y24
    CFG --> Y25
    Y24 --> M["🔗 21_merging_years<br/>+ billing_company"]
    Y25 --> M
    M --> A["🎭 22 / 23<br/>anonymise customers & worksites"]
    A --> OUT["✅ products_years.csv<br/>9,012 x 8"]
    OUT --> PBI["📊 Power BI<br/>star schema, 4 pages"]
```

`process_month()` applies the same steps to every monthly sheet of every year:

1. Drops rows with no customer (spacer and subtotal rows).
2. Converts the day columns to numeric, comma to dot, blanks to `0.0`, and drops the `TOTAL` column.
3. **Melts** the day columns into one row per delivery, then drops the zero volume rows that the wide layout forced into existence.
4. Builds a real `date` from the sheet's month name (via `month_mapping`) and the day column header.

Each year then continues in its own branch for the steps specific to that workbook: column renaming, product code correction, categorisation, and the customer and worksite reconciliation.

## 📊 Results

| Metric | Value |
|:--|:--|
| **Input** | 2 raw `.xls` workbooks, 12 monthly sheets each (2024, 2025) |
| **Output** | 9,012 rows x 8 columns |
| **Period** | 2024-01-02 to 2025-12-30 (4,423 rows in 2024 · 4,589 in 2025) |
| **Rows per plant code** | P_A 7,847 · P_B1 1,130 · P_C1 35 |
| **Customers** | 1,281 raw spellings → 1,048 after per-year cleanup → **815 distinct across both years** → 762 anonymous names |
| **Worksites** | 1,303 raw spellings → 1,087 after per-year cleanup → **877 distinct across both years** → 846 anonymous names |
| **Products** | 111 standard codes grouped into 7 categories, via 42 correction rules in `config.yaml` |
| **Quantity** | 154,731 m³ of poured mixes · 292 t of aggregates (mixed units, see [Limitations](#-limitations--next-steps)) |

> [!NOTE]
> Checks on the exported dataset: **no nulls** in any of the 8 columns, **no fully duplicated rows**, and **no anonymous name equal to a real one** in either dictionary. The published `data/export/years/products_years.csv` is identical to the pipeline's final output `df_cu_ws_years_anony.csv`.

## 🧾 Output Schema

One row per delivery (customer × worksite × plant × product × day).

| Column | Type | Description |
|:--|:--|:--|
| `customer` | string | Anonymised customer name, underscore separated |
| `worksite` | string | Anonymised construction site name, underscore separated |
| `plant` | string | Producing plant code: `P_A`, `P_B1`, `P_C1` |
| `product` | string | Standardised product code (e.g. `HA-25-B-20-XC1`) |
| `product_category` | string | `regulatory_concrete`, `regulatory_mortar`, `cement_dosed_mixes`, `granular_material`, `binder_based_material`, `modified_mixes`, `uncategorized` |
| `volume` | float64 | Delivered quantity, **in the unit of the product**: m³ for poured mixes, tonnes for the aggregate rows (`arid*`) |
| `billing_company` | string | Billing entity, **inferred**. See the section below |
| `date` | date | Delivery date (`YYYY-MM-DD`) |

## 🧮 Billing company, an inferred field

The group bills through two companies, but the delivery records carry no reliable billing field. `billing_company` is **derived at the merge step**, from three rules, in this order:

| Rule | Basis | Confidence |
|:--|:--|:--|
| **1. Plant `P_C1`** | That plant produces a single product, a self levelling compound, which uses a different material held in its own silos and is loaded nowhere else. One plant, one product, one biller. | Certain |
| **2. Explicit office marks** | Rows the administration office wrote down as the second company in the hand typed file. Occasional, but authoritative when present. | High |
| **3. Product never present in consumption records** | The consumption dataset covers only part of the plants, so a product that never appears there came from a plant outside that coverage. Applied per product, not per row: 27 products, 764 rows. See below. | **Approximation** |

### How rule 3 works, and what it cannot tell you

The rule asks one binary question per product: does this product appear anywhere in the consumption records? If it never does, every delivery of that product is attributed to a plant outside the coverage, and its code is rewritten within its own zone: `P_A → P_A3`, `P_B1 → P_B2`. That is 27 products and 764 rows. The 35 `P_C1` rows meet the same criterion but keep their code, since `P_C1` already sits outside that coverage. Every delivery that reconciles between the two datasets is left untouched.

This is an inference, not a measurement, and the unit is the product rather than the individual load. One recorded load is enough to hold every delivery of that product inside the covered plants, so a product made on both sides is attributed to one side only. The product is the only key the two datasets share: a delivery row is a daily total per product, customer and worksite, while a consumption row is a single truck load, so no row level join exists between them.

**The error runs in one direction only.** A misclassification can only understate the plants outside the coverage, never overstate them, because the condition for recoding is total absence from consumption. Any figure split by billing company is therefore a floor, not a ceiling.

The rule holds as long as the consumption export is complete for the plants it covers. A load missing from that export would be recoded by mistake, and that is the single assumption the whole field rests on.

| Plant | Rows | Products |
|:--|--:|--:|
| P_A | 7,134 | 74 |
| P_A3 | 713 | 23 |
| P_B1 | 1,079 | 35 |
| P_B2 | 51 | 8 |
| P_C1 | 35 | 1 |

Rows add up to 9,012. Products do not add up to 111, because the same product can be delivered from more than one plant.

## 🧠 Key Decisions

| Decision | Why / how |
|:--|:--|
| **Wide to long at the first stage** | The day columns are melted in step 1, so every later step works on one grain: one row per delivery. Zero volume rows are dropped at the melt, not later, which keeps the intermediate files small. |
| **One shared reshaping function** | `process_month()` lives in `src/transform.py` and is imported by both year branches, so a rule about the raw layout is fixed in one place. |
| **Mappings outside the code** | Month names, column names, plant codes and product corrections all live in `config/config.yaml` (37 paths, 12 months, 6 columns, 3 plant codes, 42 product rules). Corrections stay auditable and no literal is buried in a notebook cell. |
| **Normalise before mapping** | Strings are stripped and uppercased *before* any dictionary lookup, so a trailing space cannot cause a silent miss. Values matching no key are printed as a warning instead of being dropped. |
| **One product map per year** | 2024 and 2025 carried different typos, so each year keeps its own mapping rather than one merged map where it is unclear which year a rule was written for. |
| **Categories from code prefixes** | `categorize_product()` reads the code prefix. Anything unrecognised becomes `uncategorized`, so a new code surfaces instead of being silently bucketed. |
| **Names reconciled by hand, not by fuzzy match** | No fuzzy match is safe on legal entity names: merging two companies that only look alike is an invoicing error, not a rounding error. Unique names are exported, corrected under review, then mapped back. The matching rules are in `docs/Considerations.md`. |
| **Legal billing name over trade name** | Reporting needs one identifier per company, and accounting and administration have to agree on it. Clarifying a name in a conversation is cheaper than an invoice issued under the wrong entity. |
| **Digits spelled out digit by digit** | `357` becomes `THREE_FIVE_SEVEN`, not `THREE_HUNDRED_FIFTY_SEVEN`, so string sorting stays predictable and cannot misread a cardinal. |
| **Deterministic anonymisation** | Built from the *sorted* unique list, word by word, against a per letter lookup of names and monuments. Each real word always maps to the same token, the word count and each initial letter are preserved, and a guard prevents an anonymous name from matching a real one. Same input, same output, every run. The exact rules are in [docs/Anonymize Prompt.md](docs/Anonymize%20Prompt.md). |
| **Dictionaries kept out of the export** | The real to anonymous lookups stay in `data/export/years/*_dictionary.csv`, outside the shared table, so the published dataset cannot be reversed. | 

## 📊 The Power BI model

![Star schema of the Power BI model](dashboard/schema_model_screenshot.jpg)

Star schema over the fact table of 9,012 daily records, with customer, plant, product and billing company dimensions and a DAX calendar carrying a Year → Semester → Month → Day hierarchy. Power Query only promotes headers and types the columns: the cleaning happened upstream, so the work here is in the model.

Four pages: **Products**, **Customers**, **Worksites** and **Map**.

### Source

Power BI loads one file: `daily_deliveries_db.csv`, the anonymized export produced by the pipeline. Nothing else enters the model. Four further columns (bands, display labels) are added as calculated columns in DAX, bringing the fact table to 14.

That single file is the whole seam between the two phases. Change the pipeline's output schema and the model breaks here, in Power Query, not silently downstream.

### Grain

One fact row is a daily total, not a single load: the quantity delivered to one customer and worksite, for one product, from one plant, on one date.

The source sets this ceiling, not the model. The office types one figure per worksite per day from the delivery notes, and individual truckloads are never separated out. So anything that counts loads, such as deliveries per 100 m³, average load size or trips per day, cannot be computed here and no measure can recover it. Everything the dashboard reports aggregates up from this grain.

### Units

The `volume` column is not one unit. Concrete, mortar and binder products are recorded in m³; `granular_material`, the aggregates, is recorded in tonnes. The source uses one column for both and marks the difference only through the product category.

| | Quantity | Rows |
|---|---:|---:|
| Poured mixes (m³) | 154,731.0 | 8,975 |
| Aggregates (t) | 292.0 | 37 |

The model does not filter aggregates out, so any measure read without a category filter returns the mixed total. Volume figures intended for reporting exclude `granular_material` explicitly. Shares and percentages are unaffected: 292 of 155,023 is 0.19%.

### Relationships

| From | To | Cardinality | Filter direction |
|:--|:--|:--|:--|
| `daily_deliveries_db[date]` | `Calendar[Date]` | Many-to-one | Single |
| `daily_deliveries_db[plant]` | `dim_plant[plant]` | Many-to-one | Single |
| `daily_deliveries_db[product]` | `dim_product[product]` | Many-to-one | Single |
| `daily_deliveries_db[billing_company]` | `dim_company[billing_company]` | Many-to-one | Single |
| `daily_deliveries_db[customer]` | `dim_customer[customer]` | Many-to-one | **Both** |

`dim_volume_band` has no relationship at all. It is read by `SELECTEDVALUE`, so the band ranges act as a parameter rather than a filter.

Single direction is the default throughout: dimensions filter the fact table, the fact table does not filter dimensions back. That is the predictable behaviour and it keeps the filter graph acyclic. The one exception, and the reason the disconnected table exists, are in the table below.

### Key decisions

| Decision | Why / how |
|:--|:--|
| **Bidirectional filter on the customer relationship** | So the volume band slicer narrows the customer slicer. Safe in this model: a single star, a closed dataset and no second filter path. |
| **Bands as calculated columns** | Worksites banded by total volume, customers by average m³ per month. Calculated columns rather than measures, because a measure cannot sit in a slicer. |
| **Both a column and a disconnected table for bands** | Customer bands had to group rows in a matrix *and* react to the date filter, and one field cannot do both. The model carries a fixed calculated column for slicing and a disconnected band table read by a measure for the dynamic count. The first attempt hit a circular dependency, because the sort column referenced the band text it was sorting; the order now derives from volume directly. |
| **Comparable production rates** | `Volume per Day` divides each plant's volume by the **company's** active delivery days, not the plant's own, so a plant that ran 34 days in two years cannot look as productive as one that ran 491. |
| **Explicit totals for per row ratios** | Worksite intensity is a per row ratio, so Power BI's own total recomputes it globally and reads far higher than any row. The table total uses an explicit average across worksites instead. |

### Key measures

31 measures in total, grouped into display folders by dashboard page. The four that carry the decisions above:

**`Total Volume`**, the base aggregate every other measure composes from.

```dax
SUM(daily_deliveries_db[volume])
```

**`Volume per Day`**. The `ALL` on plant, customer and worksite is what releases the denominator while the numerator stays filtered.

```dax
DIVIDE(
    [Total Volume],
    CALCULATE(
        DISTINCTCOUNT(daily_deliveries_db[date]),
        ALL(daily_deliveries_db[plant]),
        ALL(daily_deliveries_db[customer]),
        ALL(daily_deliveries_db[worksite])
    )
)
```

**`Customers in Volume Band`**, counting customers whose average m³/month falls in the band selected on the disconnected table. The month denominator is company wide, so a customer's band does not shift when you filter to a single plant.

```dax
VAR SelectedMin = SELECTEDVALUE(dim_volume_band[MinVal])
VAR SelectedMax = SELECTEDVALUE(dim_volume_band[MaxVal])
VAR NumMonths =
    CALCULATE(
        DISTINCTCOUNT(Calendar[Month and Year]),
        ALL(daily_deliveries_db[customer]),
        ALL(daily_deliveries_db[worksite]),
        ALL(daily_deliveries_db[plant])
    )
RETURN
    COUNTROWS(
        FILTER(
            VALUES(daily_deliveries_db[customer]),
            VAR CustVolPerMonth = DIVIDE(CALCULATE([Total Volume]), NumMonths)
            RETURN CustVolPerMonth >= SelectedMin && CustVolPerMonth < SelectedMax
        )
    )
```

**`Avg Intensity Score (Table Total)`**, the explicit total for the intensity ratio.

```dax
AVERAGEX(
    VALUES(daily_deliveries_db[worksite]),
    [Intensity Score (m3/day)]
)
```

**Validation:** internal consistency only. 9,012 unique record identifiers, no zero or negative volumes, and the yearly figures add up to the total in each unit separately: 74,314.5 m³ in 2024 plus 80,416.5 m³ in 2025 for the poured mixes, and 184 t plus 108 t for the aggregates. There is nothing external to reconcile against: the office file is the only digital record the company holds, and plant software uses different customer and worksite names. Making that single source readable is the point of the project.  

## ✅ Tests, CI and the privacy guard

```bash
git clone https://github.com/georgelmolina/concrete-delivery-etl-pipeline.git
cd concrete-delivery-etl-pipeline
pip install -r requirements-ci.txt
pytest
```

```text
65 passed
```

The suite runs against the anonymised dataset committed to this repo, so it needs **no raw workbooks, no database and no credentials**. CI runs it on every push across Python 3.11, 3.12 and 3.13.

| Test file | Covers |
|:--|:--|
| `tests/test_transform.py` | the transformation rules, including the wide to long reshape, comma decimals, date construction and unknown prefix handling |
| `tests/test_config.py` | config integrity, and guards against absolute paths returning |
| `tests/test_sample_data.py` | schema, privacy and internal consistency of the published export |

> [!IMPORTANT]
> The raw workbooks, the intermediate files and the two name dictionaries are **not published**: they contain real customer and worksite names. The shareable artefacts are the anonymised `products_years.csv`, its identical twin `df_cu_ws_years_anony.csv`, and `distinct_products_024.csv`.
>
> `config/config.yaml` **is** published: it holds only path templates and the four lookup mappings, with no credentials and no real names. Publishing it is what lets the pipeline code run from a clone.
>
> A [`privacy-guard` CI job](.github/workflows/ci.yml) enforces this. The build fails if any data file outside that allow list, any spreadsheet, any notebook, or any hardcoded home directory path is ever committed. The confidentiality rule is not a note someone has to remember: it is enforced by the build.

## 🚀 Setup & Run

Running the full pipeline needs the two source workbooks in `data/raw/`, which are not published.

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

| Notebook | What it does |
|:--|:--|
| `01_table_transform` | 2025: load monthly sheets, numeric cleanup, wide to long |
| `02_structure_transform` | 2025: rename columns, plant codes, product fixes, categories |
| `03_data_cleaning` | 2025: second quality pass on the remaining variants |
| `04_fixing_customers` | 2025: reconcile 583 customer names to 472 |
| `05_fixing_worksites` | 2025: reconcile 631 worksite names to 519 |
| `11_df_transform` | 2024: same reshape through the shared function |
| `12_rename_columns_and_products` | 2024: columns, plants, 2024 product map, categories |
| `13_fixing_customers` | 2024: reconcile 698 customer names to 576 |
| `14_fixing_worksites_summary` | 2024: reconcile 672 worksite names to 568 |
| `21_merging_years` | align schemas, concatenate, cross year names, `billing_company` |
| `22_anonymising_customers` | deterministic customer anonymisation plus dictionary |
| `23_anonymising_worksites` | same for worksites; writes the final dataset |

`requirements-ci.txt` is the four packages the library code and tests actually need. `requirements.txt` is the full development environment, Jupyter included.

## 🚧 Limitations & Next Steps

**Known limitations**

- **`billing_company` rule 3 is an approximation**, and the join against the consumption dataset is not yet documented. See the warning above.
- **The merge and the anonymisation still live in notebooks.** The reshaping, renaming, product correction and categorisation now sit in `src/transform.py` and are tested; the merge and anonymisation steps are not, and are checked only by `sanity_check_monthly()` printing shape, nulls and samples. They are the next thing to move, and the reason they have not moved yet is that both involve manual review steps that do not translate into a function cleanly.
- **One absolute path is still live.** A single `to_excel()` call in `21_merging_years.ipynb` writes to a directory that no longer exists. Four other notebooks reference the same old path only inside commented out lines.
- **Anonymisation is not one to one at full name level.** The mapping works word by word, so 815 real customers collapse into 762 anonymous names (37 shared tokens) and 877 worksites into 846 (28 shared). Volume totals are unaffected; per customer distinct counts on the anonymised table are not reliable.
- **`volume` mixes units and the source never states them.** Poured mixes are m³, the 37 aggregate rows are tonnes, so a plain `SUM(volume)` over the whole table adds quantities that are not comparable. The unit is not a column in the raw workbook, it is known from the product family, which is why the figure is split rather than totalled.
- **Zone A cannot be split.** Two physical plants share the `P_A` code, because the source never records which of them loaded.
- **A worksite name is a town, not a building site.** The office names every site after its municipality, so different jobs share one name. 846 names cover 2,142 real customer and worksite pairs. Every worksite figure is computed per pair, which separates different customers but still cannot split two jobs the same customer ran in the same town.
- **Intensity (m³/day) flatters short jobs.** 1,223 of the 2,142 pairs, 57%, received concrete on one day only, so their score is the full load. Read intensity next to duration, never alone.
- **Customer volume bands are fixed while the rest of the page is not.** Bands are built on each customer's average across the full 24 months, so narrowing the date filter moves every figure except the band a customer sits in.
- **The Map page is a design proposal.** No coordinates are recorded for worksites.
- **A hand typed snapshot, two to three days behind.** One off extract, no automatic refresh, and plant software was never reconciled against it because the two use different names.
- **The two year branches are not symmetric.** The 2025 branch has a dedicated cleaning notebook (`03_data_cleaning`); the 2024 branch does the equivalent work inline across `11` to `14`.
- **Two notebook names need fixing before publication.** `12_rename_columns_and products.ipynb` contains a space, and `22_anomyzing_cu` / `23_anomyzing_ws` are misspelled.
- **The notebooks are not published yet.** They are gitignored in full, because their saved outputs render real customer and worksite names. Clearing them with `nbstripout` is the prerequisite for publishing the exploratory work.

**Next steps**

- [x] Resolve paths from the project root instead of hardcoding them.
- [x] Publish `config/config.yaml`, which holds no credentials and no real names.
- [x] Add tests for `process_month()` and `categorize_product()`.
- [x] Run the tests in CI across Python 3.11 to 3.13, with the privacy guard.
- [ ] Document the join keys behind `billing_company` rule 3, and report the unmatched row count and volume.
- [ ] Move the merge and the anonymisation into `src/`, and test them.
- [ ] Replace the live `to_excel()` absolute path in `21_merging_years.ipynb`.
- [ ] Add an explicit `unit` column derived from `product_category`.
- [ ] Make the anonymisation injective, or document it as aggregate only.
- [ ] Clear the notebook outputs with `nbstripout` and publish the notebooks, so the exploratory work can be read.
- [ ] Fix the two notebook names: the space in `12_...` and the `anomyzing` misspellings.

**Recommendations handed to the business**

These were given to the company rather than implemented, since I no longer work there.

1. **Give every customer and every worksite a unique numeric identifier at the point of entry**, so names stop being the key. Today two different jobs merge under one town name, and one company split across several spellings has to be reconciled by hand afterwards. An identifier removes both problems at the source instead of patching them downstream.
2. **Unify customer and worksite naming between the plant software and the office file**, then connect the model directly to the plants instead of to a hand typed spreadsheet.

## 📁 Repo Contents

```text

concrete-delivery-etl-pipeline/
├── .github/
│   ├── workflows/ci.yml            # runs the test suite on every push, Python 3.11 to 3.13
│   └── copilot-instructions.md     # working agreement for the AI assistant
├── .claude/skills/                 # portfolio-audit skill used to review this repo
├── config/
│   └── config.yaml                 # months, columns, plants, product corrections, I/O paths
├── dashboard/
│   ├── concrete_delivery.pbix      # the Power BI model
│   ├── products_page_screenshot.jpg
│   ├── customers_page_screenshot.jpg
│   ├── worksite_page_screenshot.png
│   └── schema_model_screenshot.jpg
├── data/
│   ├── raw/                        # the two source .xls workbooks, never modified, not published
│   ├── processed/                  # intermediates, one folder per stage (2024/, 2025/, years/)
│   └── export/
│       ├── 2024/ 2025/             # per-year cleaned outputs
│       └── years/                  # merged + anonymised dataset, and the two name dictionaries
├── docs/
│   ├── Anonymize Prompt.md         # specification of the anonymisation rules
│   ├── Considerations.md           # text standardisation and product code normalisation rules
│   └── Discoveries.md              # unique-value counts before/after each cleanup, and data findings
├── notebooks/
│   ├── functions.py                # thin wrapper over src/
│   └── (12 notebooks kept private: their saved outputs and some cleaning cells contain real customer names)
├── src/
│   ├── config.py                   # config loading anchored to the repo root; no absolute paths
│   ├── transform.py                # process_month, rename_columns, plant/product fixes, categorize_product
│   ├── utils.py                    # month_map, read lazily from config.yaml
│   └── connection.py               # placeholder for a future database source
├── tests/
│   ├── test_transform.py           # the transformation rules, including the wide to long reshape
│   ├── test_config.py              # config integrity; guards against absolute paths returning
│   └── test_sample_data.py         # schema, privacy and consistency of the published export
├── pyproject.toml                  # pytest configuration
├── requirements.txt                # full dev environment, Jupyter included (Python 3.11+)
├── requirements-ci.txt             # the four packages the library code and tests need
└── README.md

---

<sub>*Data note: the data in this repository and in the dashboard screenshots comes from real delivery records of a ready mix concrete group, published with the company's permission. Customer and worksite names are pseudonyms. Volumes, dates, products and plants are unmodified.*</sub>

