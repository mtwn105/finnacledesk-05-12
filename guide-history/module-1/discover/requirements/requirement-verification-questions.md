# Requirements Verification Questions - Module 1

Please answer each question by filling in the `[Answer]:` line below it.

## Question 1: Retry decorator placement
When implementing the retry logic with tenacity, where should the `@retry` decorator go?

**Options:**
- A) On a separate inner function that only does the API call
- B) Directly on `call_gemini()` itself
- C) On a wrapper function outside `call_gemini()`
- D) Other (please describe)

**Recommended:** B - Directly on `call_gemini()` itself, because the function already tracks duration and must include retry time.

[Answer]: B

---

## Question 2: Empty response handling
If Gemini returns a response but with no text content (empty string), should we:

**Options:**
- A) Raise an error and retry
- B) Return the empty string as a valid reply
- C) Raise GeminiAPIError immediately
- D) Other (please describe)

**Recommended:** B - Return the empty string as valid, because the response itself succeeded and `handler.py` already checks for empty messages.

[Answer]: B

---

## Question 3: Token count missing
If the response's `usage_metadata` is missing or has `None` values for token counts, should we:

**Options:**
- A) Set them to 0 and continue
- B) Raise an error and retry
- C) Log a warning and use 0
- D) Other (please describe)

**Recommended:** A - Set them to 0 and continue, because this is a data reporting issue, not a call failure.

[Answer]: A

---

## Question 4: Duration measurement
The function must return how long the call took. Should this duration include:

**Options:**
- A) Only the final successful API call time
- B) All retry attempts combined
- C) Time from function start to return, including retries and waiting
- D) Other (please describe)

**Recommended:** C - Total time including retries, because that's the real cost to the user waiting for an answer.

[Answer]: C

---

## Question 5: Which exceptions to retry
Which exceptions should trigger a retry?

**Options:**
- A) Only network errors (connection, timeout)
- B) All exceptions from the Gemini call
- C) Any RuntimeError or subclass
- D) Other (please describe)

**Recommended:** B - All exceptions, because Gemini can fail for many reasons (503 overload, network issues, rate limits) and all deserve a retry.

[Answer]: B

---

## Question 6: Error message format
When all retries fail and we raise `GeminiAPIError`, what should the message say?

**Options:**
- A) The original exception message from the last attempt
- B) A generic message like "Gemini unavailable after 3 attempts"
- C) A message with both attempt count and original error
- D) Other (please describe)

**Recommended:** C - Include both, like "Gemini call failed after 3 attempts: [original error]", so logs show what went wrong.

[Answer]: D. A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings.

---

## Assumptions

I'm assuming:
1. The `@traceable` decorator from LangSmith reads the `usage_metadata` key from the returned dict automatically
2. The function should catch and wrap all exceptions, not let them bubble up raw
3. We don't need to validate the system_instruction or message_text parameters (caller handles that)
4. The tenacity retry decorator will work with the `@traceable` decorator above it
