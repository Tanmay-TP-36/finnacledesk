# Module 5: Code Generation Plan

## Implementation steps

### Setup
- [x] Add imports at the top of `links.py`: `hmac`, `hashlib`, and `re`

### Function 1: sign()
- [x] Implement `sign(payload: str, key: bytes) -> str`
  - Encode payload as UTF-8 bytes
  - Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
  - Return the digest as lowercase hexadecimal (64 characters) using `.hexdigest()`

### Function 2: make_token()
- [x] Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
  - Build the payload by joining claim_id, decision, and str(expires_at) with dots
  - Call `sign(payload, key)` to get the signature
  - Return the payload concatenated with a dot and the signature

### Function 3: check_token()
- [x] Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
  - Handle empty/whitespace tokens: return `("invalid", "", "")`
  - Split token by dots; if not exactly 4 parts, return invalid
  - Extract claim_id, decision, expiry_str, and signature from the parts
  - Validate claim_id matches pattern `^EXP-\d+$` using regex; if not, return invalid
  - Validate decision is "approve" or "reject"; if not, return invalid
  - Validate expiry_str is numeric (1-12 digits); if not, return invalid
  - Validate signature is exactly 64 hexadecimal characters; if not, return invalid
  - Convert expiry_str to integer
  - Reconstruct the payload (claim_id.decision.expiry_str) and compute expected signature using `sign()`
  - Compare signatures using `hmac.compare_digest(signature, expected_signature)`; if mismatch, return invalid
  - Check expiry: if `now >= expiry`, return `("expired", claim_id, decision)`
  - Return `("ok", claim_id, decision)`

### Function 4: record_decision()
- [x] Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
  - Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - Get the row count from the cursor
  - Return True if row count is 1, False otherwise
  - Do not commit (caller manages transaction)

### Verification
- [ ] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [ ] Run `uv run pytest` and confirm all tests (including earlier modules) pass
- [ ] Run `uv run check.py` and confirm all checks pass

