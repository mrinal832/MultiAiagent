from sqlalchemy.orm import Session

from app.tools.notes_tool import NotesTool


class NotesAgent:
    def __init__(self):
        self.tool = NotesTool()

    def execute(self, db: Session, action: str, payload: dict):
        if action == "create_note":
            return self.tool.create_note(db=db, content=payload["content"])
        raise ValueError(f"Unsupported notes action: {action}")
