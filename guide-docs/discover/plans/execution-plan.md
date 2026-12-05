# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**Current state:** The file contains all imports, `MODEL_NAME`, `GeminiAPIError` class, and the `@traceable` decorator above `call_gemini()`. The function body currently raises `NotImplementedError`.

**Changes:** Fill the body of `call_gemini()` with:
- Timing logic to measure total duration
- Retry decorator from tenacity with 3 attempts and exponential backoff
- Create Gemini client with API key from environment
- Call `generate_content()` with model, message, and system instruction
- Extract reply text and token counts from response
- Return dict with reply, usage_metadata, and duration
- Wrap retry exhaustion in `GeminiAPIError`

**Why this file:** This is the only application file that needs changes per the module requirements.

## Tests to Run

### 1. `uv run pytest tests/test_module1.py`
Runs the locked test suite with a fake Gemini client. Tests verify:
- Correct parameters sent to Gemini API
- Real token counts returned (not made up)
- Retry logic (1 failure retries, 3+ failures raise error)
- Duration is returned as a number

Expected: All tests pass except the `@pytest.mark.live` test (skipped without RUN_LIVE=1).

### 2. `uv run ask.py "What is FinnacleDesk?" --as E012`
Tests the full integration through the CLI tool, calling the real Gemini API.

Expected: JSON response with a reply and usage showing real token counts > 0.

### 3. `uv run check.py`
Runs all setup verification checks including calling Gemini API and the chat endpoint.

Expected: All checks pass (7/7).

## What We Will Not Do

- **Do not modify** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` directory, or `tests/test_module1.py` (all given and locked)
- **Do not modify** imports, `MODEL_NAME`, `GeminiAPIError`, or the `@traceable` decorator in `gemini_client.py`
- **Do not add** conversation history support (Module 3)
- **Do not add** image input support
- **Do not add** custom timeout configuration or caching
- **Do not create** additional test files unless we find a gap in coverage during implementation

## Work Units

This is one unit of work:
1. Implement `call_gemini()` function body in `gemini_client.py`
2. Run all three test commands to verify correctness
3. Fix any failures discovered during testing
