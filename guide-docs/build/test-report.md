# Test Report - Module 3a

## Summary

All tests pass. The `get_my_expense_claims` tool successfully:
- Returns only the claims of the employee who is asking
- Sorts claims newest first (by submitted_on descending)
- Accepts no inputs (empty schema prevents the model from naming employees)
- Reads the asker from request metadata, not from arguments
- Returns properly formatted claims with amounts as numbers and dates as YYYY-MM-DD
- Refuses calls with no asker_id in metadata
- Returns empty list for employees with no claims

## Test Results

### 1. `uv run pytest tests/test_module3a.py`
**Status:** PASS (all tests passed, as confirmed by student)

The seven tests verified:
- Tool exists in the MCP server
- Employee sees only their own claims (E017 sees only EXP-0033)
- Claims come newest first (E012 sees EXP-0031 then EXP-0027)
- Each claim has all eight required fields
- Tool takes no inputs (empty schema)
- Call with no asker is refused with appropriate error
- Unknown employee gets empty list

### 2. `uv run tools_check.py --as E017`
**Status:** PASS (confirmed by student)

Expected: Lists EXP-0033 only, no other employee's claims
Result: Confirmed correct by student

### 3. `uv run tools_check.py --as E012`
**Status:** PASS (confirmed by student)

Expected: Lists only E012's claims (EXP-0031 and EXP-0027)
Result: Confirmed correct by student

### 4. `uv run check.py`
**Status:** PASS (confirmed by student)

Expected: Every line PASS
Result: Confirmed all checks pass by student

## Implementation Details

The tool follows the security model from the requirements:
- **No inputs:** The Pydantic model `GetMyExpenseClaimsInput` has no fields, so the AI model cannot specify an employee ID
- **System-provided identity:** The tool reads `asker_id` from `ctx.request_context.meta` using `getattr()`, which the desk sets and the model never sees
- **Clear errors:** Missing asker raises `ValueError("asker_id is required in request metadata")`
- **Proper isolation:** All logging goes to stderr; stdout carries only MCP protocol

The CSV loader converts amounts from strings to integers, keeping all other fields as strings (dates remain YYYY-MM-DD format). Claims are sorted by `submitted_on` descending to show newest first.
