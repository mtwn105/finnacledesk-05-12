# Code Generation Plan: Module 3a

## Steps

### 1. Add imports to server.py
- [x] Add `import csv` at the top with other imports
- [x] Add `from pathlib import Path` for file path handling

### 2. Define the empty input model
- [x] Create `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
- [x] Leave the class body empty (using `pass`) so it accepts no fields
- [x] Add a docstring: "No inputs: the asker comes from request metadata, never from the model."

### 3. Create the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Write docstring for the AI model describing:
  - What it returns (JSON array of the employee's expense claims)
  - Each field and its format (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees, status, decided_by, submitted_on)
  - That it takes no input
  - That claims are sorted newest first by expense_date

### 4. Read and validate the asker
- [x] Get asker_id using `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if asker_id is None and raise `ValueError("Cannot determine who is asking")` if so
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

### 5. Read the CSV file
- [x] Build the file path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with UTF-8 encoding
- [x] Create a `csv.DictReader` to read rows as dictionaries

### 6. Filter and sort claims
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching claims into a list
- [x] Sort the list by `expense_date` in descending order using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

### 7. Return as JSON
- [x] Use `json.dumps(sorted_claims, ensure_ascii=False)` to return the result
- [x] The function returns a string (JSON format), matching the return type annotation

### 8. Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it shows only E012's claims
- [x] Run `uv run check.py` and verify all checks pass

### 9. Write test report
- [x] Create a short test report with the real output from each test command
