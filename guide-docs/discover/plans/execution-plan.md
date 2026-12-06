# Module 4 execution plan

## Files to change

### 1. `claim_rules.py`
Fill in the `decide_claim()` function with:
- A helper to normalize vendor names (uppercase, collapse multiple spaces to single spaces)
- Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims` before running checks
- Three checks in order: FIN-001, FIN-003, FIN-008
- Decision logic that returns approved/refused/manager_review based on the check results

This is the only application code file that changes.

## Tests to run

### 1. `uv run pytest tests/test_module4.py`
The locked test file with 11 tests that verify all three rules, edge cases, and the decision structure.

### 2. `uv run pytest`
All tests including earlier modules' tests, to ensure nothing broke.

### 3. Manual test with RC-14
`uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` to verify the claim is approved with AUTO-001 through the full flow.

### 4. `uv run check.py`
Code quality checks (ruff, mypy, line length, file size).

## What we will not do

- **Not changing the locked test file** `tests/test_module4.py`.
- **Not changing any given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`.
- **Not adding extra features** beyond the three rules. If there's a useful suggestion, it goes in one line at Finish.
- **Not using any external libraries** beyond what's already imported in `claim_rules.py` (just `datetime.date`).

## Order of work

1. Write the vendor normalization helper function
2. Write the duplicate set builder
3. Implement the three checks with their "checked" descriptions
4. Implement the decision logic
5. Run all tests and verify success

