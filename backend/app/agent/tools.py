"""
The 5 LangGraph tools for the HCP Log Interaction agent.

Required by the assignment:
  1. log_interaction  - capture a new interaction, using the LLM to summarize + extract entities
  2. edit_interaction - modify a previously logged interaction
Additional tools (need >= 5 total):
  3. get_hcp_profile       - look up an HCP's details
  4. get_interaction_history - list past interactions for an HCP
  5. schedule_followup    - create a follow-up reminder tied to an HCP / interaction
"""
import json
import datetime as dt
from typing import Optional

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

from app.config import settings
from app.database import SessionLocal
from app.models import HCP, Interaction, FollowUp

# A small, cheap LLM call used *inside* the log_interaction tool for
# summarization / entity extraction (separate from the main agent LLM call).
_extraction_llm = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.GROQ_MODEL,
    temperature=0,
)


def _extract_details(raw_notes: str) -> dict:
    """Ask the LLM to summarize the interaction and pull out structured entities."""
    prompt = f"""You are a CRM assistant for pharmaceutical field reps.
Given the following raw notes from a rep about a conversation with a doctor (HCP),
return ONLY a JSON object (no markdown, no commentary) with these keys:
  "summary": a 1-2 sentence professional summary
  "sentiment": one of "positive", "neutral", "negative"
  "products_discussed": comma separated product/drug names mentioned, or "" if none
  "follow_up_needed": true or false
  "follow_up_note": short description of the follow-up if needed, else ""

Raw notes: \"\"\"{raw_notes}\"\"\"
"""
    response = _extraction_llm.invoke(prompt)
    text = response.content.strip()
    # Be defensive: strip code fences if the model adds them anyway
    if text.startswith("```"):
        text = text.strip("`")
        text = text.split("\n", 1)[-1] if "\n" in text else text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "summary": raw_notes[:200],
            "sentiment": "neutral",
            "products_discussed": "",
            "follow_up_needed": False,
            "follow_up_note": "",
        }


class LogInteractionArgs(BaseModel):
    hcp_id: int = Field(description="The ID of the HCP (doctor) this interaction is with")
    interaction_type: str = Field(description="One of: call, visit, email")
    raw_notes: str = Field(description="Free-text notes describing what happened in the interaction")


