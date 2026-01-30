from fastapi import APIRouter,HTTPException,Path
from app.api.deps import db_dependency, user_dependency
from starlette import status
from app.schemas.team import CreateTeamRequest,AddMemberRequest
from app.models.team import Teams
from app.models.team_member import TeamMember
from app.models.user import Users

router = APIRouter(
    prefix= "/teams",
    tags=["teams"]
)


@router.post("/admin",status_code=status.HTTP_201_CREATED)
async def create_team_admin(db:db_dependency,user:user_dependency,teamrequest:CreateTeamRequest):


    team = Teams(name=teamrequest.name,
                 created_by=user.id)

    db.add(team)
    db.commit()
    db.refresh(team)
    team_member= TeamMember(user_id=user.id,
                            team_id=team.id,
                            role = "admin")

    db.add(team_member)
    db.commit()
    db.refresh(team_member)

@router.post("/{team_id}/members",status_code=status.HTTP_201_CREATED)
async def add_member(db:db_dependency,user:user_dependency,
                     memberrequest:AddMemberRequest,
                     team_id:int= Path(gt=0)):
    team = db.query(Teams).filter(Teams.id == team_id).first()
    if team is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Team not found")
    admin = db.query(TeamMember).filter(TeamMember.user_id == user.id,
                                        TeamMember.team_id == team.id,
                                        TeamMember.role == "admin").first()
    if admin is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Only admins can add members")
    target_user = db.query(Users).filter(Users.id == memberrequest.user_id).first()
    if target_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="User not found")

    existing_user = db.query(TeamMember).filter(TeamMember.user_id == memberrequest.user_id,
                                                TeamMember.team_id == team_id,).first()
    if existing_user is not None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                      detail="User is already a member of the team")
    team_member = TeamMember(user_id=memberrequest.user_id,
                             team_id= team_id,
                             role="member")

    db.add(team_member)
    db.commit()
    db.refresh(team_member)

@router.get("",status_code=status.HTTP_200_OK)
def read_teams_of_user(db:db_dependency,user:user_dependency):
    member = db.query(TeamMember).filter(TeamMember.user_id == user.id).all()

    team_id = []
    for m in member:
        team_id.append(m.team_id)
    teams = db.query(Teams).filter(Teams.id.in_(team_id)).all()
    return teams
@router.get("/{team_id}/members",status_code=status.HTTP_200_OK)
def read_users_by_team_id(db:db_dependency,
                         user:user_dependency,
                         team_id:int):
    team = db.query(Teams).filter(Teams.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Team not found")
    team_member = db.query(TeamMember).filter(TeamMember.team_id == team_id,
                                              TeamMember.user_id == user.id).first()
    if team_member is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Outsiders cannot look at the team structure")
    team_members = db.query(TeamMember).filter(TeamMember.team_id == team.id).all()
    members = []
    for t_m in team_members:
        User = db.query(Users).filter(Users.id == t_m.user_id).first()
        members.append({
            "user_id": User.id,
            "user.email": User.email,
            "role": t_m.role
        })

    return members
@router.delete("/{team_id}/members/{user_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_user_from_team(db:db_dependency,
                          user:user_dependency,
                          team_id:int,
                          user_id:int= Path(gt=0)):
    team = db.query(Teams).filter(Teams.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Team not found")
    team_member = db.query(TeamMember).filter(TeamMember.team_id == team_id,
                                              TeamMember.user_id == user.id,
                                              TeamMember.role == "admin").first()
    if team_member is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Only admin can change team structure")
    target_user = db.query(Users).filter(Users.id == user_id).first()
    if target_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Target user not found")
    target_user_membership = db.query(TeamMember).filter(TeamMember.team_id == team_id,
                                                   TeamMember.user_id == target_user.id).first()
    if target_user_membership is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Target user is not a member of this team")
    if target_user_membership.role == "admin":
        admin_count = (db.query(TeamMember).filter(TeamMember.team_id == team_id,
                TeamMember.role == "admin").count())
        if admin_count == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last admin")
    db.delete(target_user_membership)
    db.commit()






























