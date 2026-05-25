from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime, date
import re

class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="User's full name")
    email: str = Field(..., min_length=5, description="User email address")
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        # Simple email regex pattern
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, v):
            raise ValueError('Invalid email format')
        return v

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: str = Field(..., min_length=5, description="User email address")
    password: str
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        # Simple email regex pattern
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, v):
            raise ValueError('Invalid email format')
        return v

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseModel):
    email: Optional[str] = None


# Memory Schemas
class MemoryBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Memory title")
    content: str = Field(..., min_length=1, description="Memory content")
    category: str = Field(..., description="Memory category")
    importance: int = Field(default=3, ge=1, le=5, description="Importance level 1-5")
    mood: Optional[str] = Field(None, description="Mood associated with memory")
    reminder_date: Optional[datetime] = Field(None, description="Optional reminder date")

class MemoryCreate(MemoryBase):
    pass

class MemoryUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    category: Optional[str] = None
    importance: Optional[int] = Field(None, ge=1, le=5)
    mood: Optional[str] = None
    reminder_date: Optional[datetime] = None

class MemoryResponse(MemoryBase):
    id: int
    user_id: int
    timestamp: datetime
    access_count: int
    
    class Config:
        from_attributes = True


# Task Schemas - Smart Task Planner
class TaskBase(BaseModel):
    task_text: str = Field(..., min_length=1, max_length=500, description="Task description")
    start_date: date = Field(..., description="Task start date")
    end_date: Optional[date] = Field(None, description="Task end date (for multi-day tasks)")
    deadline: Optional[datetime] = Field(None, description="Task deadline with time")
    priority: str = Field(default="medium", description="low, medium, high")
    
    @field_validator('priority')
    @classmethod
    def validate_priority(cls, v):
        if v not in ["low", "medium", "high"]:
            raise ValueError('Priority must be low, medium, or high')
        return v
    
    @field_validator('end_date')
    @classmethod
    def validate_end_date(cls, v, info):
        if v and 'start_date' in info.data and v < info.data['start_date']:
            raise ValueError('End date must be equal to or after start date')
        return v

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    task_text: Optional[str] = Field(None, min_length=1, max_length=500)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    deadline: Optional[datetime] = None
    priority: Optional[str] = None
    completed: Optional[bool] = None

class TaskResponse(TaskBase):
    id: int
    user_id: int
    completed: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class TaskProgressResponse(BaseModel):
    """Response for task progress summary"""
    total_tasks: int
    completed_tasks: int
    today_tasks: int
    today_completed: int
    percentage: int  # 0-100