@tool("log_interaction", args_schema=LogInteractionArgs)
def log_interaction(hcp_id: int, interaction_type: str, raw_notes: str) -> str:
    """Log a new interaction with an HCP. Uses the LLM to summarize the notes,
    detect sentiment, extract mentioned products, and flag whether a follow-up
    is needed."""
    db = SessionLocal()
    try:
        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
        if not hcp:
            return f"Error: no HCP found with id {hcp_id}."

        details = _extract_details(raw_notes)

        interaction = Interaction(
            hcp_id=hcp_id,
            interaction_type=interaction_type,
            raw_notes=raw_notes,
            summary=details.get("summary", ""),
            sentiment=details.get("sentiment", "neutral"),
            products_discussed=details.get("products_discussed", ""),
            entities=json.dumps(details),
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        followup_msg = ""
        if details.get("follow_up_needed"):
            followup = FollowUp(
                hcp_id=hcp_id,
                interaction_id=interaction.id,
                note=details.get("follow_up_note", "Follow up on last interaction"),
                due_date=dt.datetime.utcnow() + dt.timedelta(days=7),
            )
            db.add(followup)
            db.commit()
            followup_msg = f" A follow-up was also scheduled: '{followup.note}'."

        return (
            f"Logged interaction #{interaction.id} with {hcp.name} ({interaction_type}). "
            f"Summary: {interaction.summary}. Sentiment: {interaction.sentiment}."
            f"{followup_msg}"
        )
    finally:
        db.close()


class EditInteractionArgs(BaseModel):
    interaction_id: int = Field(description="The ID of the interaction to edit")
    raw_notes: Optional[str] = Field(default=None, description="New/updated free-text notes, if changing them")
    interaction_type: Optional[str] = Field(default=None, description="New interaction type, if changing it")
    products_discussed: Optional[str] = Field(default=None, description="Updated products discussed")


@tool("edit_interaction", args_schema=EditInteractionArgs)
def edit_interaction(
    interaction_id: int,
    raw_notes: Optional[str] = None,
    interaction_type: Optional[str] = None,
    products_discussed: Optional[str] = None,
) -> str:
    """Edit/modify a previously logged interaction. If raw_notes changes,
    the summary and sentiment are re-generated by the LLM."""
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"Error: no interaction found with id {interaction_id}."

        if raw_notes:
            interaction.raw_notes = raw_notes
            details = _extract_details(raw_notes)
            interaction.summary = details.get("summary", interaction.summary)
            interaction.sentiment = details.get("sentiment", interaction.sentiment)
            if not products_discussed:
                interaction.products_discussed = details.get(
                    "products_discussed", interaction.products_discussed
                )
            interaction.entities = json.dumps(details)

        if interaction_type:
            interaction.interaction_type = interaction_type
        if products_discussed:
            interaction.products_discussed = products_discussed

        interaction.updated_at = dt.datetime.utcnow()
        db.commit()
        db.refresh(interaction)

        return (
            f"Interaction #{interaction.id} updated. "
            f"Type: {interaction.interaction_type}. Summary: {interaction.summary}."
        )
    finally:
        db.close()


class GetHCPProfileArgs(BaseModel):
    hcp_id: Optional[int] = Field(default=None, description="ID of the HCP to look up")
    name: Optional[str] = Field(default=None, description="Name (or partial name) of the HCP to look up")


@tool("get_hcp_profile", args_schema=GetHCPProfileArgs)
def get_hcp_profile(hcp_id: Optional[int] = None, name: Optional[str] = None) -> str:
    """Look up an HCP's profile (specialty, hospital, contact info) by id or name."""
    db = SessionLocal()
    try:
        query = db.query(HCP)
        if hcp_id:
            hcp = query.filter(HCP.id == hcp_id).first()
        elif name:
            hcp = query.filter(HCP.name.ilike(f"%{name}%")).first()
        else:
            return "Error: provide either hcp_id or name."

        if not hcp:
            return "No matching HCP found."

        return (
            f"HCP #{hcp.id}: {hcp.name}, {hcp.specialty or 'unknown specialty'}, "
            f"{hcp.hospital or 'unknown hospital'}. Contact: {hcp.phone or '-'} / {hcp.email or '-'}."
        )
    finally:
        db.close()


class GetInteractionHistoryArgs(BaseModel):
    hcp_id: int = Field(description="ID of the HCP whose interaction history to fetch")
    limit: int = Field(default=5, description="Max number of recent interactions to return")


@tool("get_interaction_history", args_schema=GetInteractionHistoryArgs)
def get_interaction_history(hcp_id: int, limit: int = 5) -> str:
    """Fetch the most recent logged interactions for a given HCP."""
    db = SessionLocal()
    try:
        interactions = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp_id)
            .order_by(Interaction.created_at.desc())
            .limit(limit)
            .all()
        )
        if not interactions:
            return "No interactions logged yet for this HCP."

        lines = [
            f"#{i.id} [{i.interaction_type}] {i.created_at.date()}: {i.summary or i.raw_notes}"
            for i in interactions
        ]
        return "Recent interactions:\n" + "\n".join(lines)
    finally:
        db.close()


class ScheduleFollowUpArgs(BaseModel):
    hcp_id: int = Field(description="ID of the HCP to schedule the follow-up for")
    note: str = Field(description="What the follow-up is about")
    days_from_now: int = Field(default=7, description="How many days from now the follow-up is due")
    interaction_id: Optional[int] = Field(default=None, description="Related interaction ID, if any")


@tool("schedule_followup", args_schema=ScheduleFollowUpArgs)
def schedule_followup(
    hcp_id: int, note: str, days_from_now: int = 7, interaction_id: Optional[int] = None
) -> str:
    """Schedule a follow-up task/reminder for an HCP, optionally linked to a specific interaction."""
    db = SessionLocal()
    try:
        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
        if not hcp:
            return f"Error: no HCP found with id {hcp_id}."

        due = dt.datetime.utcnow() + dt.timedelta(days=days_from_now)
        followup = FollowUp(hcp_id=hcp_id, interaction_id=interaction_id, note=note, due_date=due)
        db.add(followup)
        db.commit()
        db.refresh(followup)

        return f"Follow-up #{followup.id} scheduled for {hcp.name} on {due.date()}: {note}"
    finally:
        db.close()


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    get_hcp_profile,
    get_interaction_history,
    schedule_followup,
]
