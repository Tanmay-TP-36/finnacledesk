# Code Generation Plan — Module 1: The Gemini Call

## File: `gemini_client.py`

### Step 1: Create the retry-decorated helper function
- [x] Write `_make_gemini_request(client, message_text, system_instruction)` helper function.
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.
- [x] Inside the helper: call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
- [x] Return the response object.
- [x] **Why this step:** The `@retry` decorator from tenacity handles the retry logic automatically. It will catch exceptions and retry up to 3 times total, waiting 1s, 2s, then 4s between attempts. After 3 failures, it raises the last exception, which we'll catch and convert to `GeminiAPIError`.

### Step 2: Implement the main `call_gemini()` function body
- [x] Start a timer: `start_time = time.time()`.
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
- [x] **Why here:** The API key is read from the environment (never hardcoded), and the client is created fresh for each call.

### Step 3: Call the helper with retry handling
- [x] Wrap the helper call in a try-except block.
- [x] Call `response = _make_gemini_request(client, message_text, system_instruction)`.
- [x] If it succeeds, continue to step 4.
- [x] If it raises an exception (after 3 failed attempts), catch it in the except block.
- [x] In the except block: raise `GeminiAPIError(f"Gemini API failed after 3 attempts: {str(e)}")`.
- [x] **Why this structure:** The helper's `@retry` decorator manages the retries. If all 3 attempts fail, tenacity raises the last exception, which we catch and convert to our custom `GeminiAPIError` that `handler.py` expects.

### Step 4: Extract the reply text
- [x] Get the reply text: `reply_text = response.text if hasattr(response, 'text') and response.text else ""`.
- [x] **Why the check:** If Gemini returns no text (empty response), we return `""` as specified in the requirements.

### Step 5: Extract token counts
- [x] Read token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] **Why direct access:** The requirements say "never estimate or invent" token counts. We read them directly from the response's metadata. These are the real values Gemini charges for, and LangSmith uses them to calculate cost.

### Step 6: Calculate duration and build result
- [x] Stop the timer: `duration = time.time() - start_time`.
- [x] Build the result dict:
  ```python
  return {
      "reply": reply_text,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```
- [x] **Why this format:** `handler.py` expects this exact structure: `result["reply"]`, `result["usage_metadata"]`, and `result["duration"]`. The duration includes all retry waits because we started the timer before the first attempt.

### Step 7: Verify the implementation
- [x] Check that the `@traceable` decorator above `call_gemini()` is unchanged.
- [x] Check that all imports at the top of the file are unchanged.
- [x] Check that `MODEL_NAME` and `GeminiAPIError` are unchanged.
- [x] **Why this check:** The workflow rules say the given code (decorator, imports, constants) must stay exactly as it is. Only the function body changes.

## Implementation notes

**Retry behavior explained:**
- Tenacity's `@retry` decorator wraps the helper function.
- On the first exception, it waits 1 second (min=1), then tries again.
- On the second exception, it waits 2 seconds (exponential growth: 1 * 2^1), then tries a third time.
- On the third exception, it waits up to 4 seconds (max=4), but since we've hit 3 attempts (stop_after_attempt(3)), it stops and raises the exception.
- The main function catches that final exception and raises `GeminiAPIError`.

**Duration measurement:**
- The timer starts before we call the helper (before the first attempt).
- The timer stops after the helper returns (after success or final failure).
- This means the duration includes all retry waits, which is the real wall-clock time the caller waits for a result.

**Token counts:**
- These come directly from `response.usage_metadata` with no modification.
- The `@traceable` decorator on `call_gemini()` reads them from the returned dict's `usage_metadata` key and reports them to LangSmith for cost tracking.
