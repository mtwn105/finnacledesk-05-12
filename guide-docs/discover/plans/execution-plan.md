# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**What changes:**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` with no fields to validate that the tool accepts no parameters
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` with the Context parameter
- Inside the function:
  - Read asker_id from `ctx.request_context.meta` using `getattr()`
  - Raise ValueError if asker_id is None
  - Log the call with the asker_id to standard error
  - Read `data/expense_claims.csv` using csv.DictReader
  - Filter rows where employee_id matches asker_id
  - Sort the filtered claims by expense_date descending
  - Return as JSON array using `json.dumps()`

**What stays the same:**
- The existing `search_handbook` tool and its imports
- The `asker_id_from()` helper function (we'll use it)
- The MCP server initialization code

## Tests to Write

No new test files needed. The module provides `tests/test_module3a.py` which is locked and already complete. It tests:
- Tool existence
- Privacy (each employee sees only their own claims)
- Sorting (newest first by expense_date)
- Field presence (all eight CSV columns)
- No input parameters (empty schema)
- Error on missing asker

## Tests to Run

After implementation, run these in order:

1. **`uv run pytest tests/test_module3a.py`** - all seven tests must pass
2. **`uv run tools_check.py --as E017`** - should list only EXP-0033
3. **`uv run tools_check.py --as E012`** - should list only E012's two claims
4. **`uv run check.py`** - all checks must pass

## What We Will Not Do

- Not changing any other files (mcp_runtime.py, handler.py, test file all stay as-is)
- Not adding pandas or any new dependencies (using standard library csv module)
- Not building the agent that decides when to call this tool (that's part 3b)
- Not testing through the chat page UI (can't use the tool there until 3b is done)
- Not transforming or renaming any fields (return CSV data as-is)
- Not adding caching or optimization (read the CSV fresh each time)
