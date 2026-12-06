# Module 4 requirement verification questions

## Questions

### Question 1: Vendor matching normalization
When comparing vendors for duplicates, how should we normalize the text?

A. Convert to lowercase and collapse multiple spaces to one space (recommended)
B. Convert to lowercase, collapse spaces, and also remove punctuation
C. Only collapse spaces, keep the original case
D. Other (please describe)

**Recommended: A** — Lowercasing and collapsing spaces handles "Cafe  Aroma" matching "CAFE AROMA" as the task describes, without over-normalizing legitimate differences in vendor names.

[Answer]: D. Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it.

### Question 2: Empty or missing grade handling
If the employee's grade is an empty string or not found in the meal_limit dictionary, what should happen?

A. Send to manager_review with FIN-001 marked as not passed (recommended)
B. Refuse the claim with FIN-001 as the deciding rule
C. Assume a default limit
D. Other (please describe)

**Recommended: A** — The docstring says "anything not clearly fine goes to manager review", and "no limit known for the grade" is explicitly listed as an example. A human can look up the right limit.

[Answer]: A

### Question 3: Date comparison edge case
When comparing dates for the 30-day deadline, should a claim that is exactly 30 days old pass?

A. Yes, 30 days old passes; 31 days old fails (recommended)
B. No, only 29 days or less passes
C. Other (please describe)

**Recommended: A** — The docstring states "at most max_age_days old passes (30 days passes, 31 fails)", which is explicit: 30 is the last day that passes.

[Answer]: A

### Question 4: Order of refusal when multiple rules fail
If both FIN-003 (deadline) and FIN-008 (duplicate) fail, which decided_by should be returned?

A. FIN-008 (duplicate), because it's listed last and checked last (recommended)
B. FIN-003 (deadline), because it comes before FIN-008 in the rule order
C. Other (please describe)

**Recommended: A** — The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that when both fail, FIN-008 is the decided_by. This makes sense: duplicates are a stronger signal of a problem than a late claim.

[Answer]: A

### Question 5: Check structure details
Each check dictionary should contain rule_id, name, checked, and passed. Should the "name" field be a human-readable description of the rule?

A. Yes, a short phrase like "Meal limit by grade" (recommended)
B. No, just repeat the rule_id
C. Other (please describe)

**Recommended: A** — The test `test_each_check_says_what_was_compared` verifies that each check has a "checked" field (what was compared) and a "passed" boolean. A descriptive name helps humans read the decision log.

[Answer]: A

### Question 6: Handling claims with missing or invalid data
If a claim is missing required fields (like vendor or expense_date) or has invalid data, what should happen?

A. Let it fail with a Python exception, since decide_claim expects valid input (recommended)
B. Catch the error and send to manager_review
C. Other (please describe)

**Recommended: A** — The docstring specifies the input contract clearly. By the time a claim reaches `decide_claim()`, it has already been confirmed by the employee through the UI, so the data should be valid. If it's not, that's a bug in an earlier layer, and an exception makes it visible.

[Answer]: A

---

## Assumptions

1. **The rules are checked in order: FIN-001, FIN-003, FIN-008.** All three checks are always recorded in the "checks" list, even if one fails.

2. **The function returns the full decision structure immediately after determining the outcome.** We don't need to call external functions or perform I/O.

3. **Vendor normalization is applied both when building the duplicate set and when checking the current claim's vendor,** so the comparison is consistent.

4. **The `expense_date` field in both the claim and earlier_claims is always a string in YYYY-MM-DD format,** as specified in the docstring and demonstrated in the test file.

5. **The `today` parameter is a `datetime.date` object,** not a string, as shown in the test file's `TODAY = date(2026, 12, 9)`.

6. **A claim with zero amount is treated like any other amount:** it's checked against the meal limit and can be approved if it passes all rules.

