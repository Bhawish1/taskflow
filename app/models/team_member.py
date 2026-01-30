
from sqlalchemy import Column, Integer, DateTime,ForeignKey,Enum
from ..db.base import Base
from sqlalchemy.sql import func

class TeamMember(Base):
    __tablename__ = "team_members"
    id = Column(Integer,primary_key=True,index=True)
    user_id = Column(Integer,ForeignKey("users.id"),index=True)
    team_id = Column(Integer,ForeignKey("teams.id"),index=True)
    role = Column(Enum("admin","member",name="team_member_role"),nullable=False)
    joined_at = Column(DateTime(timezone=True),server_default= func.now())

