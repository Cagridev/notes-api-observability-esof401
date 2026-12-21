import asyncio
import logging
import random
import sys

from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field
from pythonjsonlogger.json import JsonFormatter

OWNER = "Cagri Kalabalik - 20222022414"

# --- JSON logging ---
logger = logging.getLogger("notes-api")
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter(
    "%(asctime)s %(levelname)s %(name)s %(message)s",
    rename_fields={"levelname": "level"},
))
logger.addHandler(handler)
logger.setLevel(logging.INFO)

app = FastAPI(title="Notes API")

# --- Prometheus metrics: measures every request and exposes /metrics ---
Instrumentator().instrument(
    app,
    latency_lowr_buckets=(0.05, 0.1, 0.25, 0.5, 1, 1.5, 2, 3),
).expose(app)

logger.info("Notes API starting", extra={"owner": OWNER})


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = ""


class Note(NoteIn):
    id: int


notes: dict[int, Note] = {}
next_id = 1


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/slow")
async def slow():
    delay = random.uniform(1, 2)
    await asyncio.sleep(delay)
    logger.info("Slow request finished", extra={"delay_seconds": round(delay, 2)})
    return {"delay_seconds": round(delay, 2)}


@app.post("/notes", response_model=Note, status_code=201)
def create_note(note_in: NoteIn):
    global next_id
    note = Note(id=next_id, **note_in.model_dump())
    notes[note.id] = note
    next_id += 1
    logger.info("Note created", extra={"note_id": note.id, "owner": OWNER})
    return note


@app.get("/notes", response_model=list[Note])
def list_notes():
    logger.info("Notes listed", extra={"count": len(notes)})
    return list(notes.values())


@app.get("/notes/{note_id}", response_model=Note)
def get_note(note_id: int):
    note = notes.get(note_id)
    if note is None:
        logger.warning("Note not found", extra={"note_id": note_id})
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.exception_handler(RequestValidationError)
async def log_validation_error(request: Request, exc: RequestValidationError):
    logger.error(
        "Invalid request",
        extra={"path": request.url.path, "error_count": len(exc.errors())},
    )
    return await request_validation_exception_handler(request, exc)