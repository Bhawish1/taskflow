from sqlalchemy import Column, Integer, String, Boolean, DateTime
from ..db.base import Base
from sqlalchemy.sql import func

class Users(Base) :
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String,unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean,default=True)
    created_at = Column(DateTime(timezone=True), server_default= func.now())
