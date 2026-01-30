from typing import Optional
from pydantic import BaseModel,Field
from datetime import datetime
from enum import Enum

class TaskPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class AddTaskRequest(BaseModel):
    title : str = Field(min_length=10,max_length=80)
    assigned_to : int = Field(gt=0)
    description : Optional[str] = None
    priority : Optional[TaskPriority] = None
    due_date : Optional[datetime] = None

class TaskStatus(str,Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"

class UpdateTaskStatus(BaseModel):
    status : TaskStatus


class UpdateTaskRequest(BaseModel):
    title: Optional[str] = Field(default=None,min_length=10,max_length=100)
    description: Optional[str] = Field(default=None,min_length=10,max_length=200)
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None
    assigned_to: Optional[int] = None


