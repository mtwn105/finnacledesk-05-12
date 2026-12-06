"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state: conversation history, reply, steps, counters, and tool results."""
    conversation: list  # Content objects
    reply: str
    steps: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list
    tools: list
    asker_id: str


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the tools list from the MCP server
    tools = await list_tools(session)
    
    # Initialize the conversation with the employee's message
    initial_conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Define the model node (closure to access session)
    async def model_node(state: State) -> State:
        """Call the AI model with the current conversation and tools."""
        result = await call_model(state["conversation"], state["tools"])
        
        # Increment AI call counter
        ai_calls = state["ai_calls"] + 1
        
        # Append AI step
        steps = state["steps"] + [ai_step(ai_calls, result)]
        
        # Add usage metadata
        usage = result["usage_metadata"]
        input_tokens = state["input_tokens"] + usage["input_tokens"]
        output_tokens = state["output_tokens"] + usage["output_tokens"]
        total_tokens = state["total_tokens"] + usage["total_tokens"]
        
        # Append model's Content to conversation
        conversation = state["conversation"] + [result["content"]]
        
        # Extract reply text
        reply = result["text"]
        
        return {
            **state,
            "conversation": conversation,
            "reply": reply,
            "steps": steps,
            "ai_calls": ai_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }
    
    # Define the tool node (closure to access session)
    async def tool_node(state: State) -> State:
        """Call the tools requested by the model."""
        # Get the last Content (model's reply) from conversation
        last_content = state["conversation"][-1]
        
        # Extract tool calls from the model's reply
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Call each tool
        calls_and_results = []
        steps = state["steps"].copy()
        tool_results = state["tool_results"].copy()
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, state["asker_id"])
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            # Append tool step
            steps.append(tool_step(call.name, result, seconds))
            
            # Append tool result
            if not isinstance(result, Exception):
                tool_results.append({"name": call.name, "data": result})
            
            # Store for tool_reply
            calls_and_results.append((call, result))
        
        # Build tool reply message
        tool_reply_content = tool_reply(calls_and_results)
        
        # Append to conversation
        conversation = state["conversation"] + [tool_reply_content]
        
        return {
            **state,
            "conversation": conversation,
            "steps": steps,
            "tool_results": tool_results,
        }
    
    # Define the routing edge
    def should_continue(state: State) -> str:
        """Decide whether to continue to tools or end."""
        # Stop if we've reached the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts if hasattr(part, 'function_call'))
        
        return "tools" if has_tool_calls else END
    
    # Build the graph
    builder = StateGraph(State)
    builder.add_node("model", model_node)
    builder.add_node("tools", tool_node)
    builder.set_entry_point("model")
    builder.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    builder.add_edge("tools", "model")
    
    graph = builder.compile()
    
    # Initial state
    initial_state: State = {
        "conversation": initial_conversation,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tools": tools,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await graph.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
