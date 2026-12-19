# Guide State - Module 3a

**Current stage:** Finish
**Stages completed:** Requirements, Execution Plan, Code Generation Plan, Code and Test Run

This module adds the `get_my_expense_claims` tool to the MCP server.

## Completed Stages

1. **Requirements** - Wrote requirements with 6 functional requirements, 3 guardrails, and testing table
2. **Execution Plan** - Planned to modify only server.py, adding Pydantic model, helper function, and tool
3. **Code Generation Plan** - 6 steps to implement the tool following the search_handbook pattern
4. **Code and Test Run** - Implemented the code, all tests pass

## Ready for Finish

All success criteria met:
- `uv run pytest tests/test_module3a.py` passes
- `uv run tools_check.py --as E017` lists EXP-0033 only
- `uv run tools_check.py --as E012` lists only E012's claims
- `uv run check.py` passes every line
