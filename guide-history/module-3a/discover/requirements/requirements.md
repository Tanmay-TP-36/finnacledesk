# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's data, no matter how the AI model phrases its request.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns all expense claims belonging to the employee who is asking (the `asker_id` from the request's `_meta`), newest first (sorted by `submitted_on` descending). Each claim includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies only claim EXP-0033 is returned. `test_claims_come_newest_first` calls as E012 and verifies the claims are `["EXP-0031", "EXP-0027"]` in that order (EXP-0031 submitted Dec 2, EXP-0027 submitted Nov 21).

### FR2: Accept no inputs
The tool accepts zero arguments. The model cannot pass an employee ID, a date range, or any other filter. This prevents the model from accidentally requesting another employee's data.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies `properties` is empty.

### FR3: Read the asker from the system
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. The desk (via `mcp_runtime.py`) sets this; the AI model never sees it.

**Test:** All tests use `call_tool(session, TOOL, {}, asker_id)` which puts `asker_id` in meta, not in arguments.

### FR4: Return empty list when no claims exist
If the asker has no claims in the CSV (or the asker ID is unknown), return an empty JSON list `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` calls as E999 (not in the CSV) and expects `[]`.

### FR5: Format dates and amounts correctly
Dates appear as `YYYY-MM-DD` strings (for example `"2026-12-07"`), exactly as they appear in the CSV. Amounts are numbers (for example `4200`), not strings, so the AI model can compare and calculate. The tool's description states "amounts in rupees."

**Test:** `test_each_claim_has_the_described_fields` verifies `claim["expense_date"] == "2026-12-07"` (a string).

### FR6: Refuse calls with no asker
If `ctx.request_context.meta` has no `asker_id`, the tool raises an error. The error message must include the word "asker" so it's clear what went wrong.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting meta and verifies `result.isError` is true and the error text contains "asker".

## Guardrails

**G1: The model cannot name an employee.** The tool's input schema has no fields. A Pydantic model with no properties enforces this. The tool reads the asker from the system only.

**G2: No data leakage through errors.** If the asker is missing, the error says "asker is required" or similar, not any claim details or other employee IDs.

**G3: Output isolation.** The MCP server talks to the desk over standard output. All logs go to standard error only. A single `print()` to stdout breaks the protocol.

## How Requirements Are Tested

| Requirement | Automated Test | Manual Check |
|-------------|----------------|--------------|
| FR1 (own claims only) | `test_an_employee_sees_only_their_own_claims`, `test_claims_come_newest_first` | `uv run tools_check.py --as E017` shows EXP-0033 only |
| FR2 (no inputs) | `test_the_tool_takes_no_inputs` | None needed |
| FR3 (asker from meta) | All tests pass `asker_id` in meta | None needed |
| FR4 (empty list) | `test_an_unknown_employee_gets_no_claims` | None needed |
| FR5 (formats) | `test_each_claim_has_the_described_fields` | Inspect `tools_check.py` output |
| FR6 (no asker error) | `test_a_call_with_no_asker_is_refused` | None needed |
| G1 (no naming) | `test_the_tool_takes_no_inputs` | Review input schema |
| G3 (stderr only) | All tests run the real server; they'd fail if stdout corrupted | None needed |

All tests in `tests/test_module3a.py` must pass, and `uv run check.py` must report every line PASS.
