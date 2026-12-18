# Requirements — Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` so FinnacleDesk can reliably ask Gemini questions and report the actual cost (token counts) of each answer. The function must retry when Gemini is busy, and must never expose the API key.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
- Create a Gemini client with the API key from the `GEMINI_API_KEY` environment variable.
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the constant already defined in the file)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)
- **Test:** The function sends the correct model, contents, and config (checked in `test_it_sends_the_question_and_the_instruction`).

### FR2: Return the reply text
- Extract `response.text` from Gemini's response.
- If the response has no text, return `""` for the reply field.
- **Test:** The function returns the reply as the `"reply"` key in the result dict (checked in `test_it_returns_the_answer`).

### FR3: Return real token counts
- Read the token counts from `response.usage_metadata`:
  - `input_tokens` ← `prompt_token_count`
  - `output_tokens` ← `candidates_token_count`
  - `total_tokens` ← `total_token_count`
- Return them in the `"usage_metadata"` key as a dict with those three keys.
- Never estimate or invent token counts. The LangSmith cost calculation depends on these being the real values from Gemini.
- **Test:** The returned `usage_metadata` matches the response's real counts (checked in `test_it_returns_the_real_token_counts`).

### FR4: Return the call duration
- Measure the time from the start of the first attempt to the end of the last attempt (success or final failure).
- Include all retry waits in the duration.
- Return the duration in seconds as a float or int in the `"duration"` key.
- **Test:** The function returns a numeric duration >= 0 (checked in `test_it_reports_how_long_the_call_took`).

### FR5: Retry on failure
- If the call to Gemini fails (any exception), retry the call.
- Allow at most 3 attempts in total.
- Wait a little longer between each retry: 1 second, then 2 seconds, then 4 seconds (use tenacity's `wait_exponential(multiplier=1, min=1, max=4)`).
- If a retry succeeds, return the result normally.
- **Test:** One failure followed by success results in a valid reply (checked in `test_a_failure_is_retried`).

### FR6: Raise GeminiAPIError after 3 failures
- If all 3 attempts fail, raise `GeminiAPIError` with a short message describing the problem.
- `handler.py` will catch this and show a friendly message to the user.
- **Test:** Three failures in a row raise `GeminiAPIError`, and the function stops after exactly 3 attempts (checked in `test_it_gives_up_after_three_attempts`).

## Guardrails (what must never happen)

### G1: The API key must never be exposed
- The key is read from `.env` via `os.getenv("GEMINI_API_KEY")`.
- The key must never be printed to the terminal, written to a log, or stored in any file.
- **Enforcement:** Code only reads the key to pass it to `genai.Client(api_key=...)`. It is never assigned to a variable that gets logged or printed. The final commit check (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) ensures no key appears in any committed file.

### G2: Token counts must be real, never estimated
- The `usage_metadata` returned must be exactly what Gemini reported in `response.usage_metadata`.
- Never return placeholder values like `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}` or hardcoded estimates.
- **Enforcement:** Code reads the three fields directly from `response.usage_metadata` and returns them. No fallback or default values.

### G3: The `@traceable` decorator and given code must not change
- Everything above the function body in `gemini_client.py` (imports, `MODEL_NAME`, `GeminiAPIError`, the `@traceable` line) stays exactly as given.
- The locked test file `tests/test_module1.py` is not changed.
- Other given files (`handler.py`, `main.py`, etc.) are not changed.
- **Enforcement:** Only the body of `call_gemini()` is written. The workflow checklist confirms no other file changed.

## How requirements will be tested

| Requirement | Test method |
|-------------|------------|
| FR1 | `test_it_sends_the_question_and_the_instruction` checks the model, contents, and config sent to Gemini. |
| FR2 | `test_it_returns_the_answer` checks the reply field matches the response text. |
| FR3 | `test_it_returns_the_real_token_counts` checks the usage_metadata dict has correct values from the response. |
| FR4 | `test_it_reports_how_long_the_call_took` checks the duration field is a number >= 0. |
| FR5 | `test_a_failure_is_retried` checks that one failure followed by success returns a valid reply. |
| FR6 | `test_it_gives_up_after_three_attempts` checks that three failures raise GeminiAPIError and stop after exactly 3 attempts. |
| G1 | The key check at Finish stage: `git diff --cached --name-only \| xargs grep -lsE "AIza[0-9A-Za-z_-]{30}\|lsv2_[a-z]{2}_"` finds nothing. |
| G2 | Same test as FR3: real values, not estimates. |
| G3 | The execution plan checklist confirms only `gemini_client.py` changed. |

All six tests in `tests/test_module1.py` must pass. The live test (`test_live_gemini_answers`) is skipped unless `RUN_LIVE=1`, but `uv run ask.py "What is FinnacleDesk?" --as E012` and `uv run check.py` will exercise the real Gemini call.
