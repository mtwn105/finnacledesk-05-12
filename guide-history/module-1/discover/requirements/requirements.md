# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini()` function so FinnacleDesk can send employee questions to Google's Gemini AI model and receive answers with accurate cost tracking. The function must handle temporary failures gracefully by retrying, and must report the real token counts that Gemini charges so LangSmith can track costs correctly.

## Functional Requirements

### FR1: Send question and system instruction to Gemini
The function accepts two parameters: `message_text` (the employee's question) and `system_instruction` (the desk's role and behavior). It creates a Gemini client using the API key from the `.env` file, then calls `generate_content()` with the model name, message text, and system instruction wrapped in a `GenerateContentConfig`.

**Test:** The test suite checks that `MODEL_NAME`, the message text, and the system instruction are all passed to the Gemini API in the correct format.

### FR2: Return answer with real token counts
The function extracts Gemini's reply text from the response (or an empty string if none) and reads three token counts from `usage_metadata`: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. These exact numbers are returned in a dict with keys `reply`, `usage_metadata` (containing `input_tokens`, `output_tokens`, `total_tokens`), and `duration`. If token counts are missing, they default to 0.

**Test:** The test suite verifies that returned token counts match the response's `usage_metadata` exactly, never estimated values.

### FR3: Retry failed calls automatically
If the Gemini call fails for any reason (network error, 503 overload, rate limit), the function waits briefly and tries again. It makes at most 3 attempts total, with exponentially increasing wait times between retries (minimum 1 second, maximum 4 seconds). If all 3 attempts fail, it raises `GeminiAPIError` with the message "Failed to reach Gemini after 3 attempts".

**Test:** The test suite simulates API failures and verifies that exactly 3 attempts are made before giving up. It also checks that a single failure followed by success requires only 2 attempts.

### FR4: Measure total call duration
The function measures time from when it starts until it returns, including all retry attempts and wait periods. This total duration in seconds is returned in the `duration` field.

**Test:** The test suite checks that the returned duration is a number greater than or equal to zero.

## Guardrails

### GR1: API key never exposed
The API key is read from the environment variable `GEMINI_API_KEY` only. The key is never logged, printed to the console, or written to any file. This prevents accidental exposure in logs, error messages, or version control.

**Enforcement:** The function uses `os.getenv("GEMINI_API_KEY")` to read the key directly into the client constructor. No logging statements or error messages include the key value.

**Test:** Manual review of the code confirms no print, log, or write statements contain the key. The module checklist includes a grep command to verify no keys are staged for commit.

### GR2: LangSmith tracing not broken
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. This decorator sends each call to LangSmith with metadata including the model name, token counts, and calculated cost. The function must return a dict containing a `usage_metadata` key so LangSmith can read the token counts.

**Enforcement:** The `@traceable` line in `gemini_client.py` is not modified. The function returns a properly structured dict.

**Test:** The test suite checks the returned dict structure. Manual verification in LangSmith dashboard confirms traces appear with correct token counts.

## Out of Scope

- Conversation history (Module 3 will add multi-turn conversations)
- Image input support
- Streaming responses
- Custom retry strategies or timeout configuration
- Caching or rate limiting
