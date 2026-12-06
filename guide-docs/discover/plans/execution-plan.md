# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex `re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)` to find all staff IDs in the message
- Compare each found ID (uppercased) against the asker's ID (uppercased)
- If any ID doesn't match the asker's, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a `State` TypedDict with: `conversation` (list of Content), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `tools` (list), `asker_id` (str)
- Create a `StateGraph` with two nodes: `model_node` and `tool_node`
- **model_node:** calls `call_model(state["conversation"], state["tools"])`, appends the AI step, increments counters, appends the model's Content to conversation, extracts the reply text
- **tool_node:** calls each tool from the last model reply, appends tool steps and results, appends tool_reply() to conversation
- **routing edge:** from model_node, go to tool_node if there are tool calls and `ai_calls < MAX_AI_CALLS`, otherwise go to END
- Set entry point to model_node, compile the graph, and invoke it with initial state

## Tests to Run

1. `uv run pytest tests/test_module3b.py` — all 7 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should refuse with no AI or tool call
5. `uv run check.py` — formatting and linting checks

## What We Will Not Do

- **Conversation memory:** The full build keeps past messages in the conversation; this module starts fresh each time
- **Questions back to the user:** The full build can ask clarifying questions; this module answers in one loop
- **YAML allow-list:** The full build has a list of safe topics; this module only checks staff IDs
- **Streaming responses:** The full build streams tokens as they arrive; this module returns the full reply
- **Custom tools beyond MCP:** The agent uses only what the MCP server provides
