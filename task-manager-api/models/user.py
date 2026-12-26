from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy.orm import joinedload

from database import db
from utils.datetime_utils import utc_now


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default="user")
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "active": self.active,
            "created_at": str(self.created_at),
        }

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)

    def check_password(self, pwd):
        stored = self.password or ""
        if stored.startswith(("pbkdf2:", "scrypt:")):
            return check_password_hash(stored, pwd)
        return False

    def is_admin(self):
        return self.role == "admin"

    @staticmethod
    def list_all():
        return User.query.options(joinedload(User.tasks)).all()

    @staticmethod
    def get_by_id(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def find_by_email(email):
        return User.query.filter_by(email=email).first()

    @staticmethod
    def create(name, email, password, role="user"):
        user = User()
        user.name = name
        user.email = email
        user.set_password(password)
        user.role = role
        db.session.add(user)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return user

    def save(self):
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return self

    def delete_with_tasks(self):
        from models.task import Task

        try:
            for task in Task.query.filter_by(user_id=self.id).all():
                db.session.delete(task)
            db.session.delete(self)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
