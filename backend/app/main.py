from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import chat, interactions

app = FastAPI(title="AI-First CRM — HCP Log Interaction Module")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to settings.FRONTEND_ORIGIN in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # Creates tables if they don't exist yet. For real migrations, use Alembic instead.
    Base.metadata.create_all(bind=engine)


@app.get("/")
def health():
    return {"status": "ok", "service": "hcp-crm-backend"}


app.include_router(chat.router)
app.include_router(interactions.router)
