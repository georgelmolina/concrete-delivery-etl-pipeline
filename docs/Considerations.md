Name dictionaries (real → anonymous lookups, **not published**):

- Customers: `data/export/years/cu_dictionary.csv`
- Worksites: `data/export/years/ws_dictionary.csv`

This document outlines the data cleaning, standardization, and architectural logic applied to the project's datasets. It serves as a technical guide for ensuring data integrity within the `docs` folder.

---

## Data Cleaning and Text Standardization

*Consistency in Naming Conventions:* To ensure reporting accuracy, every company must be identified by a single, unique name. We recommend using the legal billing name rather than the trade name. While the trade name may be more recognizable, maintaining alignment between accounting and administration is critical. It is far better to clarify a name during a discussion than to risk errors in bookkeeping or invoicing. Please pay close attention to punctuation (such as dots or commas in "S.L.") and accents. Additionally, ensure strict consistency in invoice nomenclature across all platforms, specifically when reconciling general ledger files (Fichas Mayor) against Excel spreadsheets.


To ensure high-quality matching and readability, I have implemented a rigorous text-cleaning rules. 

*Character Replacement:* I remove all punctuation, including periods, commas, and hyphens, replacing them with a single whitespace to maintain word separation.
*Whitespace Management:* I eliminate leading and trailing spaces and collapse all internal double spaces into single spaces.
*Entity Suffix Removal:* I strip commercial suffixes such as "SL," as well as isolated single letters ("S" or "L") that do not provide categorical value.
*Abbreviation Standardization:* I map common industry abbreviations to a standardized format to ensure consistency across the dataset. 
 `CNES` / `CONSTRUCCIONES`, `REF`, `ESTR`, `EDIF`, `EXCAV`, `REHAB`, `SERV`, `AYTO`, `PROY`, `PROM`, `HNOS`, `FCO`, `INN` / `INNOV` , etc.


*Numeric Transformation:*  Roman numerals are preserved for historical/formal naming consistency.
Arabic digits are spelled out digit-by-digit rather than as whole cardinal numbers (e.g., **357** becomes **THREE_FIVE_SEVEN** instead of Three Hundred Fifty-Seven). This ensures maximum granularity and prevents misinterpretation during string sorting.

*Separator Policy:* Once cleaned, all remaining whitespaces are replaced with underscores (`_`) to create database-friendly strings.

---

## Product Code Normalization

Concrete product codes often arrive in "messy" or non-standard formats. I have applied the following transformation rules to ensure structural consistency:

*Consistent Hyphenation:* Codes like `MD200` are normalized to `MD-200`.
*Decimal Standardization:* Commas used as decimal separators (e.g., `HF-4,5`) are replaced with dots (e.g., `HF-4.5`) to comply with international programming standards.
*Code Truncation and Cleaning:*
* Redundant or overly specific suffixes (e.g., `XC219` or `IIA`) are truncated to their base exposure or strength classes (e.g., `XC2`).
* Complex symbols like `+` are replaced with standard delimiters (e.g., `IV+QB` becomes `IV-QB`).


*Structural Repair:* Incomplete codes like `HA-30-B-XA1` are reconstructed to include missing parameters, such as aggregate size (e.g., `HA-30-B-20-XA1`).

---


