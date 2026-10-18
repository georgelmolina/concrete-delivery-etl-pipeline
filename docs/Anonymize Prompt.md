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



--------------------------------------------------------------------------------------------



"Role: You are a Senior Python Data Engineer specializing in data privacy and string manipulation.

Context: I have a pandas DataFrame df_anonymous_unique_customers.

customer: Real names (already cleaned of extra spaces and in uppercase).

anonymous_customer: Currently NaN.

Task: Create a Python function to populate anonymous_customer based on a deterministic, word-for-word anonymization strategy.

1. Structural Logic (The "Recipe")

For each unique string in customer, generate a counterpart by following these rules:

Tokenization: Split the name by spaces.

Preserved Tokens: If a token is exactly "DE", "Y", or "E", keep it exactly as is.

Transformed Tokens: For all other words:

Find a Latin/Italian names, surnames, monuments.

The landmark must start with the same first letter as the original word.

Landmarks should prefer Latin/Italian origins.

Formatting: Join the tokens with an underscore _. All characters must be UPPERCASE, with no accents (convert Ñ to N, Á to A, etc.).

2. Strict Constraints

One-to-One Consistency: The mapping must be saved in a dictionary during the process. If "JUAN DE LA CIERVA" appears ten times, it must receive the exact same anonymous name all ten times.

No Collisions: A fictitious name cannot be the same as any real name in the customer column.

Non-Randomness: Use a logic that ensures that if I run the code twice on the same list, the results are stable (hint: use a sorted list of unique customers to build the map).

3. Edge Case Handling

Initials: If a word is just a single letter, the anonymous word must also be a italian or latin name, surname or a monument name. 

Missing Letters: If a first letter has few European landmarks (e.g., 'W' or 'K'), provide a fallback list of European names, surnames or monuments.

4. Expected Output

Provide a clean, well-commented Python script that:

Defines a mapping_dict.

Contains a helper function for the word-for-word transformation.

Applies the logic to the DataFrame efficiently.

Displays a .sample(10) to verify the results.

Example Transformation Goal:

Original: *HIDDEN FOR README*

Target: SICILIANO_Y_ALEJANDRO."