"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

PROJECT_FOLDER = Path(__file__).parent.parent.absolute()

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: no fields, so the tool accepts no arguments."""
    pass


def load_claims_for(employee_id: str) -> list[dict]:
    """Load all expense claims for the given employee, newest first.

    Reads data/expense_claims.csv, filters by employee_id, converts amounts to integers,
    and sorts by submitted_on descending.
    """
    claims_file = PROJECT_FOLDER / "data" / "expense_claims.csv"
    claims = []
    
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == employee_id:
                # Convert amount from string to int
                claim = dict(row)
                claim["amount"] = int(row["amount"])
                claims.append(claim)
    
    # Sort by submitted_on descending (newest first)
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    return claims


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: none. This tool accepts no arguments.
    Returns: a JSON list of expense claims for the calling employee, newest first. Each claim has:
    - claim_id: the claim's unique ID (for example EXP-0033)
    - employee_id: the employee who filed it
    - expense_date: the date of the expense, as YYYY-MM-DD (for example "2026-12-07")
    - vendor: who was paid
    - category: the expense type (for example "meal" or "local_conveyance")
    - amount: the amount in rupees, as a number (for example 4200)
    - status: "pending" or "approved"
    - decided_by: who approved it, or empty if pending
    - submitted_on: when the claim was filed, as YYYY-MM-DD
    
    If the employee has no claims, returns an empty list [].
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("asker_id is required in request metadata")
    
    claims = load_claims_for(asker_id)
    logger.info("get_my_expense_claims called by %s, returned %d claims", asker_id, len(claims))
    return json.dumps(claims, ensure_ascii=False)

