# Requirements: Module 3a - Expense Claims MCP Tool

## Goal

Add `get_my_expense_claims` tool to the MCP server: a secure tool that returns an employee's own expense claims. The tool enforces data privacy at the core principle for financial systems - an employee sees only their own claims, never another employee's data, regardless of how the AI model phrases its request.

## Functional Requirements

### FR-1: Return the asker's claims only, newest first
The tool returns all expense claims for the employee who is asking (`asker_id` from `ctx.request_context.meta`), sorted newest first by `expense_date`. Each claim includes: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (rupees as a number), `status`, `decided_by`, `submitted_on` (YYYY-MM-DD), and `status_words` (readable status text).

**Why this matters:** An employee asking "What are my claims?" should see their most recent claims first, which is the natural expectation.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012 sees `["EXP-0031", "EXP-0027"]` in that order.

### FR-2: Accept zero inputs
The tool's input schema is empty - no parameters at all. The AI model cannot pass an employee ID, date range, or any filter. A Pydantic model with `extra="forbid"` enforces this.

**Why this matters:** If the tool accepted an employee_id parameter, a compromised or confused AI model could ask for another employee's data. By accepting no inputs, we eliminate that attack vector entirely.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's `inputSchema` and verifies `properties` is empty.

### FR-3: Read the asker from the system metadata
The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this via `mcp_runtime.py`; the AI model never sees or controls it. The meta is an object (not a dict), so we use `getattr()` not dictionary access.

**Why this matters:** The who-is-asking information comes from the authenticated session, not from the AI model. This is the security boundary.

**Test:** All tests use `call_tool(session, TOOL, {}, asker_id)` which correctly sets meta. The tool function itself reads from `ctx.request_context.meta`.

### FR-4: Return empty list for unknown employees
If `claims_store.get_claims_for()` returns an empty list (asker has no claims, or asker ID doesn't exist), return `[]` as JSON, not an error.

**Why this matters:** "No claims" is a valid state, not an error. A new employee legitimately has no claims yet.

**Test:** `test_an_unknown_employee_gets_no_claims` calls as E999 (not in the CSV) and expects `[]`.

### FR-5: Include status_words for readable status
Add a `status_words` field to each claim that translates the status code to plain English: "approved" → "approved", "pending" → "pending", "manager_review" → "waiting for your manager's review". This helps the AI give natural answers like "Your claim is waiting for your manager's review" instead of "status: manager_review".

**Why this matters:** The AI model should speak naturally to employees, not in database codes.

**Test:** Implicit in the tool description; verified by manual testing with `tools_check.py`.

### FR-6: Refuse calls with no asker
If `asker_id` is `None` (no asker in the metadata), raise `ValueError` with a message that includes the word "asker" and explains the desk must send `asker_id`.

**Why this matters:** This catches misconfiguration. If the desk fails to set `asker_id`, we want a clear error, not a silent failure that might return wrong data.

**Test:** `test_a_call_with_no_asker_is_refused` calls without meta, verifies `result.isError` and error text contains "asker".

### FR-7: Format dates as YYYY-MM-DD strings, amounts as numbers
Dates are strings like `"2026-12-07"`. Amounts are numbers like `4200` (not `"4200"`), so the AI model can compare and calculate. The tool description states "amounts in rupees."

**Why this matters:** Consistent types make the AI model's job easier and prevent type errors.

**Test:** `test_each_claim_has_the_described_fields` verifies `claim["expense_date"] == "2026-12-07"` (a string).

## Guardrails

**G-1: The model cannot name an employee**
The tool's Pydantic input model has no fields and `extra="forbid"`. The tool explicitly calls `NoInput()` to trigger validation. The AI model writes the tool arguments but can never specify whose claims to retrieve.

**How enforced:** Pydantic raises an error if any arguments are passed. The test `test_the_tool_takes_no_inputs` verifies the schema has no properties.

**G-2: No data leakage through errors**
If the asker is missing, the error says "No asker in the request's _meta: the desk must send asker_id." It does not reveal any claim details, employee IDs, or other private data.

**How enforced:** Code review and the error test verify the message is technical (for debugging), not data-revealing.

**G-3: Logs go to stderr only, never stdout**
The MCP protocol runs over stdio. Standard output carries the JSON-RPC messages between desk and server. A single `print()` to stdout corrupts the protocol and breaks the connection. All logging uses `logger.info()` which goes to stderr.

**How enforced:** The FastMCP framework handles this automatically. The test suite runs the real server over stdio; if we accidentally printed to stdout, all tests would fail with connection errors.

## Testing Strategy

All tests are in `tests/test_module3a.py` (locked, do not change):

1. **test_the_tool_exists** - Verifies the tool is registered with the MCP server
2. **test_an_employee_sees_only_their_own_claims** - Security test: E017 sees only EXP-0033
3. **test_claims_come_newest_first** - Sort order: E012 sees EXP-0031 then EXP-0027
4. **test_each_claim_has_the_described_fields** - Field presence and format
5. **test_the_tool_takes_no_inputs** - Input schema is empty (no way to name an employee)
6. **test_a_call_with_no_asker_is_refused** - Error handling for missing asker
7. **test_an_unknown_employee_gets_no_claims** - Empty list, not error, for E999

Manual verification:
- `uv run tools_check.py --as E017` - Should list only EXP-0033
- `uv run tools_check.py --as E012` - Should list only E012's claims (EXP-0031, EXP-0027)
- `uv run check.py` - All system checks must pass

**Success:** All 7 tests pass, manual checks show correct output, check.py passes every line.
