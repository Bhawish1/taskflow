from app.api.deps import get_db,get_current_user
from app.test.conftest import *
from app.main import app
from starlette import status
from app.models.task import Task

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_create_tasks(test_user,test_team_member,test_team,test_tasks):
    db = TestingSessionLocal()
    user = Users(email="#56@gmail.com",
                 hashed_password=bcrypt_context.hash("robot789"),
                 is_active=False)
    db.add(user)
    db.commit()
    team_member = TeamMember(user_id=2,
                             team_id=1,
                             role="member")
    db.add(team_member)
    db.commit()
    request_data = {"title":"Execute Task as Specified",
                    "description":"Carry out the task following the defined specifications and guidelines. Validate functionality and address any issues found.",
                    "priority":"high",
                    "assigned_to":2,
                    "due_date":"2026-04-01T05:30:15.127Z"}
    response = Client.post("tasks/1",json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    task = db.query(Task).filter(Task.team_id ==1,
                                 Task.assigned_to ==2).first()
    assert task is not None
    assert task.title == "Execute Task as Specified"
    assert task.description == "Carry out the task following the defined specifications and guidelines. Validate functionality and address any issues found."

def test_read_tasks(test_user,test_team,test_tasks,test_team_member):
    response = Client.get("tasks/teams/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()[0]["title"] == "It is really important for you to complete it"
    assert response.json()[0]["status"] == "todo"
    assert response.json()[0]["priority"] == "low"

def test_read_task_by_id(test_user,test_team,test_tasks,test_team_member):
    response = Client.get("tasks/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["title"] == "It is really important for you to complete it"


def test_update_task_status(test_user,test_team,test_tasks,test_team_member):
    request_data = {"status":"in_progress"}
    response = Client.patch("tasks/1/status",json=request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "updated successfully"}
    db = TestingSessionLocal()
    task = db.query(Task).filter(Task.id ==1).first()
    assert task.title == "It is really important for you to complete it"
    assert task.status == "in_progress"

def test_update_task(test_user,test_team,test_team_member,test_tasks):
    db = TestingSessionLocal()
    user = Users(email="#98@gmail.com",
                 hashed_password=bcrypt_context.hash("robot112"),
                 is_active=False)
    db.add(user)
    db.commit()
    team_member = TeamMember(user_id=2,
                             team_id=1,
                             role="member")
    db.add(team_member)
    db.commit()
    request_data = {"title":"It is not important for you to do this",
                    "description":"You can do it later on, perhaps in a day or so.",
                    "priority":"high",
                    "assigned_to":2,
                    }
    response = Client.patch("tasks/1",json=request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"task":"updated successfully"}
    task = db.query(Task).filter(Task.id ==1).first()
    assert task is not None
    assert task.title == "It is not important for you to do this"
    assert task.status == "todo"
    assert task.priority == "high"

def test_delete_task(test_user,test_team_member,test_team,test_tasks):
    response = Client.delete("tasks/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    task = db.query(Task).filter(Task.id ==1).first()
    assert task is None
















