# Code Generation Plan - Module 3a

## Step 1: Add imports for CSV and Path
- [x] Add `import csv` at the top of `server.py` (after the existing imports)
- [x] Add `from pathlib import Path` (it may already be there, check first)

**Why:** We need `csv.DictReader` to read the expense claims CSV, and `Path` to build the file path from the project root.

---

## Step 2: Define the project folder constant
- [x] Add `PROJECT_FOLDER = Path(__file__).parent.parent.absolute()` after the imports and before `mcp = FastMCP("finnacle")`

**Why:** The server runs from `finnacle_mcp_server/server.py`, so `parent.parent` gives us the project root where `data/` lives. This is the same pattern as `handbook_search.py` uses.

---

## Step 3: Create the empty input model
- [x] Add `class GetMyExpenseClaimsInput(BaseModel):` with only a docstring and `pass`

**Why:** This Pydantic model enforces that the tool accepts no arguments. The model has no fields, so any attempt to pass arguments will fail validation. This prevents the AI model from naming an employee.

---

## Step 4: Write the CSV loader helper function
- [x] Add `def load_claims_for(employee_id: str) -> list[dict]:` that:
  - Opens `PROJECT_FOLDER / "data" / "expense_claims.csv"`
  - Reads it with `csv.DictReader`
  - Filters rows where `row["employee_id"] == employee_id`
  - Converts `amount` from string to int for each claim
  - Sorts the claims by `submitted_on` descending (newest first)
  - Returns the list of claim dictionaries

**Why:** Separating the CSV logic into a helper makes the tool function simpler and testable. The CSV has amounts as strings like "4200", but the requirements say to return them as numbers. Sorting by `submitted_on` descending gives newest-first order.

---

## Step 5: Add the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Add the function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write the docstring for the AI model: what the tool returns (list of expense claims for the calling employee), the eight fields (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees as a number, status, decided_by, submitted_on as YYYY-MM-DD), and that it takes no input
- [x] Read the asker: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if asker is None; if so, raise `ValueError("asker_id is required in request metadata")`
- [x] Call `claims = load_claims_for(asker_id)`
- [x] Log to stderr: `logger.info("get_my_expense_claims called by %s, returned %d claims", asker_id, len(claims))`
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** This follows the exact pattern of `search_handbook`: read asker from meta with `getattr()`, check it's present, call a helper, log to stderr, return JSON. The error message includes "asker" so the test can verify it. Logging the count helps debugging without exposing claim details.

---

## Step 6: Verify the code
- [x] Check that `mcp` version stays at 1.30.0 in `pyproject.toml` (don't change it)
- [x] Check that nothing prints to stdout (all logging uses `logger` which goes to stderr)
- [x] Check that the Pydantic model has no fields (just `pass`)
- [x] Check that the asker is read with `getattr()`, not `[]` or `.get()`

**Why:** These are the specific requirements from the task rules and checklist.
