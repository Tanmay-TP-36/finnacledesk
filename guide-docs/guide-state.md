# G.U.I.D.E. State: Module 3b

**Current stage:** Finish (complete)
**Stages completed:** Start, Verification, Finish

## Module
Module 3b: Guard and agent (refusal_for and answer)

## Status
✅ Complete - All tests passed, ready to commit

## Implementation
- `guard.refusal_for()` - Detects and refuses messages asking about other employees' claims
- `agent.answer()` - LangGraph StateGraph with model step, tool step, and routing edge
- Both guardrails enforced: refusal before AI call, 4 AI call limit
