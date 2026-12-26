from datetime import timedelta

from sqlalchemy.orm import joinedload

from database import db
from utils.datetime_utils import utc_now

VALID_STATUSES = ["pending", "in_progress", "done", "cancelled"]
MIN_PRIORITY = 1
MAX_PRIORITY = 5
CLOSED_STATUSES = {"done", "cancelled"}


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default="pending")
    priority = db.Column(db.Integer, default=3)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship("User", backref="tasks")
    category = db.relationship("Category", backref="tasks")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "created_at": str(self.created_at),
            "updated_at": str(self.updated_at),
            "due_date": str(self.due_date) if self.due_date else None,
            "tags": self.tags.split(",") if self.tags else [],
        }

    def validate_status(self, new_status):
        return new_status in VALID_STATUSES

    def validate_priority(self, priority):
        return MIN_PRIORITY <= priority <= MAX_PRIORITY

    def is_overdue(self):
        if not self.due_date:
            return False
        if self.due_date < utc_now() and self.status not in CLOSED_STATUSES:
            return True
        return False

    @staticmethod
    def list_all():
        return Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()

    @staticmethod
    def get_by_id(task_id):
        return db.session.get(Task, task_id)

    @staticmethod
    def list_by_user(user_id):
        return Task.query.filter_by(user_id=user_id).all()

    @staticmethod
    def create(payload):
        task = Task()
        task.title = payload["title"]
        task.description = payload.get("description", "")
        task.status = payload.get("status", "pending")
        task.priority = payload.get("priority", 3)
        task.user_id = payload.get("user_id")
        task.category_id = payload.get("category_id")
        task.due_date = payload.get("due_date")
        task.tags = payload.get("tags")
        db.session.add(task)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return task

    def save(self):
        self.updated_at = utc_now()
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return self

    def delete(self):
        db.session.delete(self)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def search(query="", status="", priority=None, user_id=None):
        tasks = Task.query
        if query:
            tasks = tasks.filter(
                db.or_(
                    Task.title.like(f"%{query}%"),
                    Task.description.like(f"%{query}%"),
                )
            )
        if status:
            tasks = tasks.filter(Task.status == status)
        if priority is not None:
            tasks = tasks.filter(Task.priority == priority)
        if user_id is not None:
            tasks = tasks.filter(Task.user_id == user_id)
        return tasks.all()

    @staticmethod
    def stats():
        total = Task.query.count()
        pending = Task.query.filter_by(status="pending").count()
        in_progress = Task.query.filter_by(status="in_progress").count()
        done = Task.query.filter_by(status="done").count()
        cancelled = Task.query.filter_by(status="cancelled").count()
        overdue_count = sum(1 for task in Task.query.all() if task.is_overdue())
        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "done": done,
            "cancelled": cancelled,
            "overdue": overdue_count,
            "completion_rate": round((done / total) * 100, 2) if total > 0 else 0,
        }

    @staticmethod
    def count():
        return Task.query.count()

    @staticmethod
    def count_by_status(status):
        return Task.query.filter_by(status=status).count()

    @staticmethod
    def count_by_priority(priority):
        return Task.query.filter_by(priority=priority).count()

    @staticmethod
    def recent_created_count(days=7):
        since = utc_now() - timedelta(days=days)
        return Task.query.filter(Task.created_at >= since).count()

    @staticmethod
    def recent_done_count(days=7):
        since = utc_now() - timedelta(days=days)
        return Task.query.filter(Task.status == "done", Task.updated_at >= since).count()
