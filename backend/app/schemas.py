import datetime as dt
from typing import Optional, List

from pydantic import BaseModel


class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    hospital: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPOut(HCPBase):
    id: int
    created_at: dt.datetime

    class Config:
        from_attributes = True


class InteractionCreate(BaseModel):
    hcp_id: int
    interaction_type: str  # call, visit, email
    raw_notes: Optional[str] = None
    products_discussed: Optional[str] = None


class InteractionUpdate(BaseModel):
    interaction_type: Optional[str] = None
    raw_notes: Optional[str] = None
    products_discussed: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None


class InteractionOut(BaseModel):
    id: int
    hcp_id: int
    interaction_type: str
    raw_notes: Optional[str] = None
    summary: Optional[str] = None
    products_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    entities: Optional[str] = None
    created_at: dt.datetime
    updated_at: dt.datetime

    class Config:
        from_attributes = True


class FollowUpOut(BaseModel):
    id: int
    hcp_id: int
    interaction_id: Optional[int] = None
    note: Optional[str] = None
    due_date: Optional[dt.datetime] = None
    is_done: int

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str
    hcp_id: Optional[int] = None  # optional context: which HCP this chat is about
    thread_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    reply: str
    tool_calls: List[str] = []
