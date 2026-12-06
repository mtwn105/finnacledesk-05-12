# Code Generation Plan: Module 3b

## Step 1: Implement the guard in `guard.py`
- [x] Import `re` module at the top
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)` to extract all staff IDs
  - [x] Convert found IDs and asker_id to uppercase for comparison
  - [x] Check if any found ID doesn't match the asker's ID
  - [x] If mismatch found, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
  - [x] Otherwise return `None`

## Step 2: Set up the agent structure in `agent.py`
- [x] Import required modules: `time`, `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph
- [x] Import `model_tools` helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `State` TypedDict with these fields:
  - [x] `conversation`: list (Content objects)
  - [x] `reply`: str
  - [x] `steps`: list
  - [x] `ai_calls`: int
  - [x] `input_tokens`: int
  - [x] `output_tokens`: int
  - [x] `total_tokens`: int
  - [x] `tool_results`: list
  - [x] `tools`: list
  - [x] `asker_id`: str

## Step 3: Implement the model node
- [x] Define `async def model_node(state: State) -> State`:
  - [x] Call `await call_model(state["conversation"], state["tools"])`
  - [x] Increment `ai_calls` counter
  - [x] Append `ai_step(ai_calls, result)` to steps
  - [x] Add usage metadata to token counters
  - [x] Append result's Content to conversation
  - [x] Extract text from result and set as reply
  - [x] Return updated state

## Step 4: Implement the tool node
- [x] Define `async def tool_node(state: State) -> State`:
  - [x] Get the last Content (model's reply) from conversation
  - [x] Extract tool calls from that Content's parts
  - [x] For each tool call:
    - [x] Record start time
    - [x] Try calling `await call_tool(session, call.name, call.args, state["asker_id"])`
    - [x] Catch exceptions and store them as the result
    - [x] Record end time
    - [x] Append `tool_step(call.name, result, seconds)` to steps
    - [x] Append `{"name": call.name, "data": result}` to tool_results
  - [x] Build tool reply message with `tool_reply(calls_and_results)`
  - [x] Append that Content to conversation
  - [x] Return updated state

## Step 5: Implement the routing edge
- [x] Define `def should_continue(state: State) -> str`:
  - [x] If `ai_calls >= MAX_AI_CALLS`, return `END`
  - [x] Get last Content from conversation (model's reply)
  - [x] Check if it has any tool calls in its parts
  - [x] If tool calls exist, return `"tools"`
  - [x] Otherwise return `END`

## Step 6: Build and invoke the graph
- [x] In `answer(session, text, asker_id)`:
  - [x] Get tools list: `await list_tools(session)`
  - [x] Create initial conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] Build initial state dict with all fields initialized
  - [x] Create `StateGraph(State)`
  - [x] Add nodes: `add_node("model", model_node)` and `add_node("tools", tool_node)`
  - [x] Set entry point: `set_entry_point("model")`
  - [x] Add conditional edge from model: `add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
  - [x] Add edge from tools back to model: `add_edge("tools", "model")`
  - [x] Compile graph: `graph = builder.compile()`
  - [x] Invoke: `final_state = await graph.ainvoke(initial_state)`
  - [x] Return dict with reply, steps, ai_calls, tokens, and tool_results from final_state

## Step 7: Fix the tool node to access session
- [x] Realize that tool_node needs access to the MCP session but StateGraph nodes only get state
- [x] Restructure: define `tool_node` as a closure inside `answer()` so it can access `session`
- [x] Or pass session in state (but that requires JSON serialization, which ClientSession doesn't support)
- [x] Use closure approach: define both nodes inside `answer()` where `session` is in scope
