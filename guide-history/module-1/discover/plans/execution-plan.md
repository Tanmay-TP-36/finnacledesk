# Execution Plan — Module 1: The Gemini Call

## What will change

Only one file will change:
- **`gemini_client.py`**: Fill in the body of `call_gemini(message_text, system_instruction)`.

All other files stay as they are:
- `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` — given and working.
- `tests/test_module1.py` — locked test file; don't change it.
- `pyproject.toml` — library versions stay as given.

## Work order

This module has one deliverable, which I'll implement in one unit of work:

### Unit 1: Implement `call_gemini()`

**File:** `gemini_client.py`

**What to add:**
1. Create the Gemini client with the API key from the environment.
2. Set up retry logic using tenacity: 3 attempts max, exponential wait.
3. Start a timer before the first attempt.
4. Call `client.models.generate_content()` with the model, contents, and config (system instruction).
5. Extract the reply text from the response (or `""` if none).
6. Extract the three token counts from `response.usage_metadata`.
7. Stop the timer after success or final failure.
8. Return a dict with `reply`, `usage_metadata`, and `duration`.
9. If all 3 attempts fail, raise `GeminiAPIError`.

**Why this order:**
The retry decorator goes on the helper function that makes the actual call, so I can wrap the call and measure the total duration (including retries) outside it. The structure will be:
- `call_gemini()`: starts timer, calls the helper, stops timer, builds the result dict.
- `_make_gemini_request()` (helper): decorated with `@retry`, makes the actual API call.

This keeps the retry logic separate from the timing and result assembly.

## Tests to run

After implementing `call_gemini()`:
1. **`uv run pytest tests/test_module1.py`** — all 6 tests must pass (the live test will be skipped).
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`** — must print a reply with real token counts > 0.
3. **`uv run check.py`** — all checks must pass.

## What I will not do

- I will not change `tests/test_module1.py` (it's locked).
- I will not change any other given files (`handler.py`, `main.py`, etc.).
- I will not add extra features beyond what the requirements specify.
- I will not change the `@traceable` decorator, imports, or `MODEL_NAME`.
- I will not add logging of the API key.
