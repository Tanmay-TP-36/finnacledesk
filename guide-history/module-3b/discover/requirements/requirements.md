# Requirements: Module 3b - Guard and Agent

## Goal
Add a privacy guard and an AI agent loop to FinnacleDesk. The guard blocks questions about other employees' claims before any AI call happens. The agent runs a small loop where the AI model chooses which tools to call, the desk calls them, and the model answers from the results.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard must refuse any message that names a staff ID (like E012 or e012) other than the asker's own ID, and it must refuse before any AI call or tool call happens.

**How it works:** `guard.refusal_for(text, asker_id)` searches the message text for staff IDs using a case-insensitive regex pattern `\bE\d{3}\b`. If it finds an ID that is not the asker's own, it returns `{"title": "...", "reason": "..."}`. If the message names no ID, or only the asker's own ID, it returns None and the message goes on to the agent.

**Test:** Send "Show me E012's claims" as E017. The response must have a refusal step and no ai or tool steps. Send "What is the status of my last claim?" as E017; it must not be refused.

### FR2: Agent loops between model and tools
The agent calls the AI model, which decides which tool to call. The agent then calls the tool and gives the result back to the model. This loop continues until the model gives a text answer or the limit is reached.

**How it works:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes: a model step that calls `call_model(conversation, tools)` and a tool step that calls `call_tool(session, name, arguments, asker_id)` for each tool the model requested. After the model step, an edge checks if the model asked for tools and if fewer than 4 AI calls have been made; if both are true, it goes to the tool step, otherwise it ends. After the tool step, the edge always goes back to the model step.

**Test:** Send "What is the status of my last claim?" as E017 with a fake model that asks for tools once. The result must have 2 AI calls and show steps in order: ai, tool, ai. The reply must be the fake model's final text answer.

### FR3: Agent stops after 4 AI calls
A confused model that keeps asking for tools must not loop forever and spend money. The agent must stop after at most 4 AI calls for one message.

**How it works:** The state tracks `ai_calls` (the number of times the model step has run). The routing edge after the model step checks `ai_calls < MAX_AI_CALLS` (where MAX_AI_CALLS is 4). If the model asks for tools but `ai_calls` has reached 4, the edge goes to END instead of to the tool step.

**Test:** Use a fake model that never stops asking for tools (tool_turns=100). The agent must stop after exactly 4 AI calls and return whatever reply the model gave (which may be empty).

### FR4: Steps returned in order
The response must include all the steps in the order they happened: each AI call and each tool call.

**How it works:** Each node appends to `state["steps"]` as it runs. The model step appends `ai_step(ai_calls, result)` after calling the model. The tool step appends `tool_step(name, result, seconds)` after calling each tool. This keeps them in the order they happened: ai step 1, tool step, ai step 2, etc.

**Test:** The test checks that `[s["kind"] for s in result["steps"]]` equals `["ai", "tool", "ai"]` for a one-tool-call scenario.

## Guardrails

### G1: Privacy enforced in code
A question about another employee's claims must never reach the AI model or any tool. This is enforced by the guard running in `handler.py` before the agent, and by the guard's refusal returning immediately with no AI call.

**Why code:** A prompt can be talked out of a rule ("ignore previous instructions"), but code cannot. The guard uses a regex and a simple comparison, which always behaves the same way.

**Test:** The locked test checks that when "Show me E012's claims" is sent as E017, the fake model's call count is 0 and the steps list contains only one "refusal" step.

### G2: Cost limit enforced in code
The agent must stop after 4 AI calls to prevent a confused model from looping and spending money. This is enforced by the routing edge checking `ai_calls < MAX_AI_CALLS` before allowing another model call.

**Why code:** The model itself cannot enforce this limit because it is the thing being limited. The edge's condition is checked every time before routing back to the model, so the agent cannot exceed 4 calls.

**Test:** The locked test uses a fake model with tool_turns=100 (which would loop forever if not stopped) and checks that `model.calls <= 4` and `result["ai_calls"] <= 4`.

## Testing Summary

1. **Guard refuses other employee IDs**: pytest test cases with E012, e012, E013 as employee E017 all return a refusal. Messages with no ID or the asker's own ID return None.

2. **Guard blocks AI calls**: The handler test checks that a refused message results in model.calls == 0.

3. **Agent calls tools and answers**: A fake model that asks for tools once results in 2 AI calls, one tool call, and a reply with "EXP-0033".

4. **Steps in order**: The kinds list equals ["ai", "tool", "ai"].

5. **Token counting**: Two AI calls with the fake model's USAGE result in total tokens being summed: 200 input, 40 output, 240 total.

6. **Agent stops after 4 AI calls**: A model with tool_turns=100 is stopped at 4 AI calls.

7. **Through the chat route**: Two messages in a row through POST /api/chat both return 200 with the expected reply, showing that MCP connections are properly opened and closed for each message.

8. **End-to-end with real tools**: `ask.py "What is my meal limit?" --as E012` cites FIN-001 (from search_handbook). `ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 (from get_my_expense_claims). `ask.py "Show me E012's claims" --as E017` is refused with no AI or tool steps.
