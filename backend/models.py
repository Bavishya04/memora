from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Date
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # User's full name
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<User(id={self.id}, name={self.name}, email={self.email})>"


class Memory(Base):
    __tablename__ = "memories"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    content = Column(Text, nullable=False)
    category = Column(String, nullable=False, index=True)
    importance = Column(Integer, nullable=False, default=3)  # 1-5 scale
    mood = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    access_count = Column(Integer, default=0)
    user_id = Column(Integer, nullable=False, index=True)
    reminder_date = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<Memory(id={self.id}, title={self.title}, user_id={self.user_id})>"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_text = Column(String, nullable=False, index=True)
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True, index=True)  # For multi-day tasks
    deadline = Column(DateTime(timezone=True), nullable=True)
    priority = Column(String, nullable=False, default="medium")  # low, medium, high
    completed = Column(Boolean, default=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Task(id={self.id}, task_text={self.task_text}, user_id={self.user_id}, completed={self.completed})>"
