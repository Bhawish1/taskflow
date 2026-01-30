from fastapi import APIRouter,HTTPException,Path
from app.api.deps import db_dependency, user_dependency
from starlette import status
from app.schemas.task import AddTaskRequest, UpdateTaskStatus,UpdateTaskRequest
from app.models.team import Teams
from app.models.team_member import TeamMember
from app.models.task import Task
from app.models.user import Users
from app.core.permissions import require_team_admin,require_team_member,require_task_access
from app.workers.tasks import notify_task_assigned



router = APIRouter(
    prefix= "/tasks",
    tags=["tasks"]
)


@router.post("/{team_id}",status_code=status.HTTP_201_CREATED)
async def create_tasks(db:db_dependency,
                       user:user_dependency,
                       request:AddTaskRequest,
                       team_id:int=Path(gt=0)):
    team = db.query(Teams).filter(Teams.id==team_id).first()
    if team is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Tasks cannot exist without a team")
    require_team_member(db,user.id,team_id)

    assigned_user = db.query(Users).filter(Users.id == request.assigned_to).first()
    if assigned_user is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="You can't assign a task to a non-existing user")
    assigned_membership = db.query(TeamMember).filter(TeamMember.user_id == assigned_user.id,
                                                      TeamMember.team_id == team_id).first()
    if assigned_membership is None :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail= "Tasks cannot be assigned to outsiders")
    task = Task(title = request.title,
                description = request.description,
                assigned_to = request.assigned_to,
                priority = request.priority,
                due_date = request.due_date,
                team_id = team_id,
                status = "todo"
                )
    db.add(task)
    db.commit()
    db.refresh(task)
    notify_task_assigned(task,assigned_user)

@router.get("/teams/{team_id}",status_code=status.HTTP_200_OK)
async def read_tasks(db:db_dependency,
                     user:user_dependency,
                     team_id:int = Path(gt=0)):
    team = db.query(Teams).filter(Teams.id==team_id).first()
    if team is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Team not found")
    require_team_member(db, user.id, team_id)
    tasks = db.query(Task).filter(Task.team_id == team_id).all()
    return tasks
@router.get("/{task_id}",status_code=status.HTTP_200_OK)
async def read_tasks_by_id(db:db_dependency,
                           user:user_dependency,
                           task_id:int= Path(gt=0)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Task not found")
    require_team_member(db, user.id, task.team_id)
    return task

@router.patch("/{task_id}/status",status_code=status.HTTP_200_OK)
async def update_task_status(db:db_dependency,
                        user:user_dependency,
                        request:UpdateTaskStatus,
                        task_id:int= Path(gt=0)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None :
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND,
                            detail="Task not found")

    require_task_access(db, user.id, task, allow_assignee=True)
    task.status = request.status
    db.commit()
    db.refresh(task)
    return {"status" : "updated successfully"}

@router.patch("/{task_id}",status_code=status.HTTP_200_OK)
async def update_task(db:db_dependency,
                      user:user_dependency,
                      request:UpdateTaskRequest,
                      task_id:int= Path(gt=0)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Task not found")

    require_task_access(db, user.id, task, allow_assignee=True)

    if request.assigned_to is not None :
        target_user = db.query(Users).filter(Users.id == request.assigned_to).first()
        if target_user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assigned user does not exist")
        target_user_team = db.query(TeamMember).filter(TeamMember.team_id == task.team_id,
                                                       TeamMember.user_id == target_user.id).first()
        if target_user_team is None :
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Outsiders cannot update a task")
        task.assigned_to = request.assigned_to
    if request.priority is not None :
        task.priority = request.priority

    if request.due_date is not None :
        task.due_date = request.due_date

    if request.description is not None :
        task.description = request.description

    if request.title is not None :
        task.title = request.title

    db.commit()
    db.refresh(task)
    return {"task":"updated successfully"}

@router.delete("/{task_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(db:db_dependency,
                      user:user_dependency,
                      task_id:int= Path(gt=0)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Task not found")
    require_team_admin(db, user.id, task.team_id)
    db.delete(task)
    db.commit()














































