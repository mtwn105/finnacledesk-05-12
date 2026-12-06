# Requirements: Module 3b — The Guard and the Agent

## Goal
Add two guardrails to FinnacleDesk: refuse questions about other employees' claims before any AI call, and limit the agent to 4 AI calls per message to prevent runaway loops.

## Functional Requirements

### FR1: Guard refuses questions about other employees
The guard (`guard.refusal_for(text, asker_id)`) scans the message for staff IDs using the pattern `\bE\d{3}\b` (case-insensitive). If the message names any staff ID other than the asker's own, return a refusal dict with a title and reason. Otherwise return None to let the message proceed.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 is refused, and `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "Show me E017's claims" from E017 is allowed.

### FR2: Agent loop with model and tool steps
The agent (`agent.answer(session, text, asker_id)`) is a LangGraph StateGraph with two nodes: a model step that calls the AI, and a tool step that calls the requested MCP tools. A routing edge sends the work back to the model after tool calls, or ends it when the model gives a text answer or when 4 AI calls have been made.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls (one to request the tool, one to answer), calls the tool, and returns the reply.

### FR3: Steps in chronological order
The agent returns its steps in the order they happened: AI call 1, tool calls from that request, AI call 2, tool calls from that request, and so on.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the steps are `["ai", "tool", "ai"]` for a one-tool conversation.

### FR4: Token usage summed across AI calls
The agent sums `input_tokens`, `output_tokens`, and `total_tokens` from all AI calls and returns them.

**Test:** `test_the_tokens_are_added_up` checks that two AI calls with 100 input and 20 output each return 200, 40, 240.

### FR5: Tool errors passed to the model
If a tool call raises an exception, the tool step catches it and passes it to the model in the tool result. The model sees the error and can answer "I couldn't get your claims" rather than crashing.

**Test:** Implicit in the agent's resilience; `model_tools.tool_step()` already formats errors.

## Guardrails

### GR1: No AI call for refused messages
A message that names another employee's staff ID is refused in `guard.refusal_for()` before `agent.answer()` runs. The refusal is enforced in code: the guard does a pattern match and returns a refusal dict, so nothing about the other employee ever reaches the AI model.

**How enforced:** `handler.py` calls `guard.refusal_for()` first, and if it returns a refusal, `handler.handle()` returns immediately with a refusal response (no AI call, no tool call).

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count is 0 for a refused message, and the steps contain only `["refusal"]`.

### GR2: Maximum 4 AI calls per message
The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` (4) before deciding where to go next. If the limit is reached, the edge routes to END even if the model asked for tools. This prevents a confused model from looping and spending money.

**How enforced:** The routing function returns END when `ai_calls >= 4`, and the model step increments `ai_calls` after each call, so the agent stops after exactly 4 AI calls.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times, and checks that `model.calls <= 4` and `result["ai_calls"] <= 4`.

## Testing Strategy

- **Unit tests:** `tests/test_module3b.py` covers the guard's pattern matching, the agent's loop, step ordering, token summing, and the 4-call limit.
- **Integration test:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages through the FastAPI route to check that each message gets its own MCP connection.
- **Manual checks:** Run `ask.py` to verify that a handbook question cites rules, a claims question mentions the right claim ID, and a refused question shows no AI or tool call.
- **Quality check:** `uv run check.py` runs formatting and linting checks.
