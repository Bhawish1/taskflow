from datetime import datetime
from sqlalchemy import create_engine,text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from app.main import app
from fastapi.testclient import TestClient
import pytest
from app.db.base import Base
from ..models.team import Teams
from ..models.team_member import TeamMember
from ..models.user import Users
from ..models.task import Task
from app.core.security import bcrypt_context


SQl_Alchemy_Database_URl = "sqlite:///./test.db"
engine = create_engine(SQl_Alchemy_Database_URl
                       ,connect_args={"check_same_thread":False},
                       poolclass= StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try :
        yield db
    finally :
        db.close()
def override_get_current_user():
    return Users(id=1,
                 email="crashout@gmail.com",
                 hashed_password=bcrypt_context.hash("robot12"),
                 is_active=True)

Client = TestClient(app)
@pytest.fixture
def test_user():
    user = Users(id = 1,
                 email="crashout@gmail.com",
                 hashed_password=bcrypt_context.hash("robot12"),
                 is_active = True)
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    yield user
    with engine.connect() as connection :
        connection.execute(text("DELETE FROM users;"))
        connection.commit()

@pytest.fixture
def test_team():
    team = Teams(name= "Limit team",
                 created_by=1)
    db = TestingSessionLocal()
    db.add(team)
    db.commit()
    yield team
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM teams;"))
        connection.commit()

@pytest.fixture
def test_team_member():
    team_member = TeamMember(user_id= 1,
                             team_id=1,
                             role="admin")
    db = TestingSessionLocal()
    db.add(team_member)
    db.commit()
    yield team_member
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM team_members;"))
        connection.commit()
@pytest.fixture
def test_tasks():
    iso_string = "2026-04-01T05:30:15.127Z"
    task = Task(title = "It is really important for you to complete it",
                description = "The faster you do it more likely you are going to land an internship",
                status = "todo",
                priority = "low",
                due_date = datetime.fromisoformat(
        iso_string.replace("Z", "+00:00")),
                team_id = 1,
                assigned_to = 3)
    db = TestingSessionLocal()
    db.add(task)
    db.commit()
    yield task
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM tasks;"))
        connection.commit()










