# Module 5: Requirements

## Goal

Fill in four functions in `links.py` to create and validate signed approval links for the manager's decisions, and to record those decisions exactly once even when the manager clicks twice.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation

The `sign()` function takes a payload string and a 32-byte secret key, and returns the HMAC-SHA256 signature as 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex` checks that the signature for a known payload matches the expected hex string, that different payloads and keys produce different signatures, and that all characters are valid hex.

### FR2: Token creation

The `make_token()` function assembles a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**How tested:** `test_a_good_link_works` creates a token and checks its structure (starts with claim_id, has exactly three dots).

### FR3: Token validation - structure and signature

The `check_token()` function parses a token and validates:
- The structure is exactly four dot-separated parts
- The claim_id matches the pattern `EXP-\d+`
- The decision is either "approve" or "reject"
- The expiry is a numeric timestamp (1-12 digits)
- The signature is 64 hexadecimal characters
- The signature matches the HMAC-SHA256 of the first three parts

If any check fails, return `("invalid", "", "")`. Compare signatures with `hmac.compare_digest()` to prevent timing attacks.

**How tested:** `test_a_good_link_works` confirms valid tokens return `("ok", claim_id, decision)`. `test_a_changed_letter_is_refused` confirms that changing any part makes the token invalid. `test_a_link_signed_with_another_key_is_refused` confirms wrong-key tokens are refused. `test_a_badly_formed_token_is_refused` confirms malformed tokens are invalid.

### FR4: Token validation - expiry

If the token's structure and signature are valid but `now >= expires_at`, return `("expired", claim_id, decision)`. A token is expired when the current time equals or exceeds the expiry timestamp.

**How tested:** `test_an_expired_link_is_refused` creates tokens with expiry at `NOW - 1` and exactly `NOW`, and confirms both return "expired".

### FR5: First click wins

The `record_decision()` function updates the claim's status and decided_by only if the claim is still waiting. It uses one SQL UPDATE with a WHERE clause that includes `status = 'manager_review'`. The function returns True if the update changed a row (this click was first), or False if no row changed (someone already decided). The function does not commit; the caller manages the transaction.

**How tested:** `test_the_first_click_records_the_decision` confirms the first call returns True and updates the database. `test_a_second_click_changes_nothing` confirms a second call with a different decision returns False and leaves the first decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` confirms claims in other states are never modified.

## Guardrails

### G1: Links cannot be forged

**Risk:** An attacker creates a fake link to approve their own claim.

**How prevented:** Every token includes an HMAC-SHA256 signature made with a secret key that only the desk holds. The signature covers the claim_id, decision, and expiry, so changing any character breaks the signature. The `check_token()` function uses `hmac.compare_digest()` to compare signatures in constant time, preventing timing attacks that could reveal partial signature matches.

**How tested:** `test_a_changed_letter_is_refused` and `test_a_link_signed_with_another_key_is_refused` confirm forged tokens are rejected.

### G2: Links cannot be altered

**Risk:** Someone intercepts a Reject link and changes it to Approve.

**How prevented:** The signature covers the entire payload (claim_id.decision.expiry), so changing "reject" to "approve" invalidates the signature. The validation fails and nothing is recorded.

**How tested:** `test_a_changed_letter_is_refused` specifically tests changing "approve" to "reject" in the token.

### G3: Only the first click counts

**Risk:** The manager clicks Approve, then immediately clicks Reject (or clicks twice by accident), and the second click overwrites the first decision.

**How prevented:** The `record_decision()` function uses a single atomic UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`. When the first click runs, the status changes from 'manager_review' to 'approved' or 'rejected', so the second click's WHERE clause matches zero rows. The UPDATE's row count tells the function whether it was first. The caller wraps this in a transaction with IMMEDIATE isolation, so concurrent clicks are serialized.

**How tested:** `test_a_second_click_changes_nothing` calls `record_decision()` twice with different decisions and confirms the second returns False and the status remains unchanged.

### G4: The secret key stays secret

**Risk:** The signing key leaks through logs, error messages, or commits.

**How prevented:** The key is loaded and used only within `approvals.py`; your functions receive it as a parameter and never log or print it. The key file `data/approval.key` is already in `.gitignore`. The Finish checklist includes a grep command to confirm no keys are staged.

**How tested:** Manual inspection and the Finish stage key check.

