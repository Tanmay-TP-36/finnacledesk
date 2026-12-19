# Execution Plan: Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex `re.compile(r'\bE\d{3}\b', re.IGNORECASE)` to find all staff IDs in the text
- If any found ID does not match the asker_id (case-insensitive comparison), return a refusal dict with title and reason
- Otherwise return None

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, START, END`
- Import TypedDict for state structure
- Define the state as a TypedDict with: conversation (list of Content), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- Create a StateGraph with the state
- Add two nodes: `model_step` and `tool_step`
- Add edge from START to model_step
- Add conditional edge from model_step that checks if tools were requested and ai_calls < MAX_AI_CALLS
- Add edge from tool_step back to model_step
- Compile and invoke the graph with initial state

**model_step function:**
- Get tools from `list_tools(session)`
- Call `call_model(state["conversation"], tools)`
- Increment ai_calls
- Add result["content"] to conversation
- If result["text"]: set reply to result["text"]
- Append `ai_step(ai_calls, result)` to steps
- Accumulate tokens

**tool_step function:**
- For each tool call in the last model response:
  - Call `call_tool(session, name, arguments, asker_id)`
  - Append tool result to tool_results list
  - Append `tool_step(name, result, seconds)` to steps
- Create tool_reply message from all calls and results
- Append tool_reply to conversation

**routing function:**
- If the last conversation item has tool calls and ai_calls < MAX_AI_CALLS: return "tool_step"
- Otherwise: return END

## Tests to write

No new test files needed. The locked test file `tests/test_module3b.py` already has all the tests:
- Guard refuses other employee IDs (parametrized test)
- Guard allows no ID or asker's own ID (parametrized test)
- Refused message makes no AI call
- Agent calls tool then answers
- Steps are in order
- Tokens are summed
- Agent stops after 4 AI calls
- Two messages through chat route

## What we will not do

Following the module's scope, we will not add:
- Conversation memory across messages (the full build has this)
- Questions back to the user when information is missing (the full build has this)
- A YAML allow-list of which tools employees can use (the full build has this)
- Error handling beyond what the given files already provide
- Logging beyond what handler.py already does

## Order of work

1. Implement `guard.refusal_for()` in guard.py
2. Implement `agent.answer()` in agent.py with:
   - State TypedDict definition
   - model_step function
   - tool_step function
   - routing function
   - Graph construction and invocation
3. Run the locked tests
4. Run the end-to-end tests with ask.py
5. Run check.py

This is one unit of work (two small functions), completed in one session.
