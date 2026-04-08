from sqlalchemy.orm import Session

from app.models import Event


class CalendarTool:
    """MCP-style calendar tool wrapper."""

    def create_event(self, db: Session, title: str, event_date, event_time: str, description: str | None = None):
        event = Event(
            title=title,
            event_date=event_date,
            event_time=event_time,
            description=description,
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return {
            "status": "created",
            "event_id": event.id,
            "event": {
                "id": event.id,
                "title": event.title,
                "event_date": str(event.event_date),
                "event_time": event.event_time,
                "description": event.description,
            },
        }

    def list_events(self, db: Session):
        events = db.query(Event).order_by(Event.event_date.asc(), Event.event_time.asc()).all()
        return events

    def delete_event(self, db: Session, event_id: int):
        event = db.query(Event).filter(Event.id == event_id).first()
        if event:
            db.delete(event)
            db.commit()
            return True
        return False
