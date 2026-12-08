import hashlib
import hmac
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl
from uuid import uuid4

from fastapi import FastAPI, HTTPException, UploadFile, File, Header, Query, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, DateTime, LargeBinary, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, Update
from telegram.ext import Application as TelegramApplication, CommandHandler, ContextTypes

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'panda_world.db'}")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://") and "+psycopg" not in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class Invitation(Base):
    __tablename__ = "invitations"
    id: Mapped[str] = mapped_column(String(12), primary_key=True, default=lambda: uuid4().hex[:8])
    owner_telegram_id: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(80), default="To‘y")
    theme: Mapped[str] = mapped_column(String(80), default="Winter Love")
    title: Mapped[str] = mapped_column(String(160))
    names: Mapped[str] = mapped_column(String(160), default="")
    event_date: Mapped[str] = mapped_column(String(40), default="")
    place: Mapped[str] = mapped_column(String(300), default="")
    panda_style: Mapped[str] = mapped_column(String(40), default="classic")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Guest(Base):
    __tablename__ = "guests"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    invitation_id: Mapped[str] = mapped_column(String(12), index=True)
    name: Mapped[str] = mapped_column(String(120))
    token: Mapped[str] = mapped_column(String(40), unique=True, index=True, default=lambda: uuid4().hex)

class GuestResponse(Base):
    __tablename__ = "guest_responses"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    guest_id: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    note: Mapped[str] = mapped_column(String(500), default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Media(Base):
    __tablename__ = "media"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    invitation_id: Mapped[str] = mapped_column(String(12), index=True)
    filename: Mapped[str] = mapped_column(String(180))
    content_type: Mapped[str] = mapped_column(String(80))
    data: Mapped[bytes] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Museum(Base):
    __tablename__ = "museums"
    id: Mapped[str] = mapped_column(String(12), primary_key=True, default=lambda: uuid4().hex[:8])
    owner_telegram_id: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), default="")
    access_token: Mapped[str] = mapped_column(String(40), unique=True, index=True, default=lambda: uuid4().hex)

class Exhibit(Base):
    __tablename__ = "exhibits"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    museum_id: Mapped[str] = mapped_column(String(12), index=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), default="")
    filename: Mapped[str | None] = mapped_column(String(180), nullable=True)
    content_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    data: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)

Base.metadata.create_all(engine)
# Safe additive migration for databases created by earlier Panda World versions.
try:
    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE invitations ADD COLUMN panda_style VARCHAR(40) DEFAULT 'classic'"))
except Exception:
    pass

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    webapp_url = os.getenv("WEBAPP_URL", "https://panda-world.onrender.com")
    keyboard = [[InlineKeyboardButton("🐼 Panda World'ni ochish", web_app=WebAppInfo(url=webapp_url))]]
    await update.message.reply_text(
        "Assalomu alaykum! 🐼\\nPanda World — virtual muzey va shaxsiy taklifnomalar olami.\\n\\nBoshlash uchun ilovani oching:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

@asynccontextmanager
async def lifespan(app: FastAPI):
    telegram_app = None
    if BOT_TOKEN:
        telegram_app = TelegramApplication.builder().token(BOT_TOKEN).build()
        telegram_app.add_handler(CommandHandler("start", start_command))
        await telegram_app.initialize()
        await telegram_app.start()
        await telegram_app.updater.start_polling()
        app.state.telegram_bot = "running"
    else:
        app.state.telegram_bot = "waiting_for_bot_token"
    yield
    if telegram_app:
        await telegram_app.updater.stop()
        await telegram_app.stop()
        await telegram_app.shutdown()

app = FastAPI(title="Panda World API", version="1.0.0", lifespan=lifespan)
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "https://panda-world.onrender.com").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["https://panda-world.onrender.com"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-Telegram-Init-Data"],
)
UPLOAD_LIMIT = 10 * 1024 * 1024
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

class InvitationIn(BaseModel):
    event_type: str = Field(default="To‘y", max_length=80)
    theme: str = Field(default="Winter Love", max_length=80)
    title: str = Field(min_length=1, max_length=160)
    names: str = Field(default="", max_length=160)
    event_date: str = Field(default="", max_length=40)
    place: str = Field(default="", max_length=300)
    panda_style: str = Field(default="classic", pattern="^(classic|winter|royal|birthday|wedding|explorer)$")

class GuestIn(BaseModel):
    names: list[str] = Field(min_length=1, max_length=200)

class RSVPIn(BaseModel):
    status: str = Field(pattern="^(yes|no|maybe)$")
    note: str = Field(default="", max_length=500)

def telegram_user_id(init_data: str | None) -> str:
    # Never expose shared demo data on the public production API.
    if not BOT_TOKEN:
        raise HTTPException(503, "Bot hali ulanmagan. Render Environment bo‘limida BOT_TOKEN sozlang.")
    if not init_data:
        raise HTTPException(401, "Telegram orqali qayta kiring")
    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = pairs.pop("hash", "")
        auth_date = int(pairs.get("auth_date", "0"))
        if not received_hash or abs(datetime.now(timezone.utc).timestamp() - auth_date) > 86400:
            raise ValueError("expired")
        data_check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        expected = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, received_hash):
            raise ValueError("signature")
        import json
        user = json.loads(pairs["user"])
        return str(user["id"])
    except Exception:
        raise HTTPException(401, "Telegram tasdiqlash ma’lumoti noto‘g‘ri yoki eskirgan")

def pack(item: Invitation):
    return {
        "id": item.id, "event_type": item.event_type, "theme": item.theme,
        "title": item.title, "names": item.names, "event_date": item.event_date,
        "place": item.place, "panda_style": getattr(item, "panda_style", "classic"), "created_at": item.created_at.isoformat(),
    }

@app.get("/")
def root():
    return {"service": "Panda World API", "docs": "/docs", "health": "/api/health"}

@app.get("/api/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"ok": True, "database": "connected", "telegram_bot": getattr(app.state, "telegram_bot", "unknown"), "service": "panda-world-api"}
    except Exception as exc:
        raise HTTPException(503, f"Database connection failed: {type(exc).__name__}")

@app.post("/api/invitations", status_code=201)
def create_invitation(payload: InvitationIn, x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        item = Invitation(owner_telegram_id=owner_id, **payload.model_dump())
        db.add(item)
        db.commit()
        db.refresh(item)
        return pack(item)

@app.get("/api/invitations")
def list_invitations(x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        query = select(Invitation).where(Invitation.owner_telegram_id == owner_id).order_by(Invitation.created_at.desc())
        return [pack(x) for x in db.scalars(query).all()]

@app.get("/api/invitations/{invitation_id}")
def get_invitation(invitation_id: str, x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        item = db.scalar(select(Invitation).where(Invitation.id == invitation_id, Invitation.owner_telegram_id == owner_id))
        if not item:
            raise HTTPException(404, "Taklifnoma topilmadi")
        return pack(item)

@app.post("/api/invitations/{invitation_id}/guests", status_code=201)
def create_guests(invitation_id: str, payload: GuestIn, x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        invitation = db.scalar(select(Invitation).where(Invitation.id == invitation_id, Invitation.owner_telegram_id == owner_id))
        if not invitation:
            raise HTTPException(404, "Taklifnoma topilmadi")
        created = []
        for name in payload.names:
            clean = name.strip()[:120]
            if not clean:
                continue
            guest = Guest(invitation_id=invitation_id, name=clean)
            db.add(guest)
            db.flush()
            created.append({"name": guest.name, "token": guest.token})
        db.commit()
        return created

@app.get("/api/guest/{token}")
def get_guest_invitation(token: str):
    with SessionLocal() as db:
        guest = db.scalar(select(Guest).where(Guest.token == token))
        if not guest:
            raise HTTPException(404, "Mehmon havolasi topilmadi")
        invitation = db.get(Invitation, guest.invitation_id)
        if not invitation:
            raise HTTPException(404, "Taklifnoma topilmadi")
        return {"guest_name": guest.name, "invitation": pack(invitation)}

@app.post("/api/guest/{token}/rsvp")
def respond_to_invitation(token: str, payload: RSVPIn):
    with SessionLocal() as db:
        guest = db.scalar(select(Guest).where(Guest.token == token))
        if not guest:
            raise HTTPException(404, "Mehmon havolasi topilmadi")
        response = db.scalar(select(GuestResponse).where(GuestResponse.guest_id == guest.id))
        if response is None:
            response = GuestResponse(guest_id=guest.id)
            db.add(response)
        response.status = payload.status
        response.note = payload.note.strip()
        response.updated_at = datetime.utcnow()
        db.commit()
        return {"ok": True, "status": response.status, "message": "Javobingiz saqlandi. Rahmat!"}

@app.get("/api/invitations/{invitation_id}/responses")
def invitation_responses(invitation_id: str, x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        invitation = db.scalar(select(Invitation).where(
            Invitation.id == invitation_id,
            Invitation.owner_telegram_id == owner_id,
        ))
        if not invitation:
            raise HTTPException(404, "Taklifnoma topilmadi")
        guests = db.scalars(select(Guest).where(Guest.invitation_id == invitation_id)).all()
        result = []
        for guest in guests:
            response = db.scalar(select(GuestResponse).where(GuestResponse.guest_id == guest.id))
            result.append({
                "name": guest.name,
                "status": response.status if response else "pending",
                "note": response.note if response else "",
                "updated_at": response.updated_at.isoformat() if response and response.updated_at else None,
            })
        return {
            "invitation": pack(invitation),
            "total": len(result),
            "yes": sum(1 for x in result if x["status"] == "yes"),
            "maybe": sum(1 for x in result if x["status"] == "maybe"),
            "no": sum(1 for x in result if x["status"] == "no"),
            "pending": sum(1 for x in result if x["status"] == "pending"),
            "guests": result,
        }

@app.post("/api/invitations/{invitation_id}/media", status_code=201)
async def upload_media(
    invitation_id: str,
    file: UploadFile = File(...),
    x_telegram_init_data: str | None = Header(default=None),
):
    owner_id = telegram_user_id(x_telegram_init_data)
    allowed = {"image/jpeg", "image/png", "image/webp", "video/mp4", "video/webm"}
    if file.content_type not in allowed:
        raise HTTPException(415, "Faqat JPG, PNG, WEBP yoki MP4/WEBM fayl yuklash mumkin")
    data = await file.read(UPLOAD_LIMIT + 1)
    if len(data) > UPLOAD_LIMIT:
        raise HTTPException(413, "Fayl hajmi 10 MB dan oshmasin")
    with SessionLocal() as db:
        invitation = db.scalar(select(Invitation).where(Invitation.id == invitation_id, Invitation.owner_telegram_id == owner_id))
        if not invitation:
            raise HTTPException(404, "Taklifnoma topilmadi")
        media = Media(
            invitation_id=invitation_id,
            filename=(file.filename or "media")[:180],
            content_type=file.content_type,
            data=data,
        )
        db.add(media)
        db.commit()
        db.refresh(media)
        return {"id": media.id, "url": f"/api/media/{media.id}", "filename": media.filename}

@app.get("/api/media/{media_id}")
def get_media(media_id: str):
    with SessionLocal() as db:
        media = db.get(Media, media_id)
        if not media:
            raise HTTPException(404, "Media topilmadi")
        return Response(content=media.data, media_type=media.content_type, headers={"Cache-Control": "public, max-age=86400"})


class MuseumIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=1000)

def pack_museum(item: Museum):
    return {"id": item.id, "name": item.name, "description": item.description, "token": item.access_token}

def pack_exhibit(item: Exhibit):
    return {"id": item.id, "title": item.title, "description": item.description,
            "media_url": f"/api/museum-media/{item.id}" if item.data else None,
            "content_type": item.content_type}

@app.post("/api/museums", status_code=201)
def create_museum(payload: MuseumIn, x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        item = Museum(owner_telegram_id=owner_id, name=payload.name.strip(), description=payload.description.strip())
        db.add(item); db.commit(); db.refresh(item)
        return pack_museum(item)

@app.get("/api/museums")
def list_museums(x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        items = db.scalars(select(Museum).where(Museum.owner_telegram_id == owner_id).order_by(Museum.id.desc())).all()
        return [pack_museum(x) for x in items]

@app.post("/api/museums/{museum_id}/exhibits", status_code=201)
async def add_exhibit(museum_id: str, title: str = Form(..., max_length=120),
    description: str = Form("", max_length=1000), file: UploadFile | None = File(default=None),
    x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    data = None; filename = None; content_type = None
    if file and file.filename:
        allowed = {"image/jpeg", "image/png", "image/webp", "video/mp4", "video/webm"}
        if file.content_type not in allowed: raise HTTPException(415, "Faqat JPG, PNG, WEBP yoki MP4/WEBM fayl yuklang")
        data = await file.read(UPLOAD_LIMIT + 1)
        if len(data) > UPLOAD_LIMIT: raise HTTPException(413, "Fayl hajmi 10 MB dan oshmasin")
        filename = (file.filename or "media")[:180]; content_type = file.content_type
    with SessionLocal() as db:
        museum = db.scalar(select(Museum).where(Museum.id == museum_id, Museum.owner_telegram_id == owner_id))
        if not museum: raise HTTPException(404, "Muzey topilmadi")
        item = Exhibit(museum_id=museum_id, title=title.strip(), description=description.strip(),
                       filename=filename, content_type=content_type, data=data)
        db.add(item); db.commit(); db.refresh(item)
        return pack_exhibit(item)

@app.get("/api/museums/{museum_id}/exhibits")
def list_museum_exhibits(museum_id: str, x_telegram_init_data: str | None = Header(default=None)):
    owner_id = telegram_user_id(x_telegram_init_data)
    with SessionLocal() as db:
        museum = db.scalar(select(Museum).where(Museum.id == museum_id, Museum.owner_telegram_id == owner_id))
        if not museum: raise HTTPException(404, "Muzey topilmadi")
        return [pack_exhibit(x) for x in db.scalars(select(Exhibit).where(Exhibit.museum_id == museum_id)).all()]

@app.get("/api/museum/{token}")
def public_museum(token: str):
    with SessionLocal() as db:
        museum = db.scalar(select(Museum).where(Museum.access_token == token))
        if not museum: raise HTTPException(404, "Muzey topilmadi")
        exhibits = db.scalars(select(Exhibit).where(Exhibit.museum_id == museum.id)).all()
        return {"museum": pack_museum(museum), "exhibits": [pack_exhibit(x) for x in exhibits]}

@app.get("/api/museum-media/{exhibit_id}")
def museum_media(exhibit_id: str):
    with SessionLocal() as db:
        item = db.get(Exhibit, exhibit_id)
        if not item or not item.data or not item.content_type: raise HTTPException(404, "Media topilmadi")
        return Response(content=item.data, media_type=item.content_type, headers={"Cache-Control": "public, max-age=86400"})
