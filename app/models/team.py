from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from ..db.base import Base
from sqlalchemy.sql import func

class Teams(Base):
    __tablename__ = "teams"
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    created_by= Column(Integer,ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True),server_default= func.now())