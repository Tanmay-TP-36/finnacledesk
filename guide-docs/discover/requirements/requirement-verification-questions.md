# Requirements Verification Questions - Module 3a

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: What should happen if an employee ID exists in employees.csv but has no claims in expense_claims.csv?

A. Return an error message saying "No claims found"
B. Return an empty JSON list `[]`
C. Return a JSON object with a message field
D. Raise an exception

**Recommended:** B - Return an empty JSON list `[]`

**Why:** The test `test_an_unknown_employee_gets_no_claims` expects `[]` for employee E999. An empty list is the standard way to say "no results" in a list-returning API, and it's easier for the AI model to work with than an error.

[Answer]:

---

## Question 2: What fields from expense_claims.csv should the tool return?

A. All fields exactly as they appear in the CSV
B. All fields except decided_by (which is internal)
C. Only claim_id, expense_date, amount, and status
D. Other (please describe)

**Recommended:** A - All fields exactly as they appear in the CSV

**Why:** The test checks for all eight fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. Including employee_id helps the AI model confirm which employee's claims it's looking at, even though all will be the same.

[Answer]:

---

## Question 3: How should dates be formatted in the JSON output?

A. As ISO timestamps with time (2026-12-07T00:00:00Z)
B. As YYYY-MM-DD strings, exactly as they appear in the CSV (2026-12-07)
C. As Unix timestamps (integer seconds)
D. Other (please describe)

**Recommended:** B - As YYYY-MM-DD strings from the CSV

**Why:** The test expects `claim["expense_date"] == "2026-12-07"` and the task rules say "dates as YYYY-MM-DD". The CSV already has this format, so we pass it through.

[Answer]:

---

## Question 4: How should amounts be presented in the JSON?

A. As numbers (integers or floats): `4200`
B. As strings with currency symbol: `"₹4200"`
C. As strings without symbol: `"4200"`
D. Other (please describe)

**Recommended:** A - As numbers: `4200`

**Why:** The CSV has amounts as plain numbers (650, 4200, etc.). JSON tools and the AI model work better with numeric fields as actual numbers, not strings. The tool's description will say "amounts in rupees" so the model knows the currency.

[Answer]:

---

## Question 5: What should the tool do if `ctx.request_context.meta` has no `asker_id`?

A. Return an empty list `[]`
B. Return all claims from all employees
C. Raise a clear error that says the asker_id is missing
D. Other (please describe)

**Recommended:** C - Raise a clear error

**Why:** The test `test_a_call_with_no_asker_is_refused` expects `result.isError` to be true and the error message to contain the word "asker". This is a security tool: if we can't identify who is asking, we must refuse, not guess.

[Answer]:

---

## Question 6: Should the tool log each call, and if so, what information?

A. No logging at all
B. Log to stderr with the asker's ID and how many claims were returned
C. Log to stderr with the asker's ID only
D. Other (please describe)

**Recommended:** B - Log asker ID and count

**Why:** The existing `search_handbook` tool logs "search_handbook called by E017". Following that pattern, we should log each call. Adding the count helps with debugging (did the query work?) without exposing sensitive claim details in the log.

[Answer]:

---

## Assumptions

Based on the task, tests, and existing code, I'm assuming:

1. **CSV reading:** We'll use Python's `csv.DictReader` to read expense_claims.csv, the same standard library approach the project likely uses elsewhere.

2. **Sorting:** "Newest first" means sort by `submitted_on` descending (most recent submission date first), because that's when the employee filed the claim. The test expects `["EXP-0031", "EXP-0027"]` for E012, and EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21.

3. **File path:** The CSV is at `data/expense_claims.csv` relative to the project root, the same folder structure as employees.csv and the handbook data.

4. **Empty inputs model:** We'll create a Pydantic model with no fields (like `class GetMyExpenseClaimsInput(BaseModel): pass`) to ensure the tool accepts no arguments. This is how Pydantic enforces "no inputs."

5. **Return format:** The tool returns a JSON string (like `search_handbook` does), not a Python list, because MCP tools return strings. The desk or test will parse the JSON.

Please confirm these assumptions or let me know if anything should be different.
