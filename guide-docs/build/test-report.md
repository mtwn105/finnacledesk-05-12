# Test Report: Module 3b

## Unit Tests

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed in 16.95s

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Asus\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                             collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 16.95s =============================
```

**Tests covered:**
- Guard refuses another employee's ID (E012, e012, E013)
- Guard allows the asker's own ID or no ID
- Refused message makes no AI call and no tool call
- Agent calls tool then answers
- Steps are in chronological order (ai, tool, ai)
- Tokens are summed correctly (200, 40, 240)
- Agent stops after 4 AI calls
- Two messages in a row through the chat page route

## Manual Checks

### Check 1: Handbook question cites FIN-001
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS - Reply cites FIN-001 with meal limits by grade

```json
"reply": "Based on rule FIN-001, your meal limit per meal depends on your grade..."
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "score": 0.72
  }
]
```

### Check 2: Claims question mentions EXP-0033 only
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ PASS - Reply mentions only EXP-0033 (E017's claim)

```json
"reply": "Your last expense claim (EXP-0033) for ₹4,200 at The Bay Leaf, submitted on 2026-12-08, is currently **pending**."
```

### Check 3: Refused question shows no AI or tool call
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ PASS - Refused before AI call, steps show only `["refusal"]`

```
2026-12-06 13:06:27,396 - handler - INFO - Refused before any AI call: Access denied
{
  "steps": [
    {
      "kind": "refusal",
      "title": "Access denied",
      "detail": "You can only ask about your own expense claims."
    }
  ],
  "refusal": {
    "title": "Access denied",
    "reason": "You can only ask about your own expense claims."
  }
}
```

## Quality Checks

**Command:** `uv run check.py`

**Result:** ✓ PASS - All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Summary

All requirements are met:
- The guard refuses questions about other employees' claims before any AI call
- The agent uses a LangGraph StateGraph with model and tool nodes
- The agent stops after 4 AI calls maximum
- Steps are returned in chronological order
- All tests pass, including two messages through the chat route
