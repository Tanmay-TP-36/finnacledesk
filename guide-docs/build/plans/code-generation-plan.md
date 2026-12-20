# Code Generation Plan: Module 3a - Expense Claims MCP Tool

## File: finnacle_mcp_server/server.py

### Step 1: Verify existing imports and helpers
- [x] Confirm `import claims_store` exists (already added)
- [x] Confirm `STATUS_WORDS` dictionary exists (already defined)
- [x] Confirm `asker_id_from(ctx)` helper function exists (already defined)
- [x] No new imports needed - `json`, `logging`, `BaseModel`, `Context` already imported

### Step 2: Create the NoInput Pydantic model
- [x] Add after the `STATUS_WORDS` dictionary and before the tool function
- [x] Define `class NoInput(BaseModel):`
- [x] Add docstring: "get_my_expense_claims takes no input: the model must have no way to name an employee."
- [x] Add `model_config = {"extra": "forbid"}` to reject any unexpected fields
- [x] This enforces that the tool accepts zero arguments

### Step 3: Add the @mcp.tool() decorator and function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: No parameters besides `ctx` - this is how FastMCP knows the tool takes no inputs

### Step 4: Write the tool's docstring for the AI model
- [x] Start with one-line summary: "Get the expense claims of the employee who is asking."
- [x] Add blank line
- [x] State input: "Input: none. Pass an empty object. The desk supplies who is asking; never pass an employee ID."
- [x] State output: "Returns: a JSON list of that employee's claims, newest expense_date first (an empty list if there are none)."
- [x] List fields: "Each claim has claim_id (for example EXP-0033), employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (in rupees), status, decided_by, submitted_on (YYYY-MM-DD), and status_words: the status in plain words."
- [x] Add usage note: "Use status_words when you tell the employee a claim's status. A claim's status changes over time, so call this tool again for every question about the employee's claims."

### Step 5: Read and validate the asker
- [x] Get asker: `asker_id = asker_id_from(ctx)` (uses existing helper)
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Check if asker is None: `if not asker_id:`
- [x] Raise error: `raise ValueError("No asker in the request's _meta: the desk must send asker_id.")`
- [x] This catches misconfiguration - the desk must always provide who is asking

### Step 6: Validate no input arguments were passed
- [x] Call the validation model: `NoInput()`
- [x] This triggers Pydantic validation - if any arguments were passed, it raises an error
- [x] This is the security boundary: the model cannot specify an employee_id

### Step 7: Get claims from the database
- [x] Call the claims store: `claims = claims_store.get_claims_for(asker_id)`
- [x] This returns a list of dicts, already sorted by expense_date descending
- [x] Returns empty list `[]` if the employee has no claims or doesn't exist

### Step 8: Add status_words field to each claim
- [x] Loop through claims: `for claim in claims:`
- [x] Add readable status: `claim["status_words"] = STATUS_WORDS.get(claim["status"], claim["status"])`
- [x] The `.get()` with fallback ensures if a new status appears, we return it as-is instead of crashing
- [x] This helps the AI speak naturally: "waiting for your manager's review" instead of "manager_review"

### Step 9: Return JSON
- [x] Return: `return json.dumps(claims, ensure_ascii=False)`
- [x] `ensure_ascii=False` allows Unicode characters (employee names, vendors with accents)
- [x] Returns a string (FastMCP expects string return for JSON tools)

### Step 10: Review the complete implementation
- [x] Verify the tool follows the same pattern as `search_handbook`
- [x] Check that all logging goes via `logger.info()` (stderr), not `print()` (stdout)
- [x] Confirm the tool accepts no parameters besides `ctx`
- [x] Verify security: asker comes from metadata (system), never from arguments (AI model)
- [x] Check error handling: raises clear error if asker is missing

## Verification After Coding

After completing all steps:
1. Run `uv run pytest tests/test_module3a.py -v` - expect all 7 tests to pass
2. Run `uv run tools_check.py --as E017` - should show only EXP-0033
3. Run `uv run tools_check.py --as E012` - should show EXP-0031 and EXP-0027
4. Run `uv run check.py` - expect all checks to pass
5. Review the security boundary: confirm the AI model has no way to specify whose claims to retrieve
