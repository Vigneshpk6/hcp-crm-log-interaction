from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import HCP, Interaction, FollowUp
from app.schemas import (
    HCPCreate,
    HCPOut,
    InteractionCreate,
    InteractionUpdate,
    InteractionOut,
    FollowUpOut,
)

router = APIRouter(tags=["interactions"])


# ---------- HCPs ----------

@router.get("/hcps", response_model=List[HCPOut])
def list_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).order_by(HCP.name).all()


@router.post("/hcps", response_model=HCPOut)
def create_hcp(payload: HCPCreate, db: Session = Depends(get_db)):
    hcp = HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


# ---------- Interactions (structured form path) ----------

@router.get("/interactions", response_model=List[InteractionOut])
def list_interactions(hcp_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Interaction).order_by(Interaction.created_at.desc())
    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    return query.all()


@router.post("/interactions", response_model=InteractionOut)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == payload.hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")

    interaction = Interaction(**payload.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


@router.patch("/interactions/{interaction_id}", response_model=InteractionOut)
def update_interaction(interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction


@router.delete("/interactions/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    # Remove any follow-ups that reference this interaction first,
    # otherwise MySQL/Postgres will reject the delete on the FK constraint.
    db.query(FollowUp).filter(FollowUp.interaction_id == interaction_id).delete()

    db.delete(interaction)
    db.commit()
    return {"status": "deleted", "id": interaction_id}

# ---------- Follow-ups ----------

@router.get("/followups", response_model=List[FollowUpOut])
def list_followups(hcp_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(FollowUp).order_by(FollowUp.due_date)
    if hcp_id:
        query = query.filter(FollowUp.hcp_id == hcp_id)
    return query.all()
