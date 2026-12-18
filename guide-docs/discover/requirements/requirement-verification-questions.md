# Requirement Verification Questions — Module 1

These questions help me confirm how to build `call_gemini()` correctly.  
Please fill in an `[Answer]:` line under each question.

---

## Q1 — What should `call_gemini()` return when Gemini's response has no text?

The docstring says return `""` for the reply if there is none. The module rules agree.  
I will follow that. No decision needed from you here — this is my **assumption**: if `response.text` is empty or missing, the reply field in the returned dict will be `""`.

**Assumption confirmed unless you say otherwise.**

---

## Q2 — Should the retry wait apply only between real network calls, or also between the attempts made by the fake Gemini in tests?

A. The retry wait should run in tests too (tests will be slow).  
B. ✅ **The retry wait should be skipped in tests** — the fake raises an in-process exception, so a real wait is wasteful; tenacity's `wait_exponential` already starts at the `min` value (1 s), which would slow every test run.  
C. The module rules decide — I should follow them exactly regardless of test speed.  
D. Other (please describe).

**My recommendation: B.** The rules say `wait_exponential(multiplier=1, min=1, max=4)`. The tests will still pass with a 1-second wait on the retry, but that adds 1 second to the test suite. Because the prompt names exactly these tenacity settings, I will **use them as given** (option C is actually the right read of the rules). No action needed from you; I will use the exact settings the prompt specifies and accept the minor test slowdown.

**Assumption: I will use `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` exactly as the rules say.**

---

## Q3 — The module names the model as `MODEL_NAME = "gemini-3.5-flash-lite"`. Should I treat this as final?

A. ✅ **Yes — use whatever is in `MODEL_NAME`; don't change it.**  
B. No — check PyPI/the Gemini model list and update it if the name is wrong.  
C. Use `gemini-1.5-flash` instead, which is a known stable model name.  
D. Other (please describe).

**My recommendation: A.** The rules say to follow library versions as they are and check only if I believe one is wrong. The model name in `gemini_client.py` is `MODEL_NAME`; I will use that constant, not hardcode a name, so if you change it later the code still works.

[Answer]:

---

## Q4 — Where exactly should the duration clock start and stop?

A. ✅ **Start just before the first attempt; stop after the last attempt (success or final failure).** This includes all retry waits in the duration, which is the real wall-clock cost from the caller's point of view.  
B. Start and stop only around the successful attempt (no retry time).  
C. The docstring says "seconds the call took, including any retries" — follow that.  
D. Other (please describe).

**My recommendation: A / C (they are the same thing).** The docstring is explicit: "including any retries." I will start `time.time()` before the first attempt and stop it after success or final failure.

[Answer]:

---

## Assumptions I am making (no answer needed)

1. `response.text` is the correct attribute for the reply text in the `google-genai` SDK. (I confirmed this from the given test: `FakeClient.generate_content` returns `SimpleNamespace(text="Hello from Gemini.", usage_metadata=usage)`.)
2. `usage_metadata.prompt_token_count`, `.candidates_token_count`, and `.total_token_count` are the correct attribute names. (Confirmed from the same fake.)
3. The `@traceable` decorator and all imports above `call_gemini()` stay exactly as given — I will only write code inside the function body.
4. No other file needs to change for this module.
5. The module does not ask for user stories, so I will skip that stage.
