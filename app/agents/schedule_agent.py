from sqlalchemy.orm import Session

from app.tools.calendar_tool import CalendarTool


class ScheduleAgent:
    def __init__(self):
        self.tool = CalendarTool()

    def execute(self, db: Session, action: str, payload: dict):
        if action == "create_event":
            return self.tool.create_event(
                db=db,
                title=payload["title"],
                event_date=payload["event_date"],
                event_time=payload["event_time"],
                description=payload.get("description"),
            )
        raise ValueError(f"Unsupported schedule action: {action}")
