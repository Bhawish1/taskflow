from sqlalchemy import Column, Integer, DateTime,ForeignKey,Enum,String
from ..db.base import Base
from sqlalchemy.sql import func

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer,primary_key=True,index=True)
    title = Column(String,nullable=False)
    description = Column(String,nullable=True)
    status = Column(Enum("todo", "in_progress", "done", name="task_status"),nullable=False)
    priority = Column(Enum("low", "medium", "high", name="task_priority"),nullable=False)
    due_date = Column(DateTime(timezone=True),nullable=True)
    team_id = Column(Integer,ForeignKey("teams.id"))
    assigned_to = Column(Integer,ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime(timezone=True),server_default= func.now())



