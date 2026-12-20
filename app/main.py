from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Notes API")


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


@app.post("/notes", response_model=Note, status_code=201)
def create_note(note_in: NoteIn):
    global next_id
    note = Note(id=next_id, **note_in.model_dump())
    notes[note.id] = note
    next_id += 1
    return note


@app.get("/notes", response_model=list[Note])
def list_notes():
    return list(notes.values())


@app.get("/notes/{note_id}", response_model=Note)
def get_note(note_id: int):
    note = notes.get(note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note