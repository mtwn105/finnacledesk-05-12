# Requirements: Module 3a - Employee Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. The tool enforces strict privacy: an employee sees only their own data, never another employee's claims.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns expense claims where the employee_id matches the asker_id from the request metadata. If the asker has no claims, return an empty JSON array `[]`.

**Test:** Call the tool as E017; verify it returns only EXP-0033. Call as E999 (unknown employee); verify it returns `[]`.

### FR2: Sort by expense date, newest first
Claims are sorted by expense_date in descending order (most recent expense first).

**Test:** Call the tool as E012; verify the result is `["EXP-0031", "EXP-0027"]` in that order (2026-12-02 before 2026-11-20).

### FR3: Return all fields from the CSV
Each claim includes all eight fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Dates stay as YYYY-MM-DD strings, amounts as integers (rupees).

**Test:** Check that E017's claim has all eight fields and expense_date equals "2026-12-07".

### FR4: Accept no input parameters
The tool has no input parameters. The asker's identity comes from the system (request metadata), never from the AI model's arguments.

**Test:** Check the tool's input schema has no properties field, so the model cannot specify an employee_id.

### FR5: Fail when asker is unknown
If the request has no asker_id in its metadata, the tool raises an error with a message containing the word "asker".

**Test:** Call the tool with no metadata; verify it returns an error and the message mentions "asker".

## Guardrails

**G1: Privacy isolation**
The tool reads asker_id from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. The model never sees or controls who is asking.

**Code enforcement:** Use `getattr()` with the exact attribute path. A Pydantic model with no fields validates the input, ensuring the model cannot pass an employee_id.

**G2: No data leakage through output**
The tool writes only to standard error for logging. Nothing prints to standard output, which would break the MCP protocol and could leak data.

**Code enforcement:** Use `logger.info()` for logging. Never use `print()`.

**G3: Explicit error on missing asker**
If `asker_id` is None, raise an error immediately with a clear message. Don't return empty results that could be confused with "no claims".

**Code enforcement:** Check `if asker_id is None: raise ValueError("Cannot determine who is asking")` before reading the CSV.

## How Each Requirement Will Be Tested

1. **FR1 tested by:** `test_an_employee_sees_only_their_own_claims` and `test_an_unknown_employee_gets_no_claims`
2. **FR2 tested by:** `test_claims_come_newest_first` checking the order for E012
3. **FR3 tested by:** `test_each_claim_has_the_described_fields` checking all eight fields
4. **FR4 tested by:** `test_the_tool_takes_no_inputs` checking the input schema
5. **FR5 tested by:** `test_a_call_with_no_asker_is_refused` checking the error response

**Integration test:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033. Run with `--as E012` and verify it lists only E012's claims.

**Code quality:** `uv run check.py` passes all checks.
