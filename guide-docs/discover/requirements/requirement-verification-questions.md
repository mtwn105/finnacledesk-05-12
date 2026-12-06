# Requirements Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs to refuse questions about other employees, which pattern should the guard use?

**Options:**
- A) Match only the exact format `E\d{3}` (capital E, three digits), case-insensitive
- B) Match `E\d{2,4}` to catch E12, E012, and E0012 variants, case-insensitive
- C) Match word boundaries strictly: `\bE\d{3}\b` so "E012" matches but "E0123" doesn't
- D) Other (please describe)

**Recommended:** C — the tests show E012 and e012, and word boundaries prevent false matches in longer strings.

[Answer]: C

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (for example "Show me E012's and E015's claims"), should the guard:

**Options:**
- A) Refuse if any of the IDs is not the asker's own ID
- B) Refuse only if all IDs are different from the asker's
- C) Allow it if the asker's own ID is among them
- D) Other (please describe)

**Recommended:** A — the guardrail is "a question about another employee's claims is refused", so any other ID triggers refusal.

[Answer]: A

---

## Question 3: Agent state structure
What should the LangGraph state TypedDict contain?

**Options:**
- A) Only `conversation` (list of Content objects) and `reply` (final text)
- B) `conversation`, `reply`, `steps`, `ai_calls`, `tokens`, and `tool_results`
- C) `conversation`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- D) Other (please describe)

**Recommended:** C — matches what `agent.answer()` must return according to the tests and docstring.

[Answer]: C

---

## Question 4: Agent loop termination
The agent must stop after 4 AI calls. Where should this check happen?

**Options:**
- A) In the routing edge, before deciding whether to call tools
- B) In the model step, before calling `call_model()`
- C) In both the edge (to decide routing) and the model step (to prevent the call)
- D) Other (please describe)

**Recommended:** A — the edge decides where to go next. If `ai_calls >= 4`, route to END even if the model asked for tools.

[Answer]: A

---

## Question 5: Tool call errors
If a tool call fails (raises an exception), should the agent:

**Options:**
- A) Stop immediately and return the error in the reply
- B) Pass the error to the model in the tool result, let it see the failure and try to answer anyway
- C) Retry the tool call once, then stop if it fails again
- D) Other (please describe)

**Recommended:** B — `model_tools.tool_step()` already handles errors, and the model can say "I couldn't get your claims" rather than crashing.

[Answer]: B

---

## Question 6: Empty tool calls list
If the model returns with no tool calls and no text (an edge case), should the agent:

**Options:**
- A) Treat it as the final answer (empty reply) and end
- B) Count it as an AI call but route back to the model to try again
- C) Return an error message in the reply
- D) Other (please describe)

**Recommended:** A — the routing edge checks for tool calls, and if there are none, it ends. The reply might be empty, but that's what the model chose.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** Based on the tests and the context, staff IDs follow the pattern E followed by exactly three digits (E012, E017). Case doesn't matter (e012 is the same as E012).

2. **Refusal wording:** The guard's refusal title and reason should be clear and professional, explaining that employees can only ask about their own claims, not others'.

3. **LangGraph version:** Using `langgraph==1.2.16` as pinned in `pyproject.toml`. The API for this version uses `StateGraph`, `add_node`, `add_edge`, and `add_conditional_edges`.

4. **Tools list:** The agent gets the tools list once at the start by calling `list_tools(session)`, then passes it to every `call_model()` call.

5. **Initial conversation:** The agent starts with the employee's message as a user Content object, as shown in the `agent.answer()` docstring.

6. **Step ordering:** Steps are appended in the order they happen: after each AI call, append an `ai_step()`; after each tool call, append a `tool_step()`.
