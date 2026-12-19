"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content
    reply: str
    steps: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list


async def run_model_step(state: AgentState, session: ClientSession) -> AgentState:
    """Call the model with the current conversation and available tools."""
    tools = await model_tools.list_tools(session)
    result = await model_tools.call_model(state["conversation"], tools)
    
    state["ai_calls"] += 1
    state["conversation"].append(result["content"])
    
    if result["text"]:
        state["reply"] = result["text"]
    
    state["steps"].append(model_tools.ai_step(state["ai_calls"], result))
    
    # Accumulate tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    return state


async def run_tool_step(state: AgentState, session: ClientSession, asker_id: str) -> AgentState:
    """Call the tools the model requested and add results to conversation."""
    # Get the last conversation item (the model's response with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await model_tools.call_tool(session, call.name, call.args, asker_id)
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        state["tool_results"].append({"name": call.name, "data": result})
        state["steps"].append(model_tools.tool_step(call.name, result, seconds))
        calls_and_results.append((call, result))
    
    # Add tool results to conversation
    reply_msg = model_tools.tool_reply(calls_and_results)
    state["conversation"].append(reply_msg)
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide whether to call tools or end after the model step."""
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
    
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    return END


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
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Create node functions that have access to session and asker_id
    async def model_node(state: AgentState) -> AgentState:
        return await run_model_step(state, session)
    
    async def tool_node(state: AgentState) -> AgentState:
        return await run_tool_step(state, session, asker_id)
    
    graph.add_node("model_step", model_node)
    graph.add_node("tool_step", tool_node)
    
    # Add edges
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", route_after_model, {"tool_step": "tool_step", END: END})
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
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
