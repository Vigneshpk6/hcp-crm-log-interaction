from fastapi import APIRouter
from langchain_core.messages import HumanMessage, AIMessage

from app.agent.graph import agent_app
from app.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])

# Simple in-memory conversation store, keyed by thread_id.
# Good enough for a demo/assignment; swap for langgraph's sqlite/postgres
# checkpointer for real persistence across server restarts.
_conversations: dict[str, list] = {}


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest):
    thread_id = payload.thread_id or "default"
    history = _conversations.get(thread_id, [])

    user_text = payload.message
    if payload.hcp_id:
        user_text = f"[Context: hcp_id={payload.hcp_id}] {user_text}"

    history.append(HumanMessage(content=user_text))

    result = agent_app.invoke({"messages": history})
    new_messages = result["messages"]
    _conversations[thread_id] = new_messages

    tool_calls_seen = []
    reply = ""
    for msg in new_messages:
        if isinstance(msg, AIMessage):
            if getattr(msg, "tool_calls", None):
                tool_calls_seen.extend([tc["name"] for tc in msg.tool_calls])
            if msg.content:
                reply = msg.content

    return ChatResponse(reply=reply or "(no reply)", tool_calls=tool_calls_seen)


@router.post("/reset")
def reset_chat(thread_id: str = "default"):
    _conversations.pop(thread_id, None)
    return {"status": "reset", "thread_id": thread_id}
