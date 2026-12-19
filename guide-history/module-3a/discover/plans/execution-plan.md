# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes.

**What I'll add:**
- A Pydantic model `GetMyExpenseClaimsInput` with no fields, to enforce zero inputs
- A helper function `load_claims_for(employee_id: str)` that reads `data/expense_claims.csv`, filters by employee_id, sorts by submitted_on descending, and returns a list of claim dictionaries
- The `@mcp.tool()` function `get_my_expense_claims(ctx: Context)` that:
  - Reads the asker from `ctx.request_context.meta` with `getattr()`
  - Raises an error if the asker is missing
  - Calls `load_claims_for(asker_id)` to get the claims
  - Logs the call to stderr
  - Returns the claims as a JSON string

**Why this file:** It's the MCP server where tools live. The module prompt says to add the tool here.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has seven tests that cover all requirements:
- Tool exists
- Employee sees only their own claims
- Claims sorted newest first
- Each claim has the described fields
- Tool takes no inputs
- Call with no asker is refused
- Unknown employee gets empty list

I'll run these tests plus the manual checks with `tools_check.py` and `check.py`.

## What I Will Not Do

- **Not changing** `mcp_runtime.py`: It already passes `asker_id` in meta correctly.
- **Not changing** `tests/test_module3a.py`: It's locked.
- **Not changing** the CSV data files: They're given and already have the test data.
- **Not adding** any other tools or features beyond `get_my_expense_claims`.
- **Not reading** `.env`: The claims tool uses CSV data only, no API keys.
- **Not adding** filtering, pagination, or date range arguments: The tool accepts no inputs at all.

## Scope

This is one small unit of work: add one tool to the MCP server. The tool reads a CSV, filters by employee ID, sorts by date, and returns JSON. It follows the same pattern as `search_handbook` for structure, logging, and error handling.
