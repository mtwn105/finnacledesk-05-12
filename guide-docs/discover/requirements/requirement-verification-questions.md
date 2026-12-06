# Requirement Verification Questions: Module 3a

## Question 1: Return format for each claim
When the tool returns a claim, should it include all fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)?

**Options:**
A. Return all fields from the CSV exactly as they appear
B. Return only fields that the employee needs to see (omit decided_by)
C. Return fields but rename them for clarity (e.g., expense_date to date)
D. Other (please describe)

**Recommended:** A
**Why:** The tests check for all eight fields including decided_by, and returning complete data matches what an employee would need to track their claims.

[Answer]: A

---

## Question 2: Handling of empty results
When an employee has no claims (like E999 in the test), what should the tool return?

**Options:**
A. An empty JSON array `[]`
B. A JSON object with a message like `{"claims": [], "count": 0}`
C. An error saying "No claims found"
D. Other (please describe)

**Recommended:** A
**Why:** The test expects `claims_for("E999") == []`, so an empty list is the correct behavior. It's also simpler for the AI model to work with.

[Answer]: A

---

## Question 3: Date sorting behavior
The tool returns claims "newest first" based on which date field?

**Options:**
A. Sort by expense_date (when the expense occurred) descending
B. Sort by submitted_on (when the claim was filed) descending
C. Sort by claim_id descending (assuming higher IDs are newer)
D. Other (please describe)

**Recommended:** B
**Why:** "submitted_on" is when the claim entered the system, which is the most relevant timeline for an employee checking their submissions. The test expects EXP-0031 before EXP-0027 for E012, and EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21.

[Answer]: A

---

## Question 4: Error message when asker_id is missing
When a call has no asker in _meta, what should the error message say?

**Options:**
A. "Missing asker_id in request metadata"
B. "Authentication required"
C. "Cannot determine who is asking"
D. Other (please describe)

**Recommended:** C
**Why:** It's clear to both developers and the model, and the test only checks that "asker" appears in the message (case-insensitive).

[Answer]: C

---

## Question 5: Reading the CSV file
How should the tool read and parse expense_claims.csv?

**Options:**
A. Use Python's csv module with DictReader
B. Use pandas to read the CSV
C. Read and parse manually with string operations
D. Other (please describe)

**Recommended:** A
**Why:** Python's csv.DictReader is in the standard library, requires no extra dependencies, and naturally gives us each row as a dictionary matching the field names we need to return.

[Answer]: A

---

## Question 6: Logging behavior
What information should the tool log when called?

**Options:**
A. Log the asker_id only: "get_my_expense_claims called by E017"
B. Log asker_id and result count: "get_my_expense_claims called by E017, returned 1 claim(s)"
C. Follow the search_handbook pattern: log only the asker_id with the same format
D. Other (please describe)

**Recommended:** C
**Why:** Consistency with the existing tool makes the codebase easier to understand. The search_handbook logs `"search_handbook called by %s", asker_id_from(ctx)`, so we should do the same.

[Answer]: C

---

## Assumptions

1. **CSV file location:** The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root, matching the pattern in the test data.

2. **CSV encoding:** The file uses UTF-8 encoding, consistent with the JSON output that uses `ensure_ascii=False`.

3. **No transformation of values:** Amounts stay as integers (650, not "₹650"), dates stay as strings in YYYY-MM-DD format, status values stay as-is ("approved", "pending").

4. **Tool name:** Exactly `get_my_expense_claims` (lowercase with underscores), matching the test's `TOOL` constant.

5. **No caching:** Each call reads the CSV fresh, ensuring the tool always returns current data.

6. **Case sensitivity:** The employee_id match is case-sensitive (E017 not e017), matching how the data files use uppercase IDs.
