# Module 3a audit trail

## Start, 2026-12-06T05:22:51Z
**Student said:**
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code, tests, and data files. Created guide-docs structure.
**Decision:** Starting Module 3a from Requirements stage.

## Requirements, 2026-12-06T05:33:55Z
**Student said:** "i have given all the answers"
**Done:** Reviewed answers to six verification questions. Wrote requirements.md with five functional requirements and three guardrails.
**Decision:** Requirements approved with student's choices: all CSV fields returned, empty array for no claims, sort by expense_date descending, error message "Cannot determine who is asking", use csv.DictReader, follow search_handbook logging pattern.

## Execution Plan, 2026-12-06T05:35:12Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md specifying changes to server.py only, tests to run, and what we won't do.
**Decision:** Execution plan approved.

## Code Generation Plan, 2026-12-06T05:40:23Z
**Student said:** "apporved"
**Done:** Wrote code-generation-plan.md with 9 steps: imports, empty input model, tool function with docstring, asker validation, CSV reading, filtering and sorting, JSON return, test runs, and test report.
**Decision:** Code generation plan approved.

## Code and Test Run, 2026-12-06T05:43:27Z
**Student said:** "approved"
**Done:** Implemented get_my_expense_claims tool in server.py with empty input model, asker validation, CSV reading with DictReader, filtering by employee_id, sorting by expense_date descending, and JSON return. All tests pass: pytest (7 passed), tools_check for E017 (only EXP-0033), tools_check for E012 (only E012's claims), check.py (8/8 passed). Wrote test report.
**Decision:** Code and test run complete.

## Finish, 2026-12-06T05:53:07Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Updating guide-state.md and running key check on staged files.
**Decision:** Preparing to commit.
