from datetime import timedelta

from fastapi import APIRouter,HTTPException,Depends
from app.api.deps import db_dependency
from starlette import status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

from app.core.security import hash_password, password_verification, create_token
from app.schemas.auth import RegisterRequest
from app.models.user import Users



router = APIRouter(
    prefix= "/auth",
    tags=["auth"]
)

@router.post("/register",status_code=status.HTTP_201_CREATED)
async def register_user(db:db_dependency,
                        Register:RegisterRequest):

    existing_user = db.query(Users).filter(Users.email==Register.email).first()
    if existing_user is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="user with this email already exists")

    user = Users(email= Register.email,
                 hashed_password = hash_password(Register.password),
                 is_active=True)
    db.add(user)
    db.commit()

@router.post("/login",status_code=status.HTTP_201_CREATED)
async def login_for_authentication(db:db_dependency,
                                   form_data : Annotated[OAuth2PasswordRequestForm,Depends()]):
    user = db.query(Users).filter(Users.email==form_data.username).first()

    if user is None :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="could not validate user.")
    if password_verification(form_data.password,user.hashed_password):
        token = create_token(user.id,timedelta(minutes=20))
        return {"access_token":token,"token_type": "bearer"}
    else :
        raise  HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="password does not match")







