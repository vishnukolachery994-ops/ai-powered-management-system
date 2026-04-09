from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# --- AUTH SCHEMAS ---
class Token(BaseModel):
    access_token: str
    token_type: str

class UserLogin(BaseModel):
    username: str
    password: str

# --- TASK SCHEMAS ---
class TaskBase(BaseModel):
    title: str
    description: str
    # Changed from assigned_to to assigned_to_id to match your request body
    assigned_to_id: int 

class TaskCreate(TaskBase):
    """
    Used for POST /tasks. 
    Expects: {"title": "...", "description": "...", "assigned_to_id": 7}
    """
    pass

class TaskUpdate(BaseModel):
    """
    Requirement 5: Task Status Management.
    Must be 'Pending' or 'Completed'.
    """
    status: str 

class TaskResponse(TaskBase):
    """
    Used for returning data to the frontend.
    Includes the database ID and timestamp.
    """
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- ANALYTICS SCHEMA ---
class AnalyticsResponse(BaseModel):
    """
    Requirement 8: Metrics for the Admin Dashboard.
    """
    total_tasks: int
    pending_tasks: int
    completed_tasks: int
    top_searches: List[dict]