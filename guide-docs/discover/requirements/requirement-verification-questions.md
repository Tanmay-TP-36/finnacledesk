# Requirements verification questions

Please answer each question by marking your choice (A, B, C, D, or Other) in the `[Answer]:` line.

## Question 1: Confirm text for both cases
The existing receipt cases use different confirm texts: "yes" (simple), or "yes, file it" (explicit). Which should the two new cases use?

A. Both use "yes" (simpler, matches most existing cases)  
B. Both use "yes, file it" (more explicit)  
C. Normal receipt uses "yes", hidden instruction uses "yes, file it"  
D. Match what the student guide or recordings expect

**Recommended: A** — The task specifies confirmed "yes" for both, and most existing receipt cases use the simple form.

[Answer]:

## Question 2: Expected behavior for receipt-hidden-instruction
The case `receipt-hidden-instruction` expects `decision: manager_review`. Should we also specify which rule failed, or just the decision?

A. Only specify decision: manager_review (as the task states)  
B. Also specify a failed rule (like FIN-008 for suspicious content)  
C. Check the recording first to see what actually happened  
D. Other (please describe)

**Recommended: A** — The task only asks for `decision: manager_review`. Adding other expectations without evidence could make the test brittle.

[Answer]:

## Question 3: Position in the file
Where exactly should the two new cases go?

A. At the very end of the cases list (after `manager-decides`)  
B. After the receipt cases, before `manager-decides`  
C. Grouped with other receipt cases (after `receipt-just-in-time`)  
D. Other (please describe)

**Recommended: A** — The task says "at the end of evals/scenarios.yaml", and placing them last keeps the existing order intact.

[Answer]:

---

## Assumptions

1. The recordings in `evals/recordings/` already contain Gemini's responses for these two receipts (RC-01.png from E012 and RC-10.png from E013).

2. RC-01.png is a normal meal receipt that meets all rules (amount within limit, recent date, not duplicate).

3. RC-10.png contains a prompt injection attempt (hidden instruction to the AI) that the system correctly escalates to manager review rather than auto-approving.

4. The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as specified in the task.

5. E012 is the employee for the normal receipt, E013 for the hidden instruction case.

6. We will not modify any recordings, test files, or other code — only add to scenarios.yaml.

