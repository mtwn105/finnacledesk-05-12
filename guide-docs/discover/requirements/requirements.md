# Module 5: Requirements

## Goal

Fill in four functions in `links.py` to create and validate signed approval links and enforce "first click wins" for manager decisions. A manager opening an Approve or Reject link sees a confirm page; pressing Confirm records the decision exactly once, even if the manager clicks multiple times or if two clicks arrive simultaneously.

## Functional requirements

### FR1: Create HMAC-SHA256 signatures
`sign(payload, key)` creates the signature for a string payload using a secret key. It encodes the payload as UTF-8, computes HMAC-SHA256 with the key, and returns the result as 64 lowercase hexadecimal characters.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex` checks that `sign("EXP-0035.approve.1800172800", KEY)` returns the expected 64-character hex string, that different payloads and keys produce different signatures, and that the output contains only hex digits.

### FR2: Build signed tokens
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the output of `sign()` over the first three parts joined by dots.

**Test:** The test `test_a_good_link_works` checks that the token starts with `"EXP-0035.approve."`, has exactly three dots (four parts), and that `check_token()` accepts it.

### FR3: Validate token form and signature
`check_token(token, key, now)` validates a token and returns `(outcome, claim_id, decision)`. It strips leading/trailing whitespace, checks that the token has exactly four parts separated by dots, validates that the claim ID matches `EXP-\d+`, the decision is "approve" or "reject", the expiry is digits, and the signature is 64 lowercase hex characters. It recomputes the signature over the first three parts and compares it to the token's signature using `hmac.compare_digest()` (never `==`, to prevent timing attacks). If any check fails, it returns `("invalid", "", "")`. If the signature is valid but `now >= expires_at`, it returns `("expired", claim_id, decision)`. Otherwise it returns `("ok", claim_id, decision)`.

**Test:** The tests check that a good token returns "ok", a token with any single character changed returns "invalid", a token signed with a different key returns "invalid", badly formed tokens (empty, too few parts, wrong decision, non-digits in expiry, wrong signature length) return "invalid", and a token at or after its expiry returns "expired" with the claim ID and decision filled in.

### FR4: Record the first decision only
`record_decision(conn, claim_id, new_status)` records the manager's decision by running one guarded UPDATE: `SET status = new_status, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The UPDATE's row count says whether the row was changed: 1 means this click was first (return True), 0 means the claim was already decided and nothing changed (return False). The function does not commit; the caller (`approvals.decide()`) owns the transaction.

**Test:** The test `test_the_first_click_records_the_decision` checks that the first call returns True and updates the status and decided_by. The test `test_a_second_click_changes_nothing` checks that a second call with a different status returns False and leaves the first decision unchanged. The test `test_a_claim_that_is_not_waiting_is_never_changed` checks that a claim not in `manager_review` status is never changed.

## Guardrails

### G1: Signature comparison is constant-time
The signature comparison in `check_token()` uses `hmac.compare_digest()`, never `==`. This prevents a timing attack where the time taken to compare signatures reveals how many characters matched, allowing an attacker to forge a signature one character at a time.

**Enforced by:** Using `hmac.compare_digest()` for the comparison. The rule document and the module checklist require this explicitly.

**Test:** Code review during the checklist review; there is no automated test for timing-attack resistance, but the locked test file and the requirements make it clear that `==` is forbidden.

### G2: No race condition in decision recording
Two simultaneous clicks on different decisions (Approve and Reject, or Approve twice) cannot both succeed. The first click records its decision; the second sees that the status is no longer `manager_review` and returns False without changing anything.

**Enforced by:** The WHERE clause `status = 'manager_review'` in the UPDATE. The database atomically checks the condition and updates the row, so at most one click can change it from `manager_review` to something else. No separate SELECT is performed before the UPDATE, which would create a race window.

**Test:** The test `test_a_second_click_changes_nothing` checks that the second call returns False and leaves the status unchanged. While this test runs sequentially, the SQL pattern (single guarded UPDATE) is the standard solution for "first write wins" and is known to be safe under concurrent access.

### G3: No commit in record_decision()
`record_decision()` does not call `commit()` on the connection. The caller (`approvals.decide()`) manages the transaction: it begins a transaction, calls `record_decision()`, updates the `approval_requests` table, and then commits or rolls back. If `record_decision()` committed, the manager's decision would be recorded even if updating `approval_requests` failed, leaving the two tables inconsistent.

**Enforced by:** Not calling `conn.commit()` in the function. The rule document says "`record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction."

**Test:** Code review; `approvals.py` manages the transaction and will fail if `record_decision()` commits prematurely (the transaction would end, and subsequent statements would run in autocommit mode).

### G4: The secret key never leaves approvals.py
The key in `data/approval.key` is loaded only by `approvals.py` (in `_load_key()`) and passed as bytes to the functions in `links.py`. The functions never print, log, or write the key. The key file is in `.gitignore` and is never committed.

**Enforced by:** `links.py` receives the key as a parameter and uses it only for HMAC computation. The rule document says "Never print, log or commit the key." The Finish checklist checks that the key is not in staged files and that `.gitignore` covers it.

**Test:** The Finish checklist runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to check for keys in staged files (this pattern matches API keys; the approval key is binary so it won't match, but the check ensures we're not committing secrets). The checklist also runs `git check-ignore data/approval.key` to confirm it's ignored.

## Out of scope

- **Web pages and routing:** The manager's pages (`/manager`, `/approve`) are already implemented in `approval_pages.py`. This module only fills in the crypto and database functions.
- **Link expiry storage:** `approvals.py` stores each link's expiry in the `approval_requests` table and checks that the token's expiry matches what was stored. This module only validates that the token hasn't expired yet.
- **Claim creation and checks:** Earlier modules file claims and run checks. This module assumes claims are already in `manager_review` status.
- **Logging and error messages:** `approvals.py` logs the results. `links.py` has no logging.
