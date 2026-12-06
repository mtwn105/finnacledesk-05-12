# Module 4 requirements: deciding a claim in code

## Goal

Implement `decide_claim()` in `claim_rules.py` to apply three expense claim rules in pure Python, with no AI calls, no file access, no database queries, and no system clock. The function takes a confirmed claim and decides whether it's approved, refused, or needs manager review. By keeping the decision in code, we ensure it can't be manipulated by text printed on a receipt.

## Functional requirements

### FR1: Check FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade. If the grade has no known limit or the amount is over the limit, mark the check as failed. At or under the limit passes.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check FIN-003 deadline
Calculate the age of the claim in days by subtracting the expense_date (converted from string to `datetime.date`) from today. If the age is at most `max_age_days` (30), the check passes. If it's 31 days or older, the check fails and the claim is refused with FIN-003 as the deciding rule.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check FIN-008 duplicate
Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` before the checks. Normalize each vendor by converting to uppercase and collapsing multiple spaces to single spaces. For the current claim, normalize its vendor the same way and check if the pair exists in the set. If it does, the claim is a duplicate: refuse it with FIN-008 as the deciding rule.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Return the decision structure
Always run all three checks and record them in order: FIN-001, FIN-003, FIN-008. Each check is a dictionary with `rule_id`, `name` (a short human-readable phrase), `checked` (what was compared, as a string), and `passed` (boolean).

If a claim is refused, return `{"decision": "refused", "decided_by": "<rule_id>", "checks": [...]}`. If FIN-008 and FIN-003 both fail, FIN-008 wins.

If all checks pass, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`.

If any check fails but it's not a refusal (e.g., over the meal limit, or no known grade), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`.

## Guardrails

**G1: No side effects.** `decide_claim()` must be a pure function. It reads only its arguments and returns a result. It never calls an AI model, opens a file, queries a database, or reads the system clock. This makes it fast, easy to test, and impossible to fool with external input.

**G2: Anything unclear goes to a person.** If the employee's grade has no limit on the rule card, or if any input seems wrong, the function sends the claim to manager_review, never to automatic approval. Only claims that clearly pass all three rules are approved.

**G3: Dates are compared as dates, not text.** The function converts the expense_date string (YYYY-MM-DD) to a `datetime.date` object before comparing it to `today`. This prevents errors from text sorting (e.g., "2026-11-9" vs "2026-11-09").

**G4: Duplicate detection is efficient.** The function builds the set of earlier (vendor, date) pairs once, before the checks, so each duplicate lookup is O(1) no matter how many claims the employee has filed.

## How each requirement will be tested

- **FR1 and FR2 and FR3:** Unit tests in `tests/test_module4.py` call `decide_claim()` directly with known inputs and check the decision, decided_by, and checks list.
- **FR4:** The test `test_each_check_says_what_was_compared` verifies that every check has the required fields and that "checked" is a non-empty string.
- **G1:** The tests run with no `.env` file, no database, and no external calls. They pass fixed arguments to the function.
- **G2:** `test_no_known_limit_for_the_grade_goes_to_the_manager` verifies that an empty grade sends the claim to manager review.
- **G3:** The tests use `datetime.date` objects for `today` and string dates for `expense_date`, matching the production contract.
- **G4:** No explicit test, but the duplicate check in the code will use a set, which is verified by reading the code during review.

Additionally, `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` will file a real claim and verify it's approved with AUTO-001, and `uv run check.py` will verify code quality.

