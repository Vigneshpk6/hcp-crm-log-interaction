import datetime as dt

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class HCP(Base):
    """A Healthcare Professional (doctor) that field reps interact with."""

    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(255), nullable=True)
    hospital = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp", cascade="all, delete-orphan")
    followups = relationship("FollowUp", back_populates="hcp", cascade="all, delete-orphan")


class Interaction(Base):
    """A single logged interaction (call / visit / email) with an HCP."""

    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)

    interaction_type = Column(String(50), nullable=False)  # call, visit, email
    raw_notes = Column(Text, nullable=True)  # what the rep originally said/typed
    summary = Column(Text, nullable=True)  # LLM-generated summary
    products_discussed = Column(String(500), nullable=True)
    sentiment = Column(String(50), nullable=True)  # positive, neutral, negative
    entities = Column(Text, nullable=True)  # JSON string of extracted entities

    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")


class FollowUp(Base):
    """A scheduled follow-up task tied to an HCP."""

    __tablename__ = "followups"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=True)

    note = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=True)
    is_done = Column(Integer, default=0)  # 0 = pending, 1 = done

    created_at = Column(DateTime, default=dt.datetime.utcnow)

    hcp = relationship("HCP", back_populates="followups")
