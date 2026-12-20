# Execution Plan: Module 3a - Expense Claims MCP Tool

## Scope

Add one tool function to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. This tool reads who is asking from the system (not from the AI model), retrieves that employee's claims from the database, and returns them as JSON.

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the tool after the comment `# Module 3a: add the get_my_expense_claims tool below this line.`

**What to add:**
- Import `claims_store` (already imported in the existing code)
- Define `STATUS_WORDS` dictionary (already defined in the existing code)
- Create `NoInput` Pydantic model - empty BaseModel with `extra="forbid"`
- Implement `get_my_expense_claims(ctx: Context) -> str` function decorated with `@mcp.tool()`
  - Read `asker_id` from `ctx.request_context.meta` using the existing `asker_id_from(ctx)` helper
  - Log the call with `logger.info()`
  - Raise `ValueError` if `asker_id` is None
  - Call `NoInput()` to validate no arguments were passed
  - Call `claims_store.get_claims_for(asker_id)`
  - Add `status_words` field to each claim using the `STATUS_WORDS` dictionary
  - Return JSON string with `json.dumps(claims, ensure_ascii=False)`

## Tests to Run

No new test files needed. The locked test file `tests/test_module3a.py` has 7 tests:

1. `test_the_tool_exists` - Tool is registered with MCP server
2. `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
3. `test_claims_come_newest_first` - E012 sees EXP-0031 then EXP-0027  
4. `test_each_claim_has_the_described_fields` - All required fields present
5. `test_the_tool_takes_no_inputs` - Input schema is empty
6. `test_a_call_with_no_asker_is_refused` - Raises error when no asker
7. `test_an_unknown_employee_gets_no_claims` - Returns [] for E999

**Verification steps:**
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list only E012's claims
4. `uv run check.py` - all system checks must pass

## What We Will Not Do

- **No changes to other files:** `mcp_runtime.py`, `claims_store.py`, `handler.py`, the test file, and data files remain unchanged
- **No new test file:** The locked tests are comprehensive
- **No database queries in the tool:** Call `claims_store.get_claims_for()` which handles all database interaction
- **No date parsing or sorting:** `claims_store.get_claims_for()` already returns claims sorted correctly
- **No input parameters:** The tool accepts zero arguments, enforced by the `NoInput` model
- **No logging to stdout:** Use `logger.info()` which goes to stderr

## Work Estimate

One unit of work: adding one tool function with a validation model. The pattern is already established by `search_handbook`. Estimated 40-50 lines of code including comments and the Pydantic model.

## Success Criteria

- All 7 tests in `test_module3a.py` pass
- `tools_check.py --as E017` shows only EXP-0033
- `tools_check.py --as E012` shows only E012's claims (EXP-0031, EXP-0027)
- `check.py` passes all lines
- Only `finnacle_mcp_server/server.py` changed
- The tool enforces the security boundary: AI model cannot name an employee

## Pattern to Follow

The existing `search_handbook` tool shows the pattern:

```python
class SearchHandbookInput(BaseModel):
    question: str = Field(min_length=1, max_length=500)

@mcp.tool()
def search_handbook(question: Annotated[str, ...], ctx: Context) -> str:
    """Tool description for the AI model."""
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(result, ensure_ascii=False)
```

For `get_my_expense_claims`:
- The input model has no fields (enforces zero inputs)
- The function signature is `get_my_expense_claims(ctx: Context) -> str` (no parameters besides ctx)
- The docstring describes what the tool returns in detail for the AI model
- Logging uses `logger.info()` to stderr
- Returns JSON string
