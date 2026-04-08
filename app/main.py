from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.agents.coordinator import CoordinatorAgent
from app.database import Base, engine, get_db
from app.models import Event, Note, Task
from app.schemas import ChatRequest, ChatResponse, EventResponse, NoteResponse, TaskResponse
from app.tools.calendar_tool import CalendarTool
from app.tools.notes_tool import NotesTool
from app.tools.task_tool import TaskTool

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Multi-Agent AI Assistant",
    description="A complete multi-agent project for tasks, schedules, and notes.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

coordinator = CoordinatorAgent()
task_tool = TaskTool()
calendar_tool = CalendarTool()
notes_tool = NotesTool()


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    return coordinator.execute(db, request.message)


@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks(db: Session = Depends(get_db)):
    return task_tool.list_tasks(db)

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    success = task_tool.delete_task(db, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"status": "deleted"}

@app.get("/events", response_model=list[EventResponse])
def get_events(db: Session = Depends(get_db)):
    return calendar_tool.list_events(db)

@app.delete("/events/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    success = calendar_tool.delete_event(db, event_id)
    if not success:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"status": "deleted"}

@app.get("/notes", response_model=list[NoteResponse])
def get_notes(db: Session = Depends(get_db)):
    return notes_tool.list_notes(db)

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    success = notes_tool.delete_note(db, note_id)
    if not success:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"status": "deleted"}

# Mount frontend completely at the root
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
