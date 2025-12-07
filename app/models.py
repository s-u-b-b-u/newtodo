from app import db
from datetime import datetime

class Todo(db.Model):
    _tablename_ = 'todos'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200), nullable=True)
    is_complete = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        """Helper to serialize the object to JSON."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'is_complete': self.is_complete,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def _repr_(self):
        return f'<Todo {self.title}>'