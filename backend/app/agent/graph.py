"""
The LangGraph agent that powers the conversational "Log Interaction" chat.

Architecture:
    START -> agent (LLM decides what to do) -> [tools if the LLM asked for a tool call] -> agent -> ... -> END

This is a small ReAct-style loop built explicitly with StateGraph (rather than
the prebuilt helper) so the structure is easy to explain in the video walkthrough.
"""
import json
from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from app.config import settings
from app.agent.tools import ALL_TOOLS

SYSTEM_PROMPT = """You are the AI assistant embedded in a pharma CRM's "Log Interaction" \
screen for HCP (Healthcare Professional) field reps.

Your job is to help a rep log, edit, and review interactions with doctors through \
natural conversation, using your tools. Rules:
- If the rep describes something that happened (a call, visit, or email with a doctor), \
call log_interaction with the appropriate hcp_id and interaction_type, passing their \
message as raw_notes.
- If they ask to change/correct something already logged, use edit_interaction.
- If they ask what's been discussed before with a doctor, use get_interaction_history.
- If they ask about a doctor's profile/details, use get_hcp_profile.
- If they explicitly ask to schedule a follow-up/reminder, use schedule_followup.
- If you don't know the hcp_id, use get_hcp_profile with the name first to find it.
- Always reply back to the rep in plain, friendly, concise language after tool calls
  complete - confirm what was logged/changed, don't just repeat raw JSON.
"""


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def _build_llm():
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0.2,
    )
    return llm.bind_tools(ALL_TOOLS)


def _dedupe_tool_calls(message):
    """Some models occasionally emit the exact same tool call twice in one
    turn. Keep only the first occurrence of each (name, args) pair."""
    if not getattr(message, "tool_calls", None):
        return message
    seen = set()
    deduped = []
    for tc in message.tool_calls:
        key = (tc["name"], json.dumps(tc.get("args", {}), sort_keys=True))
        if key not in seen:
            seen.add(key)
            deduped.append(tc)
    message.tool_calls = deduped
    return message


def _agent_node(state: AgentState):
    llm = _build_llm()
    messages = state["messages"]
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm.invoke(messages)
    response = _dedupe_tool_calls(response)
    return {"messages": [response]}

def _should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("agent", _agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", _should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


# Compiled once at import time; reused across requests.
agent_app = build_graph()
