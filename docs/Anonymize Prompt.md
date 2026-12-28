You are given a pandas DataFrame named `df_anonymous_unique_customers` with the following columns:

- `customer`: contains real customer names (strings).
- `anonymous_customer`: contains NaN values that must be filled.

Your task is to generate a fictitious (anonymous) name for each unique value in `customer`, and populate `anonymous_customer` accordingly.

### Core Requirements

1. **One-to-one mapping (consistency):**
   - Each unique word always map to the same anonymous word consistently (e.g., every time "JUAN" appears across all names it always maps to the same replacement)
   - If a real name appears multiple times, always assign the same fictitious name.

2. **Preserve structure:**
   - The fictitious name must have the same number of words as the real name.
   - Words are defined as tokens separated by spaces.
   - Conjunctions such as "Y" or "E" count as words and must be preserved in position.

3. **Initial letter constraint:**
   - Each word in the fictitious name must start with the same letter as the corresponding word in the real name.

4. **Special case – "DE":**
   - If "DE" appears in the real name as a standalone word (meaning "of"), it must be preserved exactly as "DE" in the fictitious name.

5. **Formatting rules:**
   - Use only uppercase letters (A–Z).
   - Do not use accents, diacritics, numbers, punctuation marks, or special characters. 
   - Separate all words using underscores `_` instead of spaces.

6. **Name generation logic:**
   - Use geographic names from Europe as the source (e.g., monuments, rivers, seas, lakes, oceans, mountains, ranges, plateaus, bays, coasts).
   - Prefer Latin or Italian-derived names when possible.
   - Ensure generated names are plausible but do not match real customer names.

### Output Requirements

- Return the full DataFrame with the `anonymous_customer` column filled.
- Do not modify the `customer` column.
- Ensure no NaN values remain in `anonymous_customer`.

### Notes

- Prioritize deterministic and reproducible mappings (i.e., avoid randomness if possible).
- Ensure all constraints are satisfied simultaneously.
- Take your time. No rush at all.
