"""Run once after the server has started (so tables exist):
    python seed.py
Populates a few demo HCPs so the chat/form has something to reference.
"""
from app.database import SessionLocal, Base, engine
from app.models import HCP

Base.metadata.create_all(bind=engine)

demo_hcps = [
    dict(name="Dr. Anjali Sharma", specialty="Cardiology", hospital="Apollo Hospitals, Chennai",
         phone="9876543210", email="anjali.sharma@example.com"),
    dict(name="Dr. Ramesh Iyer", specialty="Oncology", hospital="MIOT International, Chennai",
         phone="9876500000", email="ramesh.iyer@example.com"),
    dict(name="Dr. Priya Nair", specialty="Endocrinology", hospital="Fortis Malar, Chennai",
         phone="9123456789", email="priya.nair@example.com"),
]

db = SessionLocal()
try:
    for data in demo_hcps:
        exists = db.query(HCP).filter(HCP.name == data["name"]).first()
        if not exists:
            db.add(HCP(**data))
    db.commit()
    print("Seeded demo HCPs.")
finally:
    db.close()
