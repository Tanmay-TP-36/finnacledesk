# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The agent in `agent.py` runs a loop where Gemini decides which tools to call, the desk calls them through MCP, and Gemini answers from the results. For example, when Karan (E017) asks "What is the status of my last claim?", the system makes 2 AI calls and 1 tool call: first Gemini requests `get_my_expense_claims`, then the desk calls it and returns EXP-0033, then Gemini answers "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently pending."
2. The system validates AI-generated answers against retrieved source passages and predefined audit rules rather than blindly trusting the model. The found_rule_ids() function filters out irrelevant rules, such as FIN-099, ensuring that only applicable rules contribute to the analysis.
The AI's answers are evaluated against expected outputs using test cases to check correctness and consistency. For example, when asked about a private document, the agent correctly follows the permission checks and provides access only through a verified signed link.
3. The agent cannot ask for another employee's expense claims because the guard in `guard.py` refuses before any AI call. When E017 asks "Show me e012's claims", the regex `\bE\d{3}\b` (case-insensitive) detects the other employee's ID and returns a refusal with title "Privacy policy" and reason "Staff may not view other staff member's expense claims", with zero AI calls and zero tool calls. The agent also cannot loop forever: it stops after exactly 4 AI calls, enforced by the routing edge checking `ai_calls < MAX_AI_CALLS`.
The agent is not allowed to access private documents without authorization or perform sensitive actions without the required permissions. For example, document downloads use short-lived signed links generated only after permission verification, preventing unauthorized access to private files. Sensitive operations are also restricted through server-side authorization checks.
4. If the model API fails, the system retries the request a limited number of times. If it remains unavailable, FinnacleDesk falls back to its rule-based audit engine, allowing core auditing to continue.
5.
6. The system uses vector embeddings and similarity search to retrieve the most relevant document passages for a query. It ranks passages based on their similarity to the query, allowing the AI to generate context-aware answers using relevant audit documents.
The system relies on guarded SQL UPDATE operations to ensure that records are modified only when the required conditions are satisfied. For example, the update checks the record's current status before changing it, preventing invalid state transitions and accidental overwrites. This makes concurrent operations safer and maintains data consistency.
7. A typical answer costs about $0.00001 (one-thousandth of a cent) roughly 1000 answers per dollar with Gemini 3.5 Flash-Lite.
The cost per answer is approximately $0 in our evaluation setup, as we used test values rather than a paid production API. Response time is measured during evaluation, and the actual speed may vary depending on the model and system load.
8.
