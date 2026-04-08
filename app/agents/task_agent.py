from sqlalchemy.orm import Session

from app.tools.task_tool import TaskTool


class TaskAgent:
    def __init__(self):
        self.tool = TaskTool()

    def execute(self, db: Session, action: str, payload: dict):
        if action == "create_task":
            return self.tool.create_task(
                db=db,
                title=payload["title"],
                status=payload.get("status", "pending"),
                priority=payload.get("priority", "medium"),
                due_date=payload.get("due_date"),
            )
        raise ValueError(f"Unsupported task action: {action}")
