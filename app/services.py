from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models


def create_task_for_user(db: Session, user: models.User, title: str) -> models.Task:
    task = models.Task(title=title, owner_id=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)

    return task


def list_open_task(db: Session, user: models.User, limit: int = 50):
    return db.scalars(
        select(models.Task)
        .where(models.Task.owner_id == user.id, models.Task.done.is_(False))
        .limit(limit)
    ).all()


def complete_task_for_user(
    db: Session, user: models.User, task_id: int
) -> models.Task | None:
    task = db.scalar(
        select(models.Task).where(
            models.Task.id == task_id, models.Task.owner_id == user.id
        )
    )
    if task is None:
        return None  # the caller decides what "not found" mean
    task.done = True
    db.commit()
    return task
