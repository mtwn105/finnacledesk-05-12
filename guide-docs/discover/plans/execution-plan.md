# Module 5: Execution plan

## Files to change

### links.py
Fill in the four empty functions:

1. **`sign(payload, key)`** — Compute HMAC-SHA256 of the payload (encoded as UTF-8) using the key, return as 64 lowercase hex characters.

2. **`make_token(claim_id, decision, expires_at, key)`** — Join the first three parts with dots, call `sign()` on that string, append the signature as the fourth part.

3. **`check_token(token, key, now)`** — Strip whitespace, split on dots, validate that there are exactly four parts, check the form of each part (claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars), recompute the signature over the first three parts, compare using `hmac.compare_digest()`, check expiry. Return `("invalid", "", "")`, `("expired", claim_id, decision)`, or `("ok", claim_id, decision)`.

4. **`record_decision(conn, claim_id, new_status)`** — Execute one UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`, setting `status` to `new_status` and `decided_by` to `'manager'`. Return True if `cursor.rowcount == 1`, else False. Don't commit.

## Tests to run

1. **`uv run pytest tests/test_module5.py`** — The locked test file that checks all four functions.

2. **`uv run pytest`** — All tests, including earlier modules', to ensure nothing broke.

3. **`uv run approvals.py list`** — Confirm that a waiting claim (Sneha's RC-10, filed in Module 4) has Approve and Reject links.

4. **`uv run approvals.py decide "<approve link>"`** — Confirm it prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. **`uv run check.py`** — The project's lint and format checks.

## What I will not do

- **Change any given files** — `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` stay as they are.
- **Add logging** — `links.py` has no logger; `approvals.py` logs the results.
- **Validate the claim ID against the database** — `check_token()` only checks the token's form and signature. `approvals.check_token()` (the wrapper) checks that the expiry matches what's stored for that claim.
- **Handle transaction logic** — `record_decision()` runs inside a transaction that `approvals.decide()` manages; it doesn't begin, commit, or roll back.
- **Create web pages or routes** — The manager's pages are already in `approval_pages.py`.

## Notes

- **Import statements:** `links.py` will need `import hmac`, `import hashlib`, `import re`, and `import sqlite3` (already imported for the type hint).
- **Regex pattern:** Use `re.match(r'^EXP-\d+$', claim_id)` to check the claim ID format.
- **Signature comparison:** `hmac.compare_digest(computed_signature, provided_signature)` returns True if they match.
- **Row count:** After `cursor = conn.execute(...)`, check `cursor.rowcount` to see how many rows were updated.
