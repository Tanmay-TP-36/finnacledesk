# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module at the top
- [x] Define regex pattern `STAFF_ID = re.compile(r'\bE\d{3}\b', re.IGNORECASE)` as a module constant
- [x] In `refusal_for()`, use `STAFF_ID.findall(text)` to find all staff IDs in the message
- [x] Convert asker_id to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) does not match asker_id, return `{"title": "Privacy policy", "reason": "Staff may not view other staff member's expense claims"}`
- [x] If no other employee IDs found, return None

## Step 2: Import required modules in agent.py
- [x] Add imports: `import time`, `from typing import TypedDict`, `from langgraph.graph import StateGraph, START, END`
- [x] Import from model_tools: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import types from google.genai (already imported, verify it's there)

## Step 3: Define the State TypedDict in agent.py
- [x] Create class `AgentState(TypedDict)` with fields:
  - conversation: list (holds Content objects)
  - reply: str (the final text answer)
  - steps: list (the "What I did" lines)
  - ai_calls: int (count of AI calls)
  - input_tokens: int (summed input tokens)
  - output_tokens: int (summed output tokens)
  - total_tokens: int (summed total tokens)
  - tool_results: list (each tool result as dict)

## Step 4: Implement model_step function in agent.py
- [x] Define `async def model_step(state: AgentState, session: ClientSession) -> AgentState`
- [x] Get tools list: `tools = await list_tools(session)`
- [x] Call model: `result = await call_model(state["conversation"], tools)`
- [x] Increment ai_calls
- [x] Append result["content"] to conversation
- [x] If result["text"] is not empty, set reply to result["text"]
- [x] Append ai_step to steps: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] Accumulate tokens from result["usage_metadata"]
- [x] Return state

## Step 5: Implement tool_step function in agent.py
- [x] Define `async def tool_step(state: AgentState, session: ClientSession, asker_id: str) -> AgentState`
- [x] Get the last conversation item (the model's response with tool calls)
- [x] Extract tool_calls from it
- [x] Create empty list for calls_and_results
- [x] For each tool call:
  - Start timer
  - Call tool: `result = await call_tool(session, call.name, call.args, asker_id)`
  - Calculate seconds
  - Append to tool_results: `{"name": call.name, "data": result}`
  - Append to steps: `tool_step(call.name, result, seconds)`
  - Append to calls_and_results: `(call, result)`
- [x] Create tool reply message: `reply_msg = tool_reply(calls_and_results)`
- [x] Append reply_msg to conversation
- [x] Return state

## Step 6: Implement routing function in agent.py
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Get the last conversation item
- [x] Check if it has tool_calls (get parts, check for function_call)
- [x] If tool_calls exist and state["ai_calls"] < MAX_AI_CALLS, return "tool_step"
- [x] Otherwise return END

## Step 7: Build and invoke the graph in answer()
- [x] Create StateGraph: `graph = StateGraph(AgentState)`
- [x] Add model_step node with lambda that passes session: `graph.add_node("model_step", lambda s: await model_step(s, session))`
- [x] Add tool_step node with lambda that passes session and asker_id: `graph.add_node("tool_step", lambda s: await tool_step(s, session, asker_id))`
- [x] Add edge from START to "model_step"
- [x] Add conditional edge from "model_step" with route_after_model
- [x] Add edge from "tool_step" to "model_step"
- [x] Compile graph: `app = graph.compile()`
- [x] Create initial state with user message: `initial_state = {...}` (all fields initialized)
- [x] Invoke graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with reply, steps, ai_calls, tokens, and tool_results from final_state

## Step 8: Run the locked tests
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass

## Step 9: Run end-to-end tests with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify it is refused with no AI or tool steps

## Step 10: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass
