import os
import uuid
import time
from sqlalchemy.exc import OperationalError
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from sqlmodel import SQLModel, Field, Session, create_engine, select

from services.whisper_transcriber import transcribe_audio
from services.llm_summary import summarize_transcript


# ✅ Database URL
DB_URL = (
    os.getenv("DATABASE_URL")
    or f"postgresql://{os.getenv('DB_USER','admin')}:{os.getenv('DB_PASS','admin123')}"
       f"@{os.getenv('DB_HOST','postgres-db')}:5432/{os.getenv('DB_NAME','meetingai')}"
)

engine = create_engine(DB_URL, echo=False)

app = FastAPI(title="AI Meeting Minutes Generator - Backend")


# ✅ MODELS
class Meeting(SQLModel, table=True):
    meeting_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    title: str = Field(default="Untitled Meeting")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    audio_path: str | None = None
    user_id: str = Field(default="default_user")


class Transcript(SQLModel, table=True):
    transcript_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    meeting_id: str
    transcript_text: str


class MinutesSummary(SQLModel, table=True):
    summary_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    meeting_id: str
    summary_text: str
    decisions: str = "[]"
    action_items: str = "[]"


# ✅ Create tables on startup
@app.on_event("startup")
@app.on_event("startup")
def on_startup():
    os.makedirs("data/audio", exist_ok=True)

    retries = 10
    while retries > 0:
        try:
            SQLModel.metadata.create_all(engine)
            print("✅ Database connected and tables created")
            break
        except OperationalError:
            retries -= 1
            print("⏳ Waiting for database to be ready...")
            time.sleep(2)

    if retries == 0:
        raise RuntimeError("❌ Database connection failed")



# ✅ Upload Audio
@app.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...), title: str = "Meeting"):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    filename = f"{uuid.uuid4()}_{file.filename}"
    save_path = os.path.join("data", "audio", filename)

    with open(save_path, "wb") as f:
        f.write(await file.read())

    with Session(engine) as session:
        meeting = Meeting(title=title, audio_path=save_path)
        session.add(meeting)
        session.commit()
        session.refresh(meeting)

        transcript_text = transcribe_audio(save_path)
        session.add(Transcript(
            meeting_id=meeting.meeting_id,
            transcript_text=transcript_text
        ))

        summary, decisions, action_items = summarize_transcript(transcript_text)
        session.add(MinutesSummary(
            meeting_id=meeting.meeting_id,
            summary_text=summary,
            decisions=str(decisions),
            action_items=str(action_items)
        ))

        session.commit()

    return JSONResponse({
        "meeting_id": meeting.meeting_id,
        "transcript": transcript_text,
        "summary": summary,
        "decisions": decisions,
        "action_items": action_items
    })


# ✅ Get single meeting
@app.get("/meeting/{meeting_id}")
def get_meeting(meeting_id: str):
    with Session(engine) as session:
        meeting = session.get(Meeting, meeting_id)
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")

        transcript = session.exec(
            select(Transcript).where(Transcript.meeting_id == meeting_id)
        ).first()

        summary = session.exec(
            select(MinutesSummary).where(MinutesSummary.meeting_id == meeting_id)
        ).first()

        return {
            "meeting": meeting,
            "transcript": transcript.transcript_text if transcript else None,
            "summary": summary.summary_text if summary else None,
            "decisions": summary.decisions if summary else [],
            "action_items": summary.action_items if summary else []
        }


# ✅ List all meetings
@app.get("/meetings")
def list_meetings():
    with Session(engine) as session:
        return session.exec(select(Meeting)).all()
