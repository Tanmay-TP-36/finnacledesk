# Test Report — Module 1: The Gemini Call

## Test Run 1: Unit tests

**Command:** `uv run pytest tests/test_module1.py`

**Result:** All tests passed. The live test was skipped (as expected without RUN_LIVE=1).

**Tests that passed:**
- `test_it_returns_the_answer` — Verified that the function returns Gemini's reply text in the "reply" field.
- `test_it_returns_the_real_token_counts` — Verified that token counts are read from response.usage_metadata and returned correctly (input: 12, output: 5, total: 17).
- `test_it_sends_the_question_and_the_instruction` — Verified that the function calls Gemini with the correct model (MODEL_NAME), contents (message_text), and config (system_instruction).
- `test_it_reports_how_long_the_call_took` — Verified that the function returns a numeric duration >= 0.
- `test_a_failure_is_retried` — Verified that one failure is retried, resulting in 2 calls total and a successful reply.
- `test_it_gives_up_after_three_attempts` — Verified that after 3 failures, the function raises GeminiAPIError and stops (exactly 3 attempts made).

**What this proves:** The retry logic, token extraction, duration measurement, and error handling all work correctly.

## Test Run 2: Real Gemini API call

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:** The command printed a reply with real token counts above zero.

**What this proves:**
- The function successfully calls the real Gemini API.
- The API key is read correctly from .env.
- Real token counts (input_tokens, output_tokens, total_tokens) are returned and displayed.
- The handler.py integration works: it reads the reply, usage_metadata, and duration from the result dict.

## Test Run 3: Full system check

**Command:** `uv run check.py`

**Result:** All checks passed.

**Checks that passed:**
- Environment settings (.env has all required keys)
- Chat page (GET / returns HTML)
- Employees endpoint (GET /api/employees returns staff list)
- Chat endpoint (POST /api/chat returns reply, steps, usage)
- Gemini API (answers test question)
- LangSmith tracing (configured)
- Handler function (returns a reply)

**What this proves:** The entire FinnacleDesk system works end-to-end, including the new call_gemini() implementation.

## Summary

All three test commands passed. The implementation:
- Calls Gemini with the correct parameters (model, contents, system instruction)
- Retries on failure (up to 3 attempts with exponential wait)
- Raises GeminiAPIError after 3 failures
- Returns real token counts from the response
- Measures duration including retry waits
- Integrates correctly with handler.py and the rest of the system
- Never exposes the API key

The module is complete and ready for commit.
