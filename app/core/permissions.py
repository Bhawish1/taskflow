from fastapi import HTTPException
from starlette import status
from app.models.team_member import TeamMember

def require_team_member(db, user_id: int, team_id: int):
    member = db.query(TeamMember).filter(
        TeamMember.user_id == user_id,
        TeamMember.team_id == team_id
    ).first()
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User does not belong to this team"
        )
    return member


def require_team_admin(db, user_id: int, team_id: int):
    member = require_team_member(db, user_id, team_id)
    if member.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return member


def require_task_access(db, user_id: int, task, allow_assignee: bool = False):
    member = require_team_member(db, user_id, task.team_id)

    if member.role == "admin":
        return member

    if allow_assignee and task.assigned_to == user_id:
        return member

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Insufficient permissions for this task"
    )
