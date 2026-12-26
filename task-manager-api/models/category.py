from sqlalchemy.orm import joinedload

from database import db
from utils.datetime_utils import utc_now


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    color = db.Column(db.String(7), default="#000000")
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "color": self.color,
            "created_at": str(self.created_at),
        }

    @staticmethod
    def list_all():
        return Category.query.options(joinedload(Category.tasks)).all()

    @staticmethod
    def get_by_id(category_id):
        return db.session.get(Category, category_id)

    @staticmethod
    def create(name, description="", color="#000000"):
        category = Category()
        category.name = name
        category.description = description
        category.color = color
        db.session.add(category)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return category

    def save(self):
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
