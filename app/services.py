from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models

HISTORY_LIMIT = 20  # keeping this even: whole user+assistant pairs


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


def create_conversation(db: Session, user: models.User) -> models.Conversation:
    conversation = models.Conversation(user_id=user.id)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_conversation_for_user(
    db: Session, user: models.User, conversation_id: int
) -> models.Conversation | None:
    return db.scalar(
        select(models.Conversation).where(
            models.Conversation.id == conversation_id,
            models.Conversation.user_id == user.id,
        )
    )


def load_history(db: Session, conversation: models.Conversation) -> list[dict]:
    rows = db.scalars(
        select(models.ChatMessage)
        .where(models.ChatMessage.conversation_id == conversation.id)
        .order_by(models.ChatMessage.id.desc())
        .limit(HISTORY_LIMIT)
    ).all()
    rows.reverse()
    return [{"role": row.role, "content": row.content} for row in rows]


def save_exchange(
    db: Session, conversation: models.Conversation, user_text: str, reply_text: str
) -> None:
    db.add(
        models.ChatMessage(
            conversation_id=conversation.id, role="user", content=user_text
        )
    )
    db.add(
        models.ChatMessage(
            conversation_id=conversation.id, role="assistant", content=reply_text
        )
    )
    db.commit()
