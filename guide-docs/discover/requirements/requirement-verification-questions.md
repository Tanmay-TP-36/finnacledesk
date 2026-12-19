# Requirements Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, which pattern should be matched?

A. Only exact uppercase format like E012  
B. Case-insensitive format (E012 or e012)  
C. Any number of digits after E (like E1 or E12345)  
D. Other (please describe)

**Recommended: B** — The tests show both "E012" and "e012" being refused, and employees may type their ID in lower case.

[Answer]:

---

## Question 2: Refusal message wording
What should the refusal title and reason say when another employee's ID is detected?

A. Title: "Access denied", Reason: "You can only view your own claims"  
B. Title: "Invalid request", Reason: "Cannot access other employee data"  
C. Title: "Privacy policy", Reason: "Staff may not view other staff member's expense claims"  
D. Other (please describe)

**Recommended: C** — It explains why clearly and uses plain words the student asked for.

[Answer]:

---

## Question 3: LangGraph state structure
What fields should the agent's state TypedDict contain?

A. Only conversation (list of Gemini Contents) and reply (str)  
B. conversation, reply, steps (list), ai_calls (int), tokens (dict), tool_results (list)  
C. Everything in B plus the session and asker_id  
D. Other (please describe)

**Recommended: B** — The return dict in the test expects reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results. Session and asker_id can be passed separately to tool calls.

[Answer]:

---

## Question 4: Routing edge logic
After the model step, when should the edge go to the tool step versus ending?

A. Go to tools if model asked for tools; end otherwise  
B. Go to tools if model asked for tools AND ai_calls < MAX_AI_CALLS; end otherwise  
C. Go to tools if model asked for tools AND ai_calls <= MAX_AI_CALLS; end otherwise  
D. Other (please describe)

**Recommended: B** — The tests check that the agent stops after at most 4 AI calls. If we've already made 4 calls and the model asks for tools again, we should stop, not make a 5th call.

[Answer]:

---

## Question 5: Tool step behavior
After calling the tools, should the tool step add the tool results to the conversation and return?

A. Yes, add tool_reply() message to conversation and return; the edge will route back to model  
B. No, call the model again inside the tool step with the results  
C. Add results but also set a flag to end the graph  
D. Other (please describe)

**Recommended: A** — LangGraph's pattern is that steps change state, edges route. The tool step adds the tool results to the conversation, then the edge routes back to the model step for the next turn.

[Answer]:

---

## Question 6: Steps list ordering
How should the steps list be built to ensure they are in order?

A. Each step (model and tool) appends to state["steps"] as it runs  
B. Build the entire steps list at the end by reviewing the conversation  
C. Use a counter and sort at the end  
D. Other (please describe)

**Recommended: A** — Appending as each step runs naturally keeps them in order: ai step 1, tool step 1, ai step 2, etc.

[Answer]:

---

## Assumptions

1. **Staff ID format**: Staff IDs are always the letter E followed by exactly 3 digits (E012, E017, etc.). The guard will use a regex like `\bE\d{3}\b` with case-insensitive matching.

2. **Guard scope**: The guard only checks for other employees' IDs. It does not validate whether the asker_id exists (handler.py already does that).

3. **Agent loop structure**: The graph will have three nodes (START, model_step, tool_step) and edges that route from model_step to either tool_step or END, and from tool_step back to model_step.

4. **Token counting**: Each AI call returns usage_metadata with input_tokens, output_tokens, and total_tokens. The agent sums these across all calls.

5. **Tool results format**: Each tool result is stored as `{"name": tool_name, "data": result}` where result is what the MCP tool returned (a list for get_my_expense_claims, a list for search_handbook).

6. **MAX_AI_CALLS enforcement**: The check `ai_calls < MAX_AI_CALLS` happens in the routing edge after the model step, before deciding whether to call tools. This ensures we never exceed 4 AI calls.
