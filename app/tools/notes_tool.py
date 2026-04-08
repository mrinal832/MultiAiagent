from sqlalchemy.orm import Session

from app.models import Note


class NotesTool:
    """MCP-style notes tool wrapper."""

    def create_note(self, db: Session, content: str):
        note = Note(content=content)
        db.add(note)
        db.commit()
        db.refresh(note)
        return {
            "status": "created",
            "note_id": note.id,
            "note": {
                "id": note.id,
                "content": note.content,
            },
        }

    def list_notes(self, db: Session):
        notes = db.query(Note).order_by(Note.created_at.desc()).all()
        return notes

    def delete_note(self, db: Session, note_id: int):
        note = db.query(Note).filter(Note.id == note_id).first()
        if note:
            db.delete(note)
            db.commit()
            return True
        return False
