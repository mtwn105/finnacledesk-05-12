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
    """No inputs: the asker comes from request metadata, never from the model."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. The employee is identified from the request metadata set by the desk.

    Returns: a JSON array of the employee's expense claims, sorted by expense_date newest first.
    Each claim has these fields:
    - claim_id: the claim identifier (e.g., "EXP-0033")
    - employee_id: the employee's ID (e.g., "E017")
    - expense_date: date of the expense in YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: vendor name (e.g., "The Bay Leaf")
    - category: expense category (e.g., "client_entertainment", "meal", "local_conveyance")
    - amount: amount in rupees as an integer (e.g., 4200)
    - status: claim status (e.g., "approved", "pending")
    - decided_by: who approved the claim, or empty if pending (e.g., "AUTO-001" or "")
    - submitted_on: date the claim was submitted in YYYY-MM-DD format (e.g., "2026-12-08")

    Returns an empty array [] if the employee has no claims.
    """
    # Step 4: Read and validate the asker
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("Missing asker in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        
        # Step 6: Filter and sort claims
        claims = [row for row in reader if row["employee_id"] == asker_id]
        sorted_claims = sorted(claims, key=lambda c: c["expense_date"], reverse=True)
    
    # Step 7: Return as JSON
    return json.dumps(sorted_claims, ensure_ascii=False)

