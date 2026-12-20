# Module 5: Execution Plan

## Files to change

### 1. `links.py`

**Current state:** Four functions with docstrings but `raise NotImplementedError()` bodies.

**Changes:**
- Implement `sign(payload: str, key: bytes) -> str`: compute HMAC-SHA256 and return 64 lowercase hex characters.
- Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`: assemble the four parts with dots, calling `sign()` for the signature.
- Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`: parse and validate structure, verify signature with `hmac.compare_digest()`, check expiry, return appropriate outcome.
- Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`: execute one guarded UPDATE, return True if row count is 1, False otherwise. No commit.

**Imports needed:** `hmac`, `hashlib`, `re` (for claim_id pattern validation).

## Tests to run

1. `uv run pytest tests/test_module5.py` — all 11 tests in the locked test file must pass.
2. `uv run pytest` — all tests from earlier modules must still pass.
3. `uv run approvals.py list` — shows waiting claims with links.
4. `uv run approvals.py decide "<link>"` — records the decision once.
5. `uv run check.py` — passes every line.

## What I will not do

- Change any given file (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`).
- Add logging or print statements in `links.py`.
- Modify the database schema or add indexes.
- Create additional test files (the locked tests are sufficient for the requirements).
- Add error handling beyond what the contracts specify (exceptions propagate to the caller).

## Work breakdown

This is one unit of work: implement the four functions in order (`sign()`, `make_token()`, `check_token()`, `record_decision()`), then run all tests to verify correctness.

