# Module 4 code generation plan

## Steps

- [x] **Step 1:** Write a helper function `_normalize_vendor(vendor: str) -> str` that converts the vendor name to uppercase and collapses multiple spaces to single spaces using `" ".join(vendor.split())`.

- [x] **Step 2:** At the start of `decide_claim()`, build a set called `earlier_set` containing `(_normalize_vendor(c["vendor"]), c["expense_date"])` tuples for each claim in `earlier_claims`.

- [x] **Step 3:** Implement FIN-001 check (meal limit by grade):
  - Look up the employee's grade in `rules["meal_limit"]`
  - If the grade is not found or is empty, the check fails
  - If found, compare the claim amount to the limit: passed if amount <= limit
  - Create the check dict with rule_id "FIN-001", name "Meal limit by grade", checked showing the amount vs limit (or "no limit known" if grade not found), and passed boolean

- [x] **Step 4:** Implement FIN-003 check (deadline):
  - Parse `claim["expense_date"]` to a `datetime.date` using `date.fromisoformat()`
  - Calculate age in days: `(today - expense_date).days`
  - Check passes if age <= `rules["max_age_days"]`
  - Create the check dict with rule_id "FIN-003", name "Claim deadline", checked showing the age and the max_age_days, and passed boolean

- [x] **Step 5:** Implement FIN-008 check (duplicate):
  - Normalize the current claim's vendor
  - Check if `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` exists in `earlier_set`
  - Check fails (is a duplicate) if the tuple is in the set
  - Create the check dict with rule_id "FIN-008", name "Duplicate check", checked showing the vendor and date being checked, and passed boolean

- [x] **Step 6:** Store all three checks in a list `checks = [fin001_check, fin003_check, fin008_check]`.

- [x] **Step 7:** Implement the decision logic:
  - If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
  - Else if FIN-003 failed (deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
  - Else if all three checks passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
  - Else (FIN-001 failed but not a refusal case), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`

- [x] **Step 8:** Remove the `raise NotImplementedError` line.

