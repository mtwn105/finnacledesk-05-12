# Module 5: Requirement verification questions

## Q1: Token validation strictness
When validating a token's form, should `check_token()` accept any claim ID that matches `EXP-\d+`, or only validate the parts explicitly mentioned in the docstring (claim ID format, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars)?

**Options:**
- A. Match only `EXP-\d+` (one or more digits) *(recommended — the tests use `EXP-0035` and `EXP-0036`, and the pattern in `approvals.py` is `EXP-\d+`)*
- B. Match `EXP-\d{4}` (exactly four digits)
- C. Don't validate the claim ID format at all, accept any non-empty string before the first dot
- D. Other (please describe)

**Why this matters:** The validation must match what the tests expect and what `approvals.py` generates.

[Answer]: A

---

## Q2: Whitespace handling in tokens
Should `check_token()` strip leading/trailing whitespace from the token before validating it, or treat any whitespace as making the token invalid?

**Options:**
- A. Strip whitespace first (the token itself has no spaces, but input might) *(recommended — `approvals.py` already does `token.strip()` before calling your function)*
- B. Reject any token with leading or trailing whitespace
- C. Other (please describe)

**Why this matters:** Tokens might arrive with whitespace from copy-paste or URL parsing.

[Answer]: A

---

## Q3: Empty or None token handling
When `check_token()` receives an empty string or a malformed token, should it return `("invalid", "", "")` for all such cases?

**Options:**
- A. Yes, return `("invalid", "", "")` for empty, None, or badly formed tokens *(recommended — the test `test_badly_formed_token_is_refused` expects this)*
- B. Raise an exception for None or empty strings
- C. Other (please describe)

**Why this matters:** The contract says what to return for "invalid", and the tests check empty strings.

[Answer]: A

---

## Q4: Expiry boundary
The docstring says "expired" means "now is at or after the expiry". Should the comparison be `now >= expires_at`?

**Options:**
- A. Yes, `now >= expires_at` means expired *(recommended — matches the docstring and test `test_an_expired_link_is_refused`)*
- B. Use `now > expires_at` (strict inequality, so a token at exactly its expiry time is still valid)
- C. Other (please describe)

**Why this matters:** The test checks that a token with expiry equal to now is expired.

[Answer]: A

---

## Q5: Database error handling in record_decision()
If the UPDATE in `record_decision()` fails (e.g., foreign key violation, database locked), should the function raise the exception, or catch it and return False?

**Options:**
- A. Let the exception propagate; `approvals.py` handles it *(recommended — `approvals.py` has a try/except block that rolls back on any exception)*
- B. Catch database errors and return False
- C. Other (please describe)

**Why this matters:** The caller owns the transaction and needs to know about errors.

[Answer]: A

---

## Q6: Signature encoding
When creating the signature in `sign()`, should the payload be encoded as UTF-8 before hashing?

**Options:**
- A. Yes, encode the payload string as UTF-8 *(recommended — the docstring says "payload (as UTF-8)", and HMAC requires bytes)*
- B. Use a different encoding
- C. Other (please describe)

**Why this matters:** The signature must match what the test expects.

[Answer]: A

---

## Assumptions

I'm making these assumptions based on the given files and tests:

1. **The secret key is always 32 bytes** — `approvals.py` creates it with `secrets.token_bytes(32)`.

2. **The token format is strict** — four parts separated by exactly three dots: `claim_id.decision.expires_at.signature`. No extra dots, no missing parts.

3. **The signature is lowercase hex** — `sign()` returns 64 lowercase hex characters (HMAC-SHA256 produces 32 bytes = 64 hex chars).

4. **The expiry is a Unix timestamp** — seconds since 1970-01-01 00:00:00 UTC, as an integer (no fractional seconds).

5. **Decision values are exactly "approve" or "reject"** — no other values are valid.

6. **The row count from UPDATE is 0 or 1** — either the row was updated (first click, return True) or it wasn't (already decided, return False). The WHERE clause ensures at most one row matches.

7. **record_decision() doesn't call commit()** — the caller (`approvals.decide()`) manages the transaction and calls COMMIT or ROLLBACK.

8. **The comparison in record_decision() uses `hmac.compare_digest`** — wait, no: the signature comparison is in `check_token()`, not in `record_decision()`. The database UPDATE doesn't involve signature comparison.

Correction to assumption 8: **Only `check_token()` uses `hmac.compare_digest`** to compare signatures. `record_decision()` does a simple SQL UPDATE with no signature involved.
