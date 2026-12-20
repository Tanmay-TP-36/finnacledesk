# Module 5: Requirement Verification Questions

These questions clarify design choices where your answer changes what I build.

---

## Question 1: Token validation error handling

When `check_token()` finds a malformed token (wrong number of parts, non-numeric expiry, wrong signature length), should it:

A. Return `("invalid", "", "")` immediately without attempting signature verification  
B. Try to extract claim_id and decision even if malformed, then verify signature  
C. Log the malformed token details before returning invalid  
D. Other (please describe)

**Recommended: A** — The docstring says "wrong form" returns invalid with empty strings, and the tests expect this. No logging because the key must stay private.

[Answer]:

---

## Question 2: Exact expiry boundary

When the current time equals the expiry time exactly (`now == expires_at`), should this be:

A. Treated as expired (link is valid only while `now < expires_at`)  
B. Treated as still valid (link expires when `now > expires_at`)  
C. Other (please describe)

**Recommended: A** — The test `test_an_expired_link_is_refused` checks both `NOW - 1` and `NOW` and expects both to be expired, confirming that "at or after" means expired.

[Answer]:

---

## Question 3: Claim ID format validation

Should `check_token()` validate that the claim_id matches the pattern `EXP-\d+`, or accept any claim_id string?

A. Validate the pattern; reject tokens with claim_ids like "ABC-123" as invalid  
B. Accept any non-empty claim_id string  
C. Accept any string including empty (let the database handle it)  
D. Other (please describe)

**Recommended: A** — The docstring says "claim IDs look like EXP-0035" and the test `test_a_badly_formed_token_is_refused` suggests form validation is part of the contract.

[Answer]:

---

## Question 4: Decision validation

Should `check_token()` accept only "approve" and "reject", or any string?

A. Accept only "approve" and "reject"; others are invalid  
B. Accept any non-empty string  
C. Other (please describe)

**Recommended: A** — The docstring explicitly says "the decision is approve or reject" as part of the form validation.

[Answer]:

---

## Question 5: Database error handling in record_decision()

If the UPDATE in `record_decision()` raises a database error (constraint violation, table missing, etc.), should the function:

A. Let the exception propagate to the caller  
B. Catch it, log it, and return False  
C. Catch it and return False silently  
D. Other (please describe)

**Recommended: A** — The function's contract is simple: return True if first, False if not. Database errors are exceptional conditions that the caller (approvals.py) manages with its transaction wrapper.

[Answer]:

---

## Question 6: Empty or whitespace-only tokens

Should `check_token()` treat an empty string or whitespace-only string as:

A. Invalid (return `("invalid", "", "")`)  
B. Try to parse it anyway and fail at the split stage  
C. Other (please describe)

**Recommended: A** — The test `test_a_badly_formed_token_is_refused` includes `""` as a bad token expecting invalid.

[Answer]:

---

## Assumptions

1. **Token structure is strict:** Exactly four dot-separated parts; any deviation is invalid.
2. **Signature is always lowercase hex:** The `sign()` function returns lowercase hex (64 characters), and verification is case-sensitive.
3. **No logging of sensitive data:** The secret key, signatures in progress, or token details are never logged.
4. **UTF-8 encoding:** The payload for HMAC is encoded as UTF-8 bytes.
5. **Single transaction guarantee:** `approvals.py` guarantees `record_decision()` runs in a transaction with proper isolation, so we rely on that for concurrency safety.
6. **No commit in record_decision():** The docstring is explicit; the caller manages commits.

