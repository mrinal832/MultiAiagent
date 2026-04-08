from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class TaskCreate(BaseModel):
    title: str
    status: str = "pending"
    priority: str = "medium"
    due_date: Optional[date] = None


class TaskResponse(TaskCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class EventCreate(BaseModel):
    title: str
    event_date: date
    event_time: str
    description: Optional[str] = None


class EventResponse(EventCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class NoteCreate(BaseModel):
    content: str


class NoteResponse(NoteCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class WorkflowStep(BaseModel):
    agent: str
    action: str
    payload: Dict[str, Any]


class ChatResponse(BaseModel):
    status: str
    message: str
    plan: List[WorkflowStep]
    results: List[Dict[str, Any]]
    execution_trace: List[str] = []
