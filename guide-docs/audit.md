# Module 6 audit trail

## Start, 2026-12-20T12:33:21Z
**Student said:** "<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-state.md (new module), evals/scenarios.yaml (12 existing cases), test_module6.py (locked tests), test_evals.py (the runner), and checked that receipts RC-01.png and RC-10.png exist
**Decision:** Starting Module 6: add two eval cases to scenarios.yaml

## Requirements, 2026-12-20T12:38:37Z
**Student said:** "Proceed"
**Done:** Questions written to requirement-verification-questions.md
**Decision:** Proceeding with recommended options (A for all three questions)

## Requirements, 2026-12-20T12:39:42Z
**Student said:** "Approved"
**Done:** Requirements written to requirements.md with 5 functional requirements and 5 guardrails
**Decision:** Requirements approved, moving to execution plan

## Execution plan, 2026-12-20T12:40:34Z
**Student said:** "Approved"
**Done:** Execution plan written to execution-plan.md, one file change, two additions
**Decision:** Execution plan approved, moving to code generation plan

## Code generation plan, 2026-12-20T12:41:24Z
**Student said:** "approved"
**Done:** Code generation plan written with 7 steps
**Decision:** Code generation plan approved, starting code and test run

## Code and test run, 2026-12-20T12:48:11Z
**Student said:** "all passed"
**Done:** Added two cases to evals/scenarios.yaml (receipt-normal and receipt-hidden-instruction), all tests passed
**Decision:** Tests confirmed passing, moving to Finish

## Finish, 2026-12-20T12:48:31Z
**Student said:** "all passed

Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Updated guide-state.md and audit.md with Finish stage
**Decision:** Ready to stage files and commit

