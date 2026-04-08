from sqlalchemy.orm import Session

from app.models import Task


class TaskTool:
    """MCP-style task tool wrapper."""

    def create_task(self, db: Session, title: str, status: str = "pending", priority: str = "medium", due_date=None):
        task = Task(title=title, status=status, priority=priority, due_date=due_date)
        db.add(task)
        db.commit()
        db.refresh(task)
        return {
            "status": "created",
            "task_id": task.id,
            "task": {
                "id": task.id,
                "title": task.title,
                "status": task.status,
                "priority": task.priority,
                "due_date": str(task.due_date) if task.due_date else None,
            },
        }

    def list_tasks(self, db: Session):
        tasks = db.query(Task).order_by(Task.created_at.desc()).all()
        return tasks

    def delete_task(self, db: Session, task_id: int):
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            db.delete(task)
            db.commit()
            return True
        return False
