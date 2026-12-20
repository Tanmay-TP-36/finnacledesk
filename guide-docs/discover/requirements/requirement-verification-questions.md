# Requirements Verification Questions: Module 3a

## Questions

### 1. Should the tool validate that the NoInput model is actually called, or is declaring it enough?

The pattern in `search_handbook` validates the input explicitly with `SearchHandbookInput(question=question)`. For a no-input tool, should we explicitly call `NoInput()` to trigger validation?

**Options:**
- A. Call `NoInput()` in the tool function to validate empty input ✓ **Recommended**
- B. Just declare the model, don't call it
- C. Other (please describe)

**Reason:** Explicit validation ensures that if the model somehow passes arguments, Pydantic will reject them. This matches the defensive pattern for security-sensitive code.

[Answer]:

---

### 2. What should happen if `claims_store.get_claims_for()` returns claims but they don't have all required fields?

The tool description promises specific fields. If the database returns incomplete data, should we filter or fail?

**Options:**
- A. Trust that claims_store always returns complete data ✓ **Recommended**
- B. Validate each claim has all fields and filter out incomplete ones
- C. Raise an error if any claim is missing fields
- D. Other (please describe)

**Reason:** `claims_store` is given code (Module 4) that defines the schema. We can trust it. Adding validation here would duplicate responsibility.

[Answer]:

---

### 3. Should we add a `status_words` field that translates status codes to readable text?

For example, "pending" → "pending", "manager_review" → "waiting for your manager's review". This helps the AI give better answers to employees.

**Options:**
- A. Yes, add status_words field for each claim ✓ **Recommended**
- B. No, return the raw status code only
- C. Other (please describe)

**Reason:** The existing code in server.py already has `STATUS_WORDS` dictionary defined. The model can use natural language instead of codes like "manager_review".

[Answer]:

---

### 4. How should the tool describe the sort order in its docstring?

The tests expect newest expense_date first. How explicit should the description be?

**Options:**
- A. "newest expense_date first" ✓ **Recommended**
- B. "sorted by expense_date descending"
- C. "most recent first"
- D. Other (please describe)

**Reason:** "newest expense_date first" is clearest for the AI model and matches the test assertion exactly.

[Answer]:

---

### 5. Should the error message when asker_id is missing mention "_meta" or keep it abstract?

If no asker is provided, the error could be technical ("No asker in _meta") or user-facing.

**Options:**
- A. Technical: "No asker in the request's _meta: the desk must send asker_id." ✓ **Recommended**
- B. User-facing: "Unable to identify who is asking."
- C. Other (please describe)

**Reason:** This error only happens if the desk is misconfigured, not if an employee does something wrong. Technical detail helps debugging. The existing code in server.py uses this pattern.

[Answer]:

---

## Assumptions

1. **claims_store.get_claims_for() already exists and works** - It's given code from Module 4, returns a list of claim dicts with the right fields, already sorted correctly.

2. **The tool is added after the comment "# Module 3a: add the get_my_expense_claims tool below this line."** in server.py, following the same pattern as `search_handbook`.

3. **Field list for the description** - Based on `data/expense_claims.csv` and the test assertions: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD), status_words.

4. **Empty list for unknown employees** - If `claims_store.get_claims_for()` returns an empty list for an employee with no claims, the tool returns `[]` as JSON, which is correct behavior.

5. **Logging format** - Follow the pattern: `logger.info("get_my_expense_claims called by %s", asker_id)` to match `search_handbook`.

6. **No changes to other files** - Only `finnacle_mcp_server/server.py` changes. The tests, mcp_runtime, claims_store, and data files are all given and unchanged.
