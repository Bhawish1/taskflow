from app.api.deps import get_db,get_current_user
from app.models.team import Teams
from app.test.conftest import *
from app.main import app
from starlette import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_create_team_admin(test_user,test_team,test_team_member):
    request_data = {"name":"Test team"}
    response = Client.post("teams/admin",json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    db = TestingSessionLocal()
    team = db.query(Teams).filter(Teams.name == request_data["name"]).first()
    assert team is not None
    assert team.name == "Test team"
    assert team.id == 2
    assert team.created_by ==1

def test_add_member(test_user,test_team_member,test_team):
    user = Users(email = "user2@gmail.com",
                 hashed_password = bcrypt_context.hash("letmein123"),
                 is_active = False)
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    response = Client.post("/teams/1/members",json= {"user_id":2})
    team = db.query(Teams).filter(Teams.id == 1).first()
    assert response.status_code == status.HTTP_201_CREATED
    assert team.name == "Limit team"
    assert team.created_by == 1

def test_read_teams_of_user_(test_team,test_user,test_team_member):
    response = Client.get("/teams")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()[0]["name"] == "Limit team"

def test_read_users_by_team_id(test_user,test_team,test_team_member):
    response = Client.get("/teams/1/members")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()[0]["user_id"] == 1
    assert response.json()[0]["user.email"] == "crashout@gmail.com"
    assert response.json()[0]["role"] == "admin"

def test_delete_user_from_team(test_user,test_team_member,test_team):
    db = TestingSessionLocal()
    user = Users(email="#12@gmail.com",
                 hashed_password= bcrypt_context.hash("human1234"),
                 is_active = False)
    db.add(user)
    db.commit()
    team_member = TeamMember(user_id = 2,
                             team_id = 1,
                             role= "member")
    db.add(team_member)
    db.commit()
    response = Client.delete("/teams/1/members/2")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    team_members = db.query(TeamMember).filter(TeamMember.team_id==1,
                                               TeamMember.user_id==2).first()
    assert team_members is None















