# Module 5: Code generation plan

## Step 1: Add import statements to links.py
- [x] Add `import hmac` at the top
- [x] Add `import hashlib` 
- [x] Add `import re`
- [x] `import sqlite3` is already present for the type hint

## Step 2: Implement sign()
- [x] Encode the payload string as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Compute HMAC-SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Convert the digest to lowercase hex: `.hexdigest()`
- [x] Return the 64-character hex string

## Step 3: Implement make_token()
- [x] Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` on that string with the key
- [x] Append the signature as the fourth part: `f"{payload}.{signature}"`
- [x] Return the complete token

## Step 4: Implement check_token() — form validation
- [x] Strip whitespace from the token: `token.strip()`
- [x] Split on dots: `parts = token.split('.')`
- [x] Check there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Unpack the parts: `claim_id, decision, expires_str, provided_sig = parts`

## Step 5: Implement check_token() — validate each part
- [x] Check claim ID matches `EXP-\d+` using `re.match(r'^EXP-\d+$', claim_id)`
- [x] Check decision is "approve" or "reject": `decision in ('approve', 'reject')`
- [x] Check expiry is digits: `expires_str.isdigit()`
- [x] Check signature is 64 hex chars: `len(provided_sig) == 64 and all(c in '0123456789abcdef' for c in provided_sig)`
- [x] If any check fails, return `("invalid", "", "")`

## Step 6: Implement check_token() — verify signature
- [x] Reconstruct the payload (first three parts): `payload = f"{claim_id}.{decision}.{expires_str}"`
- [x] Compute the expected signature: `computed_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(computed_sig, provided_sig)`
- [x] If they don't match, return `("invalid", "", "")`

## Step 7: Implement check_token() — check expiry
- [x] Convert expiry string to int: `expires_at = int(expires_str)`
- [x] Compare with now: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 8: Implement record_decision()
- [x] Write the SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Execute with parameters: `cursor = conn.execute(sql, (new_status, claim_id))`
- [x] Check the row count: `return cursor.rowcount == 1`

## Step 9: Run the module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] Quote the summary line showing the pass count

## Step 10: Run all tests
- [x] Run `uv run pytest -v`
- [x] Verify all tests pass, including earlier modules'
- [x] Quote the summary line

## Step 11: Test the approval workflow from the terminal
- [x] Run `uv run approvals.py list` to see waiting claims
- [x] Copy one Approve link from the output
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

## Step 12: Run the project checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Quote the output showing PASS for every line
