import os
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, DateTime, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", BASE_DIR / "uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'panda_world.db'}")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://") and "+psycopg" not in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class Invitation(Base):
    __tablename__ = "invitations"
    id: Mapped[str] = mapped_column(String(12), primary_key=True, default=lambda: uuid4().hex[:8])
    owner_telegram_id: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(80), default="To‘y")
    theme: Mapped[str] = mapped_column(String(80), default="Winter Love")
    title: Mapped[str] = mapped_column(String(160))
    names: Mapped[str] = mapped_column(String(160), default="")
    event_date: Mapped[str] = mapped_column(String(40), default="")
    place: Mapped[str] = mapped_column(String(300), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class BaseGuest(Base):
    __tablename__ = "guests"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    invitation_id: Mapped[str] = mapped_column(String(12), index=True)
    name: Mapped[str] = mapped_column(String(120))
    token: Mapped[str] = mapped_column(String(40), unique=True, index=True, default=lambda: uuid4().hex[:16])

Base.metadata.create_all(engine)
app = FastAPI(title="Panda World API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "*").split(","), allow_methods=["*"], allow_headers=["*"])
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

class InvitationIn(BaseModel):
    event_type: str = Field(default="To‘y", max_length=80)
    theme: str = Field(default="Winter Love", max_length=80)
    title: str = Field(min_length=1, max_length=160)
    names: str = Field(default="", max_length=160)
    event_date: str = Field(default="", max_length=40)
    place: str = Field(default="", max_length=300)
    owner_telegram_id: str | None = None

class GuestIn(BaseModel):
    names: list[str] = Field(min_length=1, max_length=200)

def pack(item):
    return {"id": item.id, "event_type": item.event_type, "theme": item.theme, "title": item.title, "names": item.names, "event_date": item.event_date, "place": item.place, "created_at": item.created_at.isoformat()}

@app.get("/api/health")
def health():
    return {"ok": True, "service": "panda-world-api"}

@app.post("/api/invitations", status_code=201)
def create_invitation(payload: InvitationIn):
    with SessionLocal() as db:
        item = Invitation(**payload.model_dump())
        db.add(item); db.commit(); db.refresh(item)
        return pack(item)

@app.get("/api/invitations")
def list_invitations(owner_telegram_id: str | None = None):
    with SessionLocal() as db:
        query = select(Invitation).order_by(Invitation.created_at.desc())
        if owner_telegram_id:
            query = query.where(Invitation.owner_telegram_id == owner_telegram_id)
        return [pack(x) for x in db.scalars(query).all()]

@app.get("/api/invitations/{invitation_id}")
def get_invitation(invitation_id: str):
    with SessionLocal() as db:
        item = db.get(Invitation, invitation_id)
        if not item: raise HTTPException(404, "Taklifnoma topilmadi")
        return pack(item)

@app.post("/api/invitations/{invitation_id}/guests", status_code=201)
def create_guests(invitation_id: str, payload: GuestIn):
    with SessionLocal() as db:
        if not db.get(Invitation, invitation_id): raise HTTPException(404, "Taklifnoma topilmadi")
        created = []
        for name in payload.names:
            clean = name.strip()
            if not clean: continue
            guest = BaseGuest(invitation_id=invitation_id, name=clean)
            db.add(guest); db.flush()
            created.append({"name": guest.name, "token": guest.token})
        db.commit()
        return created

@app.get("/api/guest/{token}")
def get_guest_invitation(token: str):
    with SessionLocal() as db:
        guest = db.scalar(select(BaseGuest).where(BaseGuest.token == token))
        if not guest: raise HTTPException(404, "Mehmon havolasi topilmadi")
        invitation = db.get(Invitation, guest.invitation_id)
        return {"guest_name": guest.name, "invitation": pack(invitation)}

@app.post("/api/uploads", status_code=201)
async def upload_media(file: UploadFile = File(...)):
    allowed = {"image/jpeg", "image/png", "image/webp", "video/mp4", "video/webm"}
    if file.content_type not in allowed: raise HTTPException(415, "Faqat JPG, PNG, WEBP yoki MP4/WEBM fayl yuklash mumkin")
    suffix = Path(file.filename or "").suffix.lower()[:10]
    filename = f"{uuid4().hex}{suffix}"
    destination = UPLOAD_DIR / filename
    size = 0
    with destination.open("wb") as output:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > 50 * 1024 * 1024:
                destination.unlink(missing_ok=True)
                raise HTTPException(413, "Fayl hajmi 50 MB dan oshmasin")
            output.write(chunk)
    return {"filename": filename, "url": f"/uploads/{filename}", "size": size}
