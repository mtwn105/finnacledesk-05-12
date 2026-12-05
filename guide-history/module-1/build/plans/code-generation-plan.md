# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Add retry decorator to `call_gemini()`
- [x] Import `retry` from tenacity at the top (already imported, verify)
- [x] Add `@retry` decorator directly above the function definition (below `@traceable`)
- [x] Configure with `stop_after_attempt(3)` - maximum 3 attempts total
- [x] Configure with `wait_exponential(multiplier=1, min=1, max=4)` - wait grows from 1s to 4s

**Why**: The retry decorator handles all exception types automatically and waits longer between each attempt, giving Gemini time to recover from temporary issues like overload.

### Step 2: Set up timing to measure total duration
- [x] Record start time at the beginning of the function using `time.time()`
- [x] This timing captures the full duration including retries and waits

**Why**: We measure from function entry so the duration includes all retry attempts and wait periods, showing the real cost to users.

### Step 3: Create Gemini client and call the API
- [x] Create client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create config with `types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Store the response object

**Why**: This follows the exact pattern specified in the module rules, using the official google-genai library structure.

### Step 4: Extract reply text from response
- [x] Get reply text with `response.text`
- [x] Handle case where text might be missing or None by defaulting to empty string `""`

**Why**: Gemini might return a response with no text in edge cases; we treat this as valid per the requirements (FR2).

### Step 5: Extract token counts from usage_metadata
- [x] Access `response.usage_metadata`
- [x] Read `prompt_token_count` as input tokens
- [x] Read `candidates_token_count` as output tokens
- [x] Read `total_token_count` as total tokens
- [x] If any count is None or missing, default to 0

**Why**: These are the real counts Gemini charges for, and LangSmith needs them to calculate cost. Defaulting to 0 handles edge cases gracefully.

### Step 6: Calculate duration
- [x] Record end time using `time.time()`
- [x] Calculate duration as `end_time - start_time`

**Why**: This gives the total elapsed time including all API calls, retries, and waits.

### Step 7: Build and return result dictionary
- [x] Create dict with key `reply` containing the extracted text
- [x] Create nested dict for `usage_metadata` with keys: `input_tokens`, `output_tokens`, `total_tokens`
- [x] Add `duration` with the calculated time in seconds
- [x] Return the complete dict

**Why**: This structure matches what `handler.py` expects and what `@traceable` needs for LangSmith reporting.

### Step 8: Wrap retry exhaustion in GeminiAPIError
- [x] Catch the case when all retries are exhausted
- [x] Raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why**: The retry decorator will make 3 attempts automatically. If all fail, we need to convert that into our custom error that `handler.py` knows how to handle.

**Note**: Tenacity's `@retry` decorator already handles the retry logic, so we don't need explicit try/except blocks inside the function for retrying. We only need to let exceptions propagate so the decorator can retry them, and handle the final failure case.

## Files Modified

- `gemini_client.py`: Replace the `raise NotImplementedError(...)` line with the implementation

## Verification After Each Step

After completing all steps:
1. Run `uv run pytest tests/test_module1.py` to verify correctness with fake Gemini
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real Gemini
3. Run `uv run check.py` to verify full integration
